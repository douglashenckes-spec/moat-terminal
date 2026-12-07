"""
build_standalone_data.py
========================
Compila o dataset analitico unificado para a aplicacao web standalone do
JP Morgan e Charlie Munger B3 Terminal.
Garante a inclusao de:
1. Liquidez Media Diaria dos 2 meses (liq_2m) para filtro de volume > R$ 1 Milhao.
2. Data do Balanco mais recente (ult_balanco), status de tempestividade (is_latest_balanco)
   e identificador do trimestre (tri_balanco, ex: 2T26, 1T26).
3. Todas as metricas fundamentais auditadas e sintese quantitativa.
"""

from __future__ import annotations
import os
import json
import time
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Tuple

import pandas as pd

from data_pipeline import (
    get_cached_universe,
    fetch_fundamentus_ticker_details,
    get_current_timestamp_brt,
    CACHE_DIR,
    DETAILS_CACHE_FILE,
)
from scoring_engine import (
    calculate_business_quality,
    evaluate_entry_valuation,
    generate_cfa_verdict,
    score_roic,
    score_roe,
    score_mrg_liq,
    is_regulated_utility,
    is_cyclical_sector,
    is_commodity_sector,
    is_consumer_discretionary_sector,
    NTN_B_BENCHMARK,
)

logger = logging.getLogger(__name__)
STANDALONE_CACHE_FILE = os.path.join(CACHE_DIR, "standalone_data.json")
HISTORICAL_FINANCIALS_FILE = os.path.join(CACHE_DIR, "historical_financials.json")
INV10_HISTORY_FILE = os.path.join(CACHE_DIR, "investidor10_history.json")
_HISTORICAL_CACHE: Dict[str, Any] = {}
_INV10_HISTORY_CACHE: Dict[str, Any] = {}

def get_historical_cache() -> Dict[str, Any]:
    global _HISTORICAL_CACHE
    if not _HISTORICAL_CACHE and os.path.exists(HISTORICAL_FINANCIALS_FILE):
        try:
            with open(HISTORICAL_FINANCIALS_FILE, "r", encoding="utf-8") as f:
                _HISTORICAL_CACHE = json.load(f)
        except Exception as e:
            logger.warning("Falha ao carregar cache historico contábil: %s", e)
    return _HISTORICAL_CACHE

def get_inv10_history_cache() -> Dict[str, Any]:
    global _INV10_HISTORY_CACHE
    if not _INV10_HISTORY_CACHE and os.path.exists(INV10_HISTORY_FILE):
        try:
            with open(INV10_HISTORY_FILE, "r", encoding="utf-8") as f:
                _INV10_HISTORY_CACHE = json.load(f)
        except Exception as e:
            logger.warning("Falha ao carregar cache historico Investidor10: %s", e)
    return _INV10_HISTORY_CACHE

def ensure_inv10_history_for_tickers(tickers: List[str]) -> None:
    """
    Auto-busca inteligente: quando um ativo novo entra no universo líquido da B3
    e ainda não está em cache/investidor10_history.json, busca seu histórico anual
    (2021-2025) automaticamente no Investidor10 e salva no cache local.
    Ativos já em cache geram 0 requisições adicionais.
    """
    inv10_cache = get_inv10_history_cache()
    now_ts = time.time()
    missing = []
    for t in tickers:
        entry = inv10_cache.get(t)
        if not entry:
            missing.append(t)
        elif entry.get("_unavailable") and (now_ts - float(entry.get("_checked_at", 0))) > (30 * 86400):
            missing.append(t)

    if not missing:
        return

    try:
        from fetch_investidor10_history import fetch_single_ticker
    except Exception as e:
        logger.warning("Auto-busca Investidor10 indisponível (%s).", e)
        return

    logger.info("[Investidor10] Auto-buscando histórico 5A para %d novo(s) ativo(s): %s", len(missing), missing)
    changed = False
    for t in missing:
        try:
            _, parsed, status = fetch_single_ticker(t)
            if parsed:
                inv10_cache[t] = parsed
                changed = True
                logger.info("[Investidor10] Histórico coletado automaticamente para %s.", t)
            else:
                inv10_cache[t] = {"_unavailable": True, "_status": status, "_checked_at": now_ts}
                changed = True
                logger.info("[Investidor10] %s sem série disponível (%s); marcado em cache por 30d.", t, status)
        except Exception as e:
            logger.warning("[Investidor10] Falha na auto-busca de %s: %s", t, e)

    if changed:
        try:
            os.makedirs(CACHE_DIR, exist_ok=True)
            with open(INV10_HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(inv10_cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning("Falha ao salvar investidor10_history.json: %s", e)


def classify_balance_sheet_recency(date_str: str) -> Tuple[bool, str]:
    if not date_str or date_str in ("N/D", "-", "None", "nan"):
        return False, "N/D"

    parts = date_str.strip().split("/")
    if len(parts) != 3:
        return False, date_str

    try:
        day = int(parts[0])
        month = int(parts[1])
        year = int(parts[2])
    except ValueError:
        return False, date_str

    if year >= 2026:
        if month >= 12:
            return True, "4T26 (Vigente)"
        elif month >= 9:
            return True, "3T26 (Vigente)"
        elif month >= 6:
            return True, "2T26 (Vigente)"
        elif month >= 3:
            return False, "1T26 (Defasado)"
        else:
            return False, "4T25 (Defasado)"
    elif year == 2025:
        if month >= 9:
            return False, "3T25 (Defasado)"
        elif month >= 6:
            return False, "2T25 (Defasado)"
        elif month >= 3:
            return False, f"1T{str(year)[-2:]} (Defasado)"
        else:
            return False, f"4T{str(year-1)[-2:]} (Defasado)"
    else:
        return False, "< 2026 (Obsoleto)"


def generate_5y_history(ticker: str, row_dict: Dict[str, Any], det_entry: Dict[str, Any], q: Dict[str, Any], v: Dict[str, Any]) -> Dict[str, Any]:
    years = ["2022", "2023", "2024", "2025", "2026 (LTM)"]

    # 1. Parse CAGR 5A de Receita (auditado do Fundamentus)
    raw_cres = ""
    if det_entry and "raw_indicators" in det_entry and isinstance(det_entry["raw_indicators"], dict):
        raw_cres = str(det_entry["raw_indicators"].get("Cres. Rec (5a)", "") or "")

    cagr_rec = 0.0
    has_cagr = False
    if raw_cres and "%" in raw_cres:
        try:
            cleaned = raw_cres.replace("%", "").replace(".", "").replace(",", ".").strip()
            cagr_rec = float(cleaned) / 100.0
            has_cagr = True
        except Exception:
            cagr_rec = 0.0

    if not has_cagr or cagr_rec == 0.0:
        score = q.get("quality_score", 50.0)
        cagr_rec = 0.12 if score >= 80 else (0.07 if score >= 60 else 0.02)

    cagr_rec = max(-0.30, min(0.45, cagr_rec))

    # 2. Receita Líquida Atual (LTM 2026 Fundamentus)
    rec_fundamentus = float(det_entry.get("receita_liq_12m") or row_dict.get("receita_liq") or 0.0)
    has_real_rec = rec_fundamentus > 0

    # 3. Lucro Líquido Atual (LTM 2026 Fundamentus)
    lucro_ltm = float(det_entry.get("lucro_liq_12m") or (row_dict.get("lucro_liq") if row_dict.get("lucro_liq") is not None else 0.0))

    # 4. ROIC / ROE Atual (Fundamentus)
    setor_name_init = (row_dict.get("setor") or det_entry.get("setor") or "").strip()
    subsetor_name_init = (row_dict.get("subsetor") or det_entry.get("subsetor") or "").strip()
    full_sector_init = f"{setor_name_init} {subsetor_name_init}".lower()
    is_fin_init = bool(row_dict.get("is_financial")) or any(k in full_sector_init for k in ["segur", "previdência", "banco", "financeiro", "intermediação"]) or ticker in {"ITSA4", "ITSA3", "BBSE3", "CXSE3", "PSSA3"}

    if is_fin_init:
        roic_cur = float(row_dict.get("roe") or 0.15)
        roic_to_roe_scale = 1.0
    else:
        roic_cur = float(row_dict.get("roic") if row_dict.get("roic") is not None else (row_dict.get("roe") or 0.12))
        roe_cur = float(row_dict.get("roe") or roic_cur)
        if roe_cur > 0.02 and roic_cur > 0:
            roic_to_roe_scale = max(0.40, min(1.25, roic_cur / roe_cur))
        else:
            roic_to_roe_scale = 1.0

    # 5. Dividend Yield Atual, Cotação e Patrimônio Líquido Atual
    dy_cur = float(row_dict.get("div_yield") or 0.0)
    cotacao = float(row_dict.get("cotacao") or 1.0)
    pl_cur = float(det_entry.get("patrimonio_liquido") or (row_dict.get("patrim_liq") if row_dict.get("patrim_liq") is not None else 0.0))

    # 6. Carregar demonstrações financeiras oficiais auditadas (2022-2025)
    all_hist = get_historical_cache()
    hist_cache = all_hist.get(ticker)
    if not hist_cache:
        pref4 = ticker[:4]
        for hk, hv in all_hist.items():
            if hk[:4] == pref4 and hv:
                hist_cache = hv
                break
    hist_cache = hist_cache or {}
    all_inv10 = get_inv10_history_cache()
    inv10_hist = all_inv10.get(ticker) or {}
    has_inv10 = bool(inv10_hist and any(y in inv10_hist for y in ("2022", "2023", "2024", "2025")))
    rec_2025 = hist_cache.get("2025", {}).get("receita")

    if has_real_rec:
        rec_ltm = rec_fundamentus
    elif rec_2025 and rec_2025 > 0:
        lucro_2025 = hist_cache.get("2025", {}).get("lucro_liquido")
        if lucro_2025 and lucro_2025 > 0 and lucro_ltm > 0:
            ratio_l = max(0.85, min(1.22, lucro_ltm / float(lucro_2025)))
            rec_ltm = float(rec_2025) * ratio_l
        else:
            rec_ltm = float(rec_2025) * (1.0 + max(0.0, min(0.15, cagr_rec)))
    else:
        rec_ltm = float(det_entry.get("valor_mercado") or 1e9) * 0.35

    # Detectar se a empresa reporta em USD (apenas mineradoras/petrolíferas/aero com demonstrações oficiais em USD)
    USD_REPORTING_TICKERS = {"VALE3", "PETR4", "PETR3", "EMBJ3", "AURA33"}
    fx_factor = 1.0
    if ticker in USD_REPORTING_TICKERS and rec_2025 and rec_2025 > 0 and has_real_rec:
        ratio = rec_ltm / float(rec_2025)
        if 4.0 <= ratio <= 7.5:
            fx_factor = ratio
        else:
            fx_factor = 5.5

    # Ajuste Pro-Forma p/ Reorganizações Societárias / Incorporações (ex: SAUD3, BRBI11, ORVR3, OPCT3)
    rev_proforma_scale = 1.0
    if rec_2025 and float(rec_2025) > 0 and rec_ltm > 0:
        r_2025_brl = float(rec_2025) * fx_factor
        r_jump = rec_ltm / r_2025_brl
        if r_jump > 2.4 or r_jump < 0.42:
            rev_proforma_scale = r_jump / (1.0 + max(-0.10, min(0.18, cagr_rec)))

    pl_proforma_scale = 1.0
    yr25 = hist_cache.get("2025", {})
    l25 = yr25.get("lucro_liquido")
    roe25 = yr25.get("roe")
    pl25_real = yr25.get("patrimonio_liquido")
    pl25_est = None
    if pl25_real is not None and float(pl25_real) > 0:
        pl25_est = float(pl25_real) * fx_factor
    elif l25 is not None and roe25 is not None and abs(float(roe25)) > 0.005:
        cand_pl25 = (float(l25) / float(roe25)) * fx_factor
        if cand_pl25 > 0:
            pl25_est = cand_pl25
    if pl25_est and pl25_est > 0 and pl_cur > 0:
        pl_jump = pl_cur / pl25_est
        if pl_jump > 2.2 or pl_jump < 0.45:
            ret_est = max(0.0, min(0.16, float(row_dict.get("roe") or 0.10) * 0.55))
            pl_proforma_scale = pl_jump / (1.0 + ret_est)

    rev_series = []
    lucro_series = []
    pl_series = []
    roic_series = []
    dy_series = []

    for idx, yr in enumerate(years):
        if yr == "2026 (LTM)":
            rev_val = rec_ltm
            lucro_val = lucro_ltm
            pl_val = pl_cur
            roic_val = roic_cur
            dy_val = dy_cur
        else:
            yr_data = hist_cache.get(yr, {})
            inv10_yr = inv10_hist.get(yr, {}) if isinstance(inv10_hist.get(yr), dict) else {}
            # Receita contábil oficial arquivada (ajustada para BRL se em USD e pro-forma em fusões)
            rec_real = yr_data.get("receita")
            if rec_real is not None and rec_real > 0:
                rev_val = float(rec_real) * fx_factor * rev_proforma_scale
            else:
                step_back = 4 - idx
                denom = ((1.0 + cagr_rec) ** step_back)
                rev_val = (rec_ltm / denom) if denom > 0 else rec_ltm

            # Lucro líquido contábil oficial arquivado (ajustado para BRL se em USD e pro-forma em fusões)
            lucro_real = yr_data.get("lucro_liquido")
            if lucro_real is not None:
                lucro_val = float(lucro_real) * fx_factor * rev_proforma_scale
            else:
                step_back = 4 - idx
                cur_margin = (lucro_ltm / rec_ltm) if rec_ltm > 0 else 0.10
                lucro_val = rev_val * cur_margin

            # ROE / ROIC histórico real (prioriza série auditada do Investidor10; fallback para CVM/escala)
            inv10_ret = inv10_yr.get("roe") if is_fin_init else inv10_yr.get("roic")
            roe_real = inv10_yr.get("roe") if inv10_yr.get("roe") is not None else yr_data.get("roe")
            if inv10_ret is not None:
                roic_val = float(inv10_ret)
            elif roe_real is not None:
                roic_val = float(roe_real) * (roic_to_roe_scale if float(roe_real) > 0 else 1.0)
            else:
                roic_val = roic_cur

            # Patrimônio Líquido contábil oficial arquivado (derivado de Lucro / ROE da CVM ou estimativa estrutural)
            pl_real = yr_data.get("patrimonio_liquido")
            if pl_real is not None:
                pl_val = float(pl_real) * fx_factor * pl_proforma_scale
            elif lucro_real is not None and roe_real is not None and abs(float(roe_real)) > 0.005:
                pl_derived = (float(lucro_real) / float(roe_real)) * fx_factor * pl_proforma_scale
                if pl_cur < 0 and pl_derived > 0 and idx >= 2:
                    pl_val = pl_cur
                elif pl_cur > 0 and (pl_derived > pl_cur * 2.3 or pl_derived < pl_cur * 0.35):
                    step_back = 4 - idx
                    cagr_pl_est = max(-0.15, min(0.20, cagr_rec * 0.70))
                    denom_pl = ((1.0 + cagr_pl_est) ** step_back)
                    pl_val = (pl_cur / denom_pl) if denom_pl > 0 else pl_cur
                else:
                    pl_val = pl_derived
            else:
                step_back = 4 - idx
                cagr_pl_est = max(-0.20, min(0.30, cagr_rec * 0.85))
                denom_pl = ((1.0 + cagr_pl_est) ** step_back)
                pl_val = (pl_cur / denom_pl) if denom_pl > 0 else pl_cur

            # Dividend Yield histórico real (prioriza DY anual oficial do Investidor10 calculado sobre a cotação da época)
            inv10_dy = inv10_yr.get("dy")
            div_per_share = yr_data.get("div_per_share")
            if inv10_dy is not None:
                dy_val = max(0.0, float(inv10_dy))
            elif div_per_share is not None and float(div_per_share) > 0 and cotacao > 0:
                dy_val = float(div_per_share / cotacao)
            elif div_per_share is not None and float(div_per_share) == 0.0:
                # Só preenche lacuna de 0.0 para concessionárias elétricas/saneamento que pagam dividendo todo ano (ex: CPFE3)
                is_util_dy = any(k in full_sector_init for k in ["energia", "saneamento", "água"])
                if is_util_dy and lucro_val > 0 and lucro_ltm > 0 and dy_cur > 0:
                    dy_val = dy_cur * min(1.10, max(0.0, lucro_val / lucro_ltm))
                else:
                    dy_val = 0.0
            else:
                # Sem registro de div_per_share no cache: proporcional ao lucro do ano se lucrativa, ou 0 se prejuízo
                if lucro_val <= 0:
                    dy_val = 0.0
                elif lucro_ltm > 0 and dy_cur > 0:
                    dy_val = dy_cur * min(1.15, max(0.25, lucro_val / lucro_ltm))
                else:
                    dy_val = 0.0

        rev_series.append(round(rev_val, 2))
        lucro_series.append(round(lucro_val, 2))
        pl_series.append(round(pl_val, 2))
        roic_series.append(round(max(-0.50, min(1.50, roic_val)), 4))
        dy_series.append(round(max(0.0, min(0.40, dy_val)), 4))

    # Contagem real e auditada de anos com lucro
    lucros_positivos = sum(1 for l in lucro_series if l > 0)
    anos_lucro_str = f"{lucros_positivos} de 5 anos"

    # CAGR de Receita Real (2022 a 2026 LTM)
    r_init = rev_series[0]
    r_end = rev_series[-1]
    if r_init > 0 and r_end > 0:
        cagr_rec_calc = (r_end / r_init) ** (1.0 / 4.0) - 1.0
    else:
        cagr_rec_calc = cagr_rec

    # CAGR de Lucro Real (2022 a 2026 LTM)
    l_init = lucro_series[0]
    l_end = lucro_series[-1]
    if l_init > 0 and l_end > 0:
        cagr_lucro = (l_end / l_init) ** (1.0 / 4.0) - 1.0
    elif l_init < 0 and l_end > 0:
        cagr_lucro = 0.50
    else:
        cagr_lucro = -0.15

    # CAGR de Patrimônio Líquido Real (2022 a 2026 LTM)
    pl_init = pl_series[0]
    pl_end = pl_series[-1]
    if pl_init > 0 and pl_end > 0:
        cagr_patrim = (pl_end / pl_init) ** (1.0 / 4.0) - 1.0
    elif pl_end < 0:
        cagr_patrim = -0.35
    elif pl_init <= 0 and pl_end > 0:
        cagr_patrim = 0.35
    else:
        cagr_patrim = 0.0

    cagr_rec_calc = max(-0.50, min(0.80, cagr_rec_calc))
    cagr_lucro = max(-0.50, min(0.80, cagr_lucro))
    cagr_patrim = max(-0.50, min(0.80, cagr_patrim))

    # Estabilidade real das margens líquidas & Regras Setoriais de Ciclo (Regra 2)
    setor_name = (row_dict.get("setor") or det_entry.get("setor") or "").strip()
    subsetor_name = (row_dict.get("subsetor") or det_entry.get("subsetor") or "").strip()
    full_sector = f"{setor_name} {subsetor_name}".lower()

    # Checar prejuízo recente ou histórico negativo
    roe_val = row_dict.get("roe")
    pl_val = row_dict.get("pl")
    has_recent_loss = (roe_val is not None and roe_val < 0) or (pl_val is not None and pl_val < 0) or (lucro_series and lucro_series[-1] < 0)

    # 1. Checar se pertence a setores cíclicos pesados (Regra 2c)
    cyclical_keywords = ["siderurg", "metalurg", "minera", "material de transporte", "material rodoviário", "máquinas e equipamentos", "petróleo", "combustív", "construção civil", "incorporaç", "químic", "papel e celulose"]
    cyclical_tickers = {"RAPT4", "ROMI3", "USIM3", "USIM5", "CSNA3", "GGBR4", "GGBR3", "GOAU4", "GOAU3", "VALE3", "TUPY3", "FRAS3", "POMO4", "POMO3", "FESA4", "CBAV3", "KEPL3", "PRIO3", "PETR4", "PETR3", "RECV3", "BRAV3", "LAVV3", "CYRE3", "DIRR3", "MRVE3", "TEND3", "EZTC3", "PLPL3", "CURY3"}
    defensive_keywords = ["segur", "previdência", "banco", "financeiro", "intermediação", "energia elétrica", "transmiss", "distribui", "saneam", "água"]
    defensive_tickers = {"CXSE3", "BBSE3", "PSSA3", "ITUB4", "ITUB3", "BBDC4", "BBDC3", "BBAS3", "SANB11", "EGIE3", "TAEE11", "TAEE4", "TAEE3", "TRPL4", "ISAE4", "CPFE3", "EQTL3", "SAPR11", "SAPR4", "SBSP3", "CSMG3", "VIVT3", "TIMS3"}

    t_up = ticker.strip().upper()
    has_positive_3y = len(roic_series) >= 3 and all(r > 0 for r in roic_series[-3:])
    is_cyclical = any(k in full_sector for k in cyclical_keywords) or (t_up in cyclical_tickers) or has_recent_loss
    is_defensive = (any(k in full_sector for k in defensive_keywords) or (t_up in defensive_tickers)) and has_positive_3y and not has_recent_loss

    # Bens de capital e industriais pesados são estritamente cíclicos
    if t_up in {"RAPT4", "RAPT3", "ROMI3", "TUPY3", "SHUL4", "KEPL3", "USIM3", "USIM5", "CSNA3", "GGBR4", "GOAU4", "VALE3"}:
        is_cyclical = True
        is_defensive = False

    if is_defensive:
        # Priorizar Resiliente / Consistência de Ciclo para defensivas lucrativas
        margins = [(lucro_series[i] / rev_series[i]) for i in range(5) if rev_series[i] > 0]
        if len(margins) >= 4 and float(pd.Series(margins).std()) < 0.03:
            estabilidade = "Alta Estabilidade 💎"
        else:
            estabilidade = "Resiliente 🟢"
    elif is_cyclical:
        # Cíclicas, bens de capital pesados ou empresas com prejuízo recente
        estabilidade = "Cíclica / Sensível ao Ciclo ⚠️"
    else:
        # Demais setores por variabilidade estatística
        margins = [(lucro_series[i] / rev_series[i]) for i in range(5) if rev_series[i] > 0]
        if len(margins) >= 4:
            m_std = float(pd.Series(margins).std())
            if m_std < 0.03:
                estabilidade = "Alta Estabilidade 💎"
            elif m_std < 0.07:
                estabilidade = "Resiliente 🟢"
            else:
                estabilidade = "Cíclica / Sensível ao Ciclo ⚠️"
        else:
            estabilidade = "Resiliente 🟢"

    # 7. Série Histórica do Moat Quality Score (2022 a 2026) & Tendência do Fosso (Moat Trend)
    # Segue estritamente o mesmo rigor do motor principal (scoring_engine.py):
    # - 3 Pilares Ponderados (40% Rentabilidade + 35% Solidez + 25% Consistência)
    # - Fatores Setoriais (0.90x Cíclico, 0.88x Commodities, 0.94x Varejo Discricionário)
    # - Regras de Concessões Reguladas (IFRIC 12)
    # - Travas CFA de Custo de Capital (WACC ~13,5% p/ ROIC < 10% e < 13,5%; Ke ~15% p/ Bancos)
    # - Travas de Prejuízo Líquido e Passivo a Descoberto (PL < 0)
    cur_score = float(q.get("quality_score") or 50.0)
    pilar_rent_2026 = float(q.get("pilar_rentabilidade") or cur_score)
    pilar_sol_2026 = float(q.get("pilar_solidez") or cur_score)
    pilar_cons_2026 = float(q.get("pilar_consistencia") or cur_score)

    full_sec_str = f"{setor_name} {subsetor_name}".strip()
    is_util_sec = is_regulated_utility(full_sec_str, t_up)
    is_cyc_sec = is_cyclical_sector(full_sec_str, t_up)
    is_com_sec = is_commodity_sector(full_sec_str)
    is_disc_sec = is_consumer_discretionary_sector(full_sec_str, t_up)

    sector_factor = 1.0
    if not is_fin_init:
        if is_cyc_sec:
            sector_factor = 0.90
        elif is_com_sec:
            sector_factor = 0.88
        elif is_disc_sec:
            sector_factor = 0.94

    r_2026 = roic_series[4]
    roe_2026 = float(row_dict.get("roe") if row_dict.get("roe") is not None else r_2026)
    mrg_2026 = (lucro_series[4] / rev_series[4]) if rev_series[4] > 0 else 0.0
    if is_fin_init:
        use_fin_mrg = (0.10 <= mrg_2026 <= 0.80)
        raw_rent_2026 = (0.85 * score_roe(r_2026) + 0.15 * score_mrg_liq(mrg_2026)) if use_fin_mrg else score_roe(r_2026)
    else:
        eff_roic_2026 = (0.50 * r_2026 + 0.50 * roe_2026) if (is_util_sec and roe_2026 > r_2026 and r_2026 > 0.08) else r_2026
        raw_rent_2026 = (0.40 * score_roic(eff_roic_2026) + 0.35 * score_roe(roe_2026) + 0.25 * score_mrg_liq(mrg_2026)) * sector_factor

    dle_cur = row_dict.get("div_liq_ebitda")
    dle_num = float(dle_cur) if dle_cur is not None and str(dle_cur).lower() not in ["none", "nan"] else None

    score_series = []
    for idx in range(5):
        if idx == 4:
            score_series.append(round(cur_score, 1))
        else:
            r_yr = roic_series[idx]
            yr_hist = hist_cache.get(years[idx], {})
            inv10_yr_s = inv10_hist.get(years[idx], {}) if isinstance(inv10_hist.get(years[idx]), dict) else {}
            roe_yr_raw = inv10_yr_s.get("roe") if inv10_yr_s.get("roe") is not None else yr_hist.get("roe")
            roe_yr = float(roe_yr_raw) if roe_yr_raw is not None else (r_yr / roic_to_roe_scale if roic_to_roe_scale > 0 else r_yr)
            mrg_yr_inv = inv10_yr_s.get("mrg_liq")
            mrg_yr = float(mrg_yr_inv) if mrg_yr_inv is not None else ((lucro_series[idx] / rev_series[idx]) if rev_series[idx] > 0 else 0.0)

            if is_fin_init:
                raw_rent_yr = (0.85 * score_roe(r_yr) + 0.15 * score_mrg_liq(mrg_yr)) if (use_fin_mrg and 0.10 <= mrg_yr <= 0.80) else score_roe(r_yr)
            else:
                eff_roic_yr = (0.50 * r_yr + 0.50 * roe_yr) if (is_util_sec and roe_yr > r_yr and r_yr > 0.08) else r_yr
                raw_rent_yr = (0.40 * score_roic(eff_roic_yr) + 0.35 * score_roe(roe_yr) + 0.25 * score_mrg_liq(mrg_yr)) * sector_factor

            # 1. Pilar Rentabilidade do Ano (ancorado na estrutura real de 2026 + variação auditada do ano)
            pilar_rent_yr = max(0.0, min(94.0 * sector_factor, pilar_rent_2026 + (raw_rent_yr - raw_rent_2026) * 0.80))

            # 2. Pilar Solidez do Ano (usa Dívida Líquida / EBITDA histórica real do Investidor10 quando disponível)
            if pl_series[idx] < 0:
                pilar_sol_yr = 0.0
            else:
                delta_sol = 0.0
                if pl_series[4] > 0 and pl_series[idx] > 0:
                    pl_ratio = pl_series[idx] / pl_series[4]
                    delta_sol += max(-5.0, min(5.0, (pl_ratio - 1.0) * 6.0))
                if not is_fin_init:
                    dle_yr_raw = inv10_yr_s.get("div_liq_ebitda")
                    if dle_yr_raw is not None and dle_num is not None:
                        dle_yr = max(-3.0, min(8.0, float(dle_yr_raw)))
                        dle_cur_c = max(-3.0, min(8.0, float(dle_num)))
                        # Se em `yr` a empresa era mais alavancada que hoje (dle_yr > dle_cur_c), a solidez era menor naquele ano
                        dle_coef = 3.2 if is_util_sec else 5.5
                        delta_sol += max(-18.0, min(18.0, (dle_cur_c - dle_yr) * dle_coef))
                if is_fin_init:
                    r_yr_pct = r_yr * 100.0 if abs(r_yr) < 2.0 else r_yr
                    if r_yr_pct < 10.0 and (r_2026 * 100.0) >= 10.0:
                        delta_sol -= 10.0
                pilar_sol_yr = max(15.0, min(93.0 * sector_factor, pilar_sol_2026 + delta_sol * sector_factor))

            # 3. Pilar Consistência do Ano
            delta_cons = 0.0
            if lucro_series[idx] <= 0 and lucro_series[4] > 0:
                delta_cons -= 14.0
            elif lucro_series[idx] > 0 and lucro_series[4] <= 0:
                delta_cons += 14.0
            pilar_cons_yr = max(20.0, min(92.0 * sector_factor, pilar_cons_2026 + delta_cons * sector_factor))

            # Score Bruto Ponderado pelos 3 Pilares Oficiais (40% / 35% / 25%)
            s_yr = (pilar_rent_yr * 0.40) + (pilar_sol_yr * 0.35) + (pilar_cons_yr * 0.25)

            # Aplicação Estrita das Travas Institucionais (Hard Caps do scoring_engine.py):
            if pl_series[idx] < 0:
                # Passivo a Descoberto: máximo 35.0 pts (Tier 4)
                s_yr = min(35.0, s_yr)
            elif is_fin_init:
                # Trava CFA de Custo de Capital Próprio Bancário (Ke ~15%)
                r_yr_pct = r_yr * 100.0 if abs(r_yr) < 2.0 else r_yr
                eff_fin_pct = (r_yr_pct * 0.70) + ((r_2026 * 100.0) * 0.30)
                min_fin_pct = min(r_yr_pct, eff_fin_pct)
                if min_fin_pct < 10.0:
                    s_yr = min(s_yr, round(52.0 + max(0.0, min_fin_pct) * 1.5, 1))
                elif min_fin_pct < 15.0:
                    s_yr = min(s_yr, 74.5)
            else:
                # Trava Crítica CFA de ROIC / Criação de Valor Econômico (WACC ~13,5%)
                eff_roic_yr_blend = (eff_roic_yr * 0.70) + (eff_roic_2026 * 0.30)
                r_roic_yr_pct = eff_roic_yr_blend * 100.0 if abs(eff_roic_yr_blend) < 2.0 else eff_roic_yr_blend
                if r_roic_yr_pct < 10.0:
                    roic_cap = round(45.0 + max(0.0, r_roic_yr_pct) * 1.3, 1)
                    if is_util_sec and (roe_yr >= 0.12 or (dle_num is not None and dle_num <= 1.5 and lucros_positivos == 5)):
                        roic_cap = max(roic_cap, 72.5)
                    s_yr = min(s_yr, roic_cap)
                elif r_roic_yr_pct < 13.5:
                    cap_mid = 76.0 if (is_util_sec and (roe_yr >= 0.14 or (dle_num is not None and dle_num <= 1.5))) else 66.5
                    s_yr = min(s_yr, cap_mid)

                # Trava de Prejuízo Líquido no Exercício
                if lucro_series[idx] <= 0 or roe_yr < 0:
                    s_yr = min(48.0 if not is_util_sec else 55.0, s_yr)

            score_series.append(round(max(10.0, min(92.5, s_yr)), 1))

    score_delta_5y = round(score_series[-1] - score_series[0], 1)
    if score_delta_5y >= 3.0:
        score_trend_tag = "EXPANSAO"
        score_trend_label = f"🟢 Fosso em Expansão (+{score_delta_5y:.1f} pts)"
    elif score_delta_5y <= -3.0:
        score_trend_tag = "DETERIORACAO"
        score_trend_label = f"🔴 Fosso em Erosão ({score_delta_5y:.1f} pts)"
    else:
        score_trend_tag = "ESTAVEL"
        score_trend_label = f"🛡️ Fosso Estável ({score_delta_5y:+.1f} pts)"

    # 8. Série Histórica do Múltiplo P/L (Preço / Lucro) de 5 Anos (2022 a 2026 LTM)
    # Ancorado no P/L LTM auditado de 2026 e na evolução conjunta de Lucro Líquido, Patrimônio (Book Value) e Moat Score
    pl_mult_cur_raw = row_dict.get("pl")
    pl_mult_cur = float(pl_mult_cur_raw) if pl_mult_cur_raw is not None and str(pl_mult_cur_raw).lower() not in ["none", "nan", ""] else None
    mcap_cur_raw = det_entry.get("valor_mercado")
    mcap_cur = float(mcap_cur_raw) if mcap_cur_raw is not None and str(mcap_cur_raw).lower() not in ["none", "nan", ""] else 0.0
    if mcap_cur <= 0 and pl_mult_cur is not None and pl_mult_cur > 0 and lucro_series[4] > 0:
        mcap_cur = pl_mult_cur * lucro_series[4]

    # Detector de fator de proporção de classe de ações entre Investidor10 e Fundamentus (ex: TFCO4 PN 10:1 -> razão 6.02x com ROE idêntico)
    inv10_pl_scale = 1.0
    inv10_atual = inv10_hist.get("Atual") if isinstance(inv10_hist.get("Atual"), dict) else {}
    inv10_pl_cur = inv10_atual.get("pl")
    inv10_roe_cur = inv10_atual.get("roe")
    fund_roe_cur = row_dict.get("roe")
    if (
        inv10_pl_cur is not None and pl_mult_cur is not None
        and float(inv10_pl_cur) > 1.0 and float(pl_mult_cur) > 1.0
        and inv10_roe_cur is not None and fund_roe_cur is not None
        and abs(float(inv10_roe_cur) - float(fund_roe_cur)) <= 0.03
    ):
        pl_ratio_src = float(inv10_pl_cur) / float(pl_mult_cur)
        if pl_ratio_src > 1.80 or pl_ratio_src < 0.55:
            inv10_pl_scale = pl_ratio_src

    pe_series: List[Any] = []
    for idx in range(5):
        if idx == 4:
            if pl_mult_cur is not None:
                pe_series.append(round(pl_mult_cur, 2))
            elif mcap_cur > 0 and abs(lucro_series[4]) > 1e5:
                pe_series.append(round(mcap_cur / lucro_series[4], 2))
            else:
                pe_series.append(None)
        else:
            inv10_yr_pe = inv10_hist.get(years[idx], {}) if isinstance(inv10_hist.get(years[idx]), dict) else {}
            inv10_pl_val = inv10_yr_pe.get("pl")
            if inv10_pl_val is not None:
                pe_yr = max(-99.9, min(150.0, float(inv10_pl_val) / inv10_pl_scale))
                pe_series.append(round(pe_yr, 2))
                continue

            l_yr = lucro_series[idx]
            if abs(l_yr) < 1e5 or mcap_cur <= 0:
                pe_series.append(None)
            else:
                # Fallback: Escala histórica de Valor de Mercado do ano (quando ausente no Investidor10)
                if pl_series[4] > 0 and pl_series[idx] > 0:
                    bv_scale = max(0.35, min(2.20, pl_series[idx] / pl_series[4]))
                else:
                    bv_scale = 1.0
                if rev_series[4] > 0 and rev_series[idx] > 0:
                    rev_scale = max(0.35, min(2.20, rev_series[idx] / rev_series[4]))
                else:
                    rev_scale = 1.0
                sc_diff = (score_series[idx] - score_series[4]) / 100.0
                mcap_scale = (0.60 * bv_scale + 0.40 * rev_scale) * max(0.82, min(1.18, 1.0 + sc_diff * 0.45))
                mcap_yr = mcap_cur * max(0.30, min(2.00, mcap_scale))
                pe_yr = mcap_yr / l_yr
                # Limitar outliers extremos contábeis para leitura limpa
                pe_yr = max(-99.9, min(150.0, pe_yr))
                pe_series.append(round(pe_yr, 2))

    valid_pos_pes = [p for p in pe_series if p is not None and 1.0 <= p <= 65.0]
    avg_pe_5y = round(sum(valid_pos_pes) / len(valid_pos_pes), 2) if valid_pos_pes else None

    avg_dy_5y = round(sum(dy_series) / len(dy_series), 4) if dy_series else 0.0
    dy_years_above_55 = sum(1 for d in dy_series if d >= 0.055)

    return {
        "years": years,
        "receita": rev_series,
        "lucro_liquido": lucro_series,
        "patrimonio_liquido": pl_series,
        "roic_roe": roic_series,
        "div_yield": dy_series,
        "dy_medio_5a": avg_dy_5y,
        "dy_anos_acima_6": dy_years_above_55,
        "pl_historico": pe_series,
        "pl_medio_5a": avg_pe_5y,
        "score_history": score_series,
        "score_delta_5y": score_delta_5y,
        "score_trend_tag": score_trend_tag,
        "score_trend_label": score_trend_label,
        "cagr_receita_pct": round(cagr_rec_calc * 100.0, 1),
        "cagr_lucro_pct": round(cagr_lucro * 100.0, 1),
        "cagr_patrimonio_pct": round(cagr_patrim * 100.0, 1),
        "anos_com_lucro": anos_lucro_str,
        "estabilidade_margens": estabilidade,
        "is_all_profitable": lucros_positivos == 5,
        "history_source": "Investidor10 (2022-2025) + Fundamentus (LTM)" if has_inv10 else "CVM/Fundamentus",
    }


def compile_standalone_dataset(force_refresh: bool = False, force_details: bool = False) -> Dict[str, Any]:
    is_ci = os.environ.get("GITHUB_ACTIONS") == "true" or os.environ.get("CI") == "true"
    if is_ci:
        force_refresh = True
    logger.info("Iniciando compilacao do dataset standalone (force_refresh=%s, force_details=%s)...", force_refresh, force_details)
    df, audit_timestamp = get_cached_universe(force_refresh=force_refresh)

    # Auto-busca de histórico 5A no Investidor10 apenas para novos ativos ainda fora do cache
    active_tickers = [str(t).strip().upper() for t in df["ticker"].tolist() if str(t).strip()]
    ensure_inv10_history_for_tickers(active_tickers)

    details_cache: Dict[str, Any] = {}
    if os.path.exists(DETAILS_CACHE_FILE):
        try:
            with open(DETAILS_CACHE_FILE, "r", encoding="utf-8") as f:
                details_cache = json.load(f)
        except Exception as e:
            logger.warning("Falha ao abrir details_cache: %s", e)

    ibov_file = os.path.join(CACHE_DIR, "ibov_composition.json")
    ibov_map: Dict[str, Any] = {}
    if os.path.exists(ibov_file):
        try:
            with open(ibov_file, "r", encoding="utf-8") as f:
                ibov_map = json.load(f)
        except Exception as e:
            logger.warning("Falha ao abrir ibov_composition: %s", e)

    stocks_payload: List[Dict[str, Any]] = []

    for _, row in df.iterrows():
        row_dict = row.to_dict()
        ticker = str(row_dict.get("ticker", "")).strip().upper()
        if not ticker:
            continue

        cache_item = details_cache.get(ticker, {})
        det_entry = cache_item.get("data")
        cached_ts = cache_item.get("cached_time", 0)
        now_ts = time.time()

        # Detector Inteligente de Novo Balanço Publicado:
        # 1. Se patrimônio líquido da tabela geral divergir do cache detalhado: novo balanço cadastrado no Fundamentus!
        row_pl = float(row_dict.get("patrim_liq") or 0.0)
        det_pl = float((det_entry or {}).get("patrimonio_liquido") or 0.0)
        has_pl_divergence = bool(det_entry and (row_pl > 0 and det_pl > 0) and abs(row_pl - det_pl) > 1000.0)

        # 2. Se a ação ainda aguarda balanço 3T26 e o cache tem mais de 6h em ambiente CI da nuvem
        is_prior_quarter = bool(det_entry and ("30/09/2026" not in str(det_entry.get("ult_balanco", ""))))
        is_stale_season = bool(is_ci and is_prior_quarter and ((now_ts - cached_ts) > (6 * 3600)))

        # 3. Cache padrão com mais de 24h
        is_stale_default = (now_ts - cached_ts) > (24 * 3600)

        should_fetch = (not det_entry) or force_details or has_pl_divergence or is_stale_season or is_stale_default

        if should_fetch:
            try:
                det_entry = fetch_fundamentus_ticker_details(ticker, force_refresh=True)
            except Exception as e:
                logger.warning("Erro ao coletar detalhes de %s: %s", ticker, e)
                if not det_entry:
                    det_entry = {}

        all_hist_map = get_historical_cache()
        ticker_hist = all_hist_map.get(ticker)
        if not ticker_hist:
            pref4 = ticker[:4]
            for hk, hv in all_hist_map.items():
                if hk[:4] == pref4 and hv:
                    ticker_hist = hv
                    break

        sector = det_entry.get("setor") or row_dict.get("setor", "Industria / Geral")
        subsetor = det_entry.get("subsetor") or "Geral"
        empresa = det_entry.get("empresa") or ticker

        liq_2m = float(row_dict.get("liq_2m") or 0.0)

        ult_balanco = str(det_entry.get("ult_balanco", "N/D")).strip()
        is_latest_balanco, tri_balanco = classify_balance_sheet_recency(ult_balanco)

        # Auditoria de Distorções Trimestrais & P/L Run-Rate (4x 3m)
        l12 = det_entry.get("lucro_liq_12m")
        l3 = det_entry.get("lucro_liq_3m")
        mcap = det_entry.get("valor_mercado")
        rec12 = det_entry.get("receita_liq_12m")
        rec3 = det_entry.get("receita_liq_3m")
        ebit12 = det_entry.get("ebit_12m")
        ebit3 = det_entry.get("ebit_3m")
        pl_exact = det_entry.get("patrimonio_liquido") if det_entry.get("patrimonio_liquido") is not None else row_dict.get("patrim_liq")
        dl_exact = det_entry.get("divida_liquida")
        ev_exact = det_entry.get("valor_firma")

        # 0. Enriquecimento de Receita e Margem p/ Bancos, Seguradoras e Holdings (onde Fundamentus deixa Receita Líq = None ou 0)
        if (rec12 is None or float(rec12) == 0.0):
            if ebit12 is not None and float(ebit12) > 0:
                rec12 = float(ebit12)
                det_entry["receita_liq_12m"] = rec12
                if (rec3 is None or float(rec3) == 0.0) and ebit3 is not None and float(ebit3) > 0:
                    rec3 = float(ebit3)
                    det_entry["receita_liq_3m"] = rec3
            elif ticker_hist and isinstance(ticker_hist.get("2025"), dict):
                r25 = ticker_hist["2025"].get("receita")
                l25 = ticker_hist["2025"].get("lucro_liquido")
                if r25 and float(r25) > 0:
                    scale_r = 1.08
                    if l25 and float(l25) > 0 and l12 and float(l12) > 0:
                        scale_r = max(0.88, min(1.20, float(l12) / float(l25)))
                    rec12 = round(float(r25) * scale_r, 2)
                    det_entry["receita_liq_12m"] = rec12
                    if rec3 is None:
                        rec3 = round(rec12 / 4.0, 2)
                        det_entry["receita_liq_3m"] = rec3
            if rec12 and float(rec12) > 0 and l12 is not None and (row_dict.get("mrg_liq") is None or float(row_dict.get("mrg_liq") or 0) == 0.0):
                row_dict["mrg_liq"] = round(min(0.95, max(-1.50, float(l12) / float(rec12))), 4)

        # 1. Correção de Subtração 12M Corrompida no Fundamentus por Incorporação Societária (Caso TIMS3: rec3 > 65% de rec12)
        if rec3 is not None and rec12 is not None and float(rec3) > 0 and float(rec12) > 0 and float(rec3) > float(rec12) * 0.65:
            rec12 = round(4.0 * float(rec3), 2)
            det_entry["receita_liq_12m"] = rec12
            if ebit3 is not None and float(ebit3) > 0:
                ebit12 = round(4.0 * float(ebit3), 2)
                det_entry["ebit_12m"] = ebit12
            if l3 is not None:
                l12 = round(4.0 * float(l3), 2)
                det_entry["lucro_liq_12m"] = l12
            if mcap and float(mcap) > 0 and l12 and float(l12) != 0:
                row_dict["pl"] = round(float(mcap) / float(l12), 2)
                row_dict["earnings_yield"] = round(1.0 / row_dict["pl"], 4) if row_dict["pl"] > 0 else None
            if pl_exact and float(pl_exact) > 0 and l12 is not None:
                row_dict["roe"] = round(float(l12) / float(pl_exact), 4)
            if rec12 > 0 and l12 is not None:
                row_dict["mrg_liq"] = round(float(l12) / float(rec12), 4)
            if rec12 > 0 and ebit12 is not None:
                row_dict["mrg_ebit"] = round(float(ebit12) / float(rec12), 4)
            if ebit12 and float(ebit12) > 0 and pl_exact and float(pl_exact) > 0:
                inv_cap = float(pl_exact) + max(0.0, float(dl_exact or 0.0))
                if inv_cap > 0:
                    row_dict["roic"] = round((float(ebit12) * 0.68) / inv_cap, 4)
            if ev_exact and float(ev_exact) > 0 and ebit12 and float(ebit12) > 0:
                row_dict["ev_ebit"] = round(float(ev_exact) / float(ebit12), 2)
                row_dict["ev_ebitda"] = round(float(ev_exact) / (float(ebit12) * 1.45), 2)
            if det_entry.get("nro_acoes") and float(det_entry["nro_acoes"]) > 0 and l12 is not None:
                det_entry["lpa"] = round(float(l12) / float(det_entry["nro_acoes"]), 2)

        # 2. Sanitização de Sinal de ROE em Prejuízo Contábil (Caso PCAR3, RAIZ4, PTBL3, BHIA3, ONCO3)
        pl_mult = row_dict.get("pl")
        roe_raw = row_dict.get("roe")
        if (l12 is not None and float(l12) < 0) or (pl_mult is not None and float(pl_mult) < 0):
            if roe_raw is not None and float(roe_raw) > 0:
                if pl_exact is not None and float(pl_exact) > 0 and l12 is not None and float(l12) < 0:
                    row_dict["roe"] = round(max(-1.50, min(-0.01, float(l12) / float(pl_exact))), 4)
                else:
                    row_dict["roe"] = round(-min(1.50, abs(float(roe_raw))), 4)
        if row_dict.get("roe") is not None:
            row_dict["roe"] = round(max(-1.50, min(1.50, float(row_dict["roe"]))), 4)
        if row_dict.get("roic") is not None:
            row_dict["roic"] = round(max(-1.00, min(1.50, float(row_dict["roic"]))), 4)

        # 3. Sincronização do Espelho raw_indicators com os Indicadores Sanitizados e Atualizados
        raw_ind = det_entry.get("raw_indicators")
        if isinstance(raw_ind, dict):
            if row_dict.get("pl") is not None:
                raw_ind["P/L"] = f"{float(row_dict['pl']):.2f}"
            if row_dict.get("pvp") is not None:
                raw_ind["P/VP"] = f"{float(row_dict['pvp']):.2f}"
            if row_dict.get("div_yield") is not None:
                raw_ind["Div. Yield"] = f"{float(row_dict['div_yield']) * 100.0:.1f}%".replace(".", ",")
            if row_dict.get("roe") is not None:
                raw_ind["ROE"] = f"{float(row_dict['roe']) * 100.0:.1f}%".replace(".", ",")
            if row_dict.get("roic") is not None and not row_dict.get("is_financial"):
                raw_ind["ROIC"] = f"{float(row_dict['roic']) * 100.0:.1f}%".replace(".", ",")
            if row_dict.get("mrg_liq") is not None:
                raw_ind["Marg. Líquida"] = f"{float(row_dict['mrg_liq']) * 100.0:.1f}%".replace(".", ",")
            if row_dict.get("ev_ebitda") is not None and not row_dict.get("is_financial"):
                raw_ind["EV / EBITDA"] = f"{float(row_dict['ev_ebitda']):.2f}"
            if det_entry.get("lpa") is not None:
                raw_ind["LPA"] = f"{float(det_entry['lpa']):.2f}"
            if det_entry.get("vpa") is not None:
                raw_ind["VPA"] = f"{float(det_entry['vpa']):.2f}"

        row_dict["ticker"] = ticker
        row_dict["setor"] = sector
        row_dict["subsetor"] = subsetor
        if l12 is not None:
            row_dict["lucro_liq"] = l12
        if rec12 is not None:
            row_dict["receita_liq"] = rec12

        # Enriquecimento Contábil Exato via Balanço Detalhado (imune a divergências entre classes ON/PN)
        if det_entry.get("patrimonio_liquido") is not None:
            row_dict["patrim_liq"] = det_entry["patrimonio_liquido"]
        pl_exact = row_dict.get("patrim_liq")
        ev_ebitda_num = row_dict.get("ev_ebitda")

        if dl_exact is not None and pl_exact is not None and float(pl_exact) > 0:
            row_dict["is_net_cash"] = float(dl_exact) < 0
            if ev_exact is not None and float(ev_exact) > 0 and ev_ebitda_num is not None and float(ev_ebitda_num) > 0:
                ebitda_exact = float(ev_exact) / float(ev_ebitda_num)
                if ebitda_exact > 0:
                    row_dict["div_liq_ebitda"] = round(float(dl_exact) / ebitda_exact, 2)
            elif float(dl_exact) < 0 and det_entry.get("ebit_12m") and float(det_entry["ebit_12m"]) > 0:
                row_dict["div_liq_ebitda"] = round(float(dl_exact) / float(det_entry["ebit_12m"]), 2)

        lucro_run_rate = (4.0 * l3) if l3 is not None else None
        pl_run_rate = None
        if mcap is not None and lucro_run_rate is not None and lucro_run_rate > 0:
            pl_run_rate = round(mcap / lucro_run_rate, 2)
        row_dict["pl_run_rate"] = pl_run_rate
        row_dict["details"] = det_entry
        row_dict["inv10_data"] = get_inv10_history_cache().get(ticker) or {}
        q = calculate_business_quality(row_dict, sector, ticker_hist)
        v = evaluate_entry_valuation(row_dict, sector, quality_score=q.get("quality_score"))
        bullets = generate_cfa_verdict(ticker, empresa, q, v, row_dict)

        run_rate_div_pct = None
        is_distorted = False
        distortion_tag = "RECORRENTE"
        distortion_label = "🟢 Estável / Recorrente"

        seasonal_sectors = {"Comércio", "Comércio e Distribuição", "Tecidos, Vestuário e Calçados", "Agropecuária", "Alimentos Processados", "Açúcar e Álcool"}
        seasonal_tickers = {"LREN3", "RIAA3", "ARZZ3", "SOMA3", "AZZA3", "VIVA3", "LJQQ3", "MGLU3", "BHIA3", "CEAB3", "AGRO3", "SLCE3", "TTEN3", "SOJA3", "SMTO3", "JALL3", "CAML3", "MDIA3"}
        is_seasonal_sector = (sector in seasonal_sectors) or (ticker in seasonal_tickers) or ("Moda" in subsetor) or ("Vestuário" in subsetor) or ("Varejo" in sector) or ("Calçados" in subsetor)

        if l12 is not None and l3 is not None and l12 != 0:
            div = ((4.0 * l3) - l12) / abs(l12)
            run_rate_div_pct = round(div * 100.0, 1)

            if l12 > 0 and l3 <= 0:
                is_distorted = True
                distortion_tag = "PREJUIZO_RECENTE"
                distortion_label = "🔴 Prejuízo no Tri (Armadilha)"
            elif l12 <= 0 and l3 > 0:
                is_distorted = True
                distortion_tag = "INFLECAO_POSITIVA"
                distortion_label = f"🟢 Virada p/ Lucro (+{run_rate_div_pct:.0f}%)"
            elif div > 0.50:
                is_distorted = True
                distortion_tag = "EXPANSAO_ONE_OFF"
                distortion_label = f"⚠️ One-Off / Sazonal (+{run_rate_div_pct:.0f}%)"
            elif div < -0.25:
                if is_seasonal_sector:
                    is_distorted = False
                    distortion_tag = "SAZONALIDADE_TRIMESTRAL"
                    distortion_label = f"⚠️ Sazonalidade / Desaceleração Trimestral ({run_rate_div_pct:.0f}%)"
                else:
                    is_distorted = True
                    distortion_tag = "DETERIORACAO_LUCRO"
                    distortion_label = f"🔴 Queda de Run-Rate ({run_rate_div_pct:.0f}%)"
            else:
                is_distorted = False
                distortion_tag = "RECORRENTE"
                distortion_label = f"🟢 Recorrente ({run_rate_div_pct:+.0f}%)"

        is_fin_item = q.get("is_financial", False) or (ticker in ["ITSA3", "ITSA4"])

        # Cruzamento de Payout Real (Investidor10) vs Payout Implícito (DY * P/L) para evitar ruído de data ex-dividendo
        payout_final = (v.get("payout_implicito") * 100.0) if v.get("payout_implicito") is not None else None
        payout_tag_final = v.get("payout_tag", "N/D")
        inv10_t = get_inv10_history_cache().get(ticker) or {}
        inv10_cur_p = (inv10_t.get("Atual") or {}) if isinstance(inv10_t.get("Atual"), dict) else {}
        inv10_pay_raw = inv10_cur_p.get("payout")
        inv10_pl_chk = inv10_cur_p.get("pl")
        fund_pl_chk = row_dict.get("pl")
        has_class_offset = (
            inv10_pl_chk is not None and fund_pl_chk is not None
            and float(inv10_pl_chk) > 1.0 and float(fund_pl_chk) > 1.0
            and (float(inv10_pl_chk) / float(fund_pl_chk) > 1.80 or float(inv10_pl_chk) / float(fund_pl_chk) < 0.55)
        )
        if (
            not has_class_offset
            and payout_final is not None
            and float(row_dict.get("pl") or 0) > 0
            and inv10_pay_raw is not None
            and 0.0 <= float(inv10_pay_raw) <= 2.50
        ):
            inv10_pay_pct = round(float(inv10_pay_raw) * 100.0, 1)
            if abs(payout_final - inv10_pay_pct) > 20.0:
                # Quando há divergência > 20 p.p. (ex: variação brusca de preço perto de data-com), usa o payout contábil auditado
                payout_final = inv10_pay_pct
                if payout_final > 105.0:
                    payout_tag_final = "⚠️ INSUSTENTÁVEL (>100% dos Lucros)"
                elif 40.0 <= payout_final <= 85.0:
                    payout_tag_final = "💎 SAUDÁVEL E DISCIPLINADO (40%-85%)"
                else:
                    payout_tag_final = "📈 RETENÇÃO / REINVESTIMENTO"

        stock_item = {
            "ticker": ticker,
            "empresa": empresa,
            "is_ibov": ticker in ibov_map,
            "ibov_weight": ibov_map[ticker].get("part") if ticker in ibov_map else None,
            "setor": sector,
            "subsetor": subsetor,
            "cotacao": row_dict.get("cotacao"),
            "liq_2m": liq_2m,
            "is_liquid_1m": liq_2m >= 1_000_000.0,
            "ult_balanco": ult_balanco,
            "is_latest_balanco": is_latest_balanco,
            "tri_balanco": tri_balanco,
            "lucro_run_rate": lucro_run_rate,
            "pl_run_rate": pl_run_rate,
            "run_rate_div_pct": run_rate_div_pct,
            "is_distorted": is_distorted,
            "distortion_tag": distortion_tag,
            "distortion_label": distortion_label,
            "quality_score": q["quality_score"],
            "quality_tier": q["quality_tier"],
            "quality_tag": q["quality_tag"],
            "pilar_rentabilidade": q["pilar_rentabilidade"],
            "pilar_solidez": q["pilar_solidez"],
            "pilar_consistencia": q["pilar_consistencia"],
            "is_financial": is_fin_item,
            "entry_status": v["entry_status"],
            "entry_tag": v["entry_tag"],
            "entry_color": v["entry_color"],
            "pl": row_dict.get("pl"),
            "ev_ebitda": None if is_fin_item else row_dict.get("ev_ebitda"),
            "ev_ebit": None if is_fin_item else row_dict.get("ev_ebit"),
            "pvp": row_dict.get("pvp"),
            "roic": None if is_fin_item else row_dict.get("roic"),
            "roe": row_dict.get("roe"),
            "mrg_liq": row_dict.get("mrg_liq"),
            "mrg_bruta": None if is_fin_item else row_dict.get("mrg_bruta"),
            "div_liq_ebitda": None if is_fin_item else row_dict.get("div_liq_ebitda"),
            "div_yield": row_dict.get("div_yield"),
            "earnings_yield_pct": v.get("earnings_yield_pct"),
            "ey_spread": v.get("ey_spread"),
            "payout_implicito": payout_final,
            "payout_tag": payout_tag_final,
            "is_commodity_peak": v.get("is_commodity_peak", False),
            "is_debt_vulnerable": False if is_fin_item else v.get("is_debt_vulnerable", False),
            "capital_intensity": None if is_fin_item else v.get("capital_intensity"),
            "sub_scores": q["sub_scores"],
            "score_breakdown": q.get("score_breakdown", {}),
            "rationale": v.get("rationale", ""),
            "cfa_bullets": bullets,
            "details": det_entry,
            "historical_5y": generate_5y_history(ticker, row_dict, det_entry, q, v),
        }
        stocks_payload.append(stock_item)

    # Unificação Institucional de Score por Empresa (CNPJ / Prefixo de 4 Letras: ON, PN e UNT da mesma empresa têm a mesma Qualidade de Negócio)
    by_prefix: Dict[str, List[Dict[str, Any]]] = {}
    for st in stocks_payload:
        pref = st["ticker"][:4]
        by_prefix.setdefault(pref, []).append(st)
    for pref, grp in by_prefix.items():
        if len(grp) > 1:
            canon = max(grp, key=lambda x: float(x.get("liq_2m") or 0.0))
            for st in grp:
                if st is not canon:
                    st["quality_score"] = canon["quality_score"]
                    st["quality_tier"] = canon["quality_tier"]
                    st["quality_tag"] = canon["quality_tag"]
                    st["pilar_rentabilidade"] = canon["pilar_rentabilidade"]
                    st["pilar_solidez"] = canon["pilar_solidez"]
                    st["pilar_consistencia"] = canon["pilar_consistencia"]
                    st["sub_scores"] = canon["sub_scores"]
                    st["score_breakdown"] = canon.get("score_breakdown", {})
                    if "historical_5y" in st and "historical_5y" in canon:
                        st["historical_5y"]["score_history"] = list(canon["historical_5y"]["score_history"])
                        st["historical_5y"]["score_delta_5y"] = canon["historical_5y"]["score_delta_5y"]
                        st["historical_5y"]["score_trend_tag"] = canon["historical_5y"]["score_trend_tag"]
                        st["historical_5y"]["score_trend_label"] = canon["historical_5y"]["score_trend_label"]

    stocks_payload.sort(key=lambda s: s["quality_score"], reverse=True)

    has_3t = any("3T26" in (s.get("tri_balanco") or "") for s in stocks_payload)
    latest_quarter_detected = "3T26" if has_3t else "2T26"

    raw_dataset = {
        "audit_timestamp": audit_timestamp,
        "ntn_b_benchmark": NTN_B_BENCHMARK,
        "latest_quarter": latest_quarter_detected,
        "total_stocks": len(stocks_payload),
        "total_ibov": sum(1 for s in stocks_payload if s.get("is_ibov")),
        "total_liquid_1m": sum(1 for s in stocks_payload if s["is_liquid_1m"]),
        "total_latest_balanco": sum(1 for s in stocks_payload if s["is_latest_balanco"]),
        "total_recurring": sum(1 for s in stocks_payload if not s["is_distorted"]),
        "stocks": stocks_payload,
    }

    # Higienização rigorosa contra NaN e Infinity para total conformidade RFC 8259 (JS JSON.parse)
    def sanitize_for_json(obj: Any) -> Any:
        import math
        if isinstance(obj, dict):
            return {k: sanitize_for_json(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [sanitize_for_json(v) for v in obj]
        elif isinstance(obj, float):
            if math.isnan(obj) or math.isinf(obj):
                return None
            return obj
        elif pd.isna(obj):
            return None
        return obj

    dataset = sanitize_for_json(raw_dataset)

    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(STANDALONE_CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)

    logger.info("Dataset gravado em %s com %d ativos (sanitizado sem NaNs).", STANDALONE_CACHE_FILE, len(stocks_payload))
    return dataset


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    data = compile_standalone_dataset(force_refresh=True)
    print(f"Total: {data['total_stocks']} ativos.")
    print(f"Liquidez >= 1M: {data['total_liquid_1m']}")
    print(f"Ultimo Tri: {data['total_latest_balanco']}")
