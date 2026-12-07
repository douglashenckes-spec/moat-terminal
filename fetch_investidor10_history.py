"""
fetch_investidor10_history.py
=============================
Coleta os indicadores históricos anuais reais de até 10 anos (2016-2025 + Atual),
Fluxo de Caixa Auditado (DFC: FCO, FCI, FCF, CAPEX) e Índice de Basileia (Bancos)
de todos os ativos da B3 a partir dos endpoints JSON públicos do Investidor10.
A fonte primária de dados atuais (LTM/2026) permanece sendo o Fundamentus.
"""

from __future__ import annotations
import os
import re
import json
import time
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, Optional, List
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(BASE_DIR, "cache")
STANDALONE_FILE = os.path.join(CACHE_DIR, "standalone_data.json")
INV10_HISTORY_FILE = os.path.join(CACHE_DIR, "investidor10_history.json")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}

INDICATOR_MAP = {
    "P/L": ("pl", False),
    "P/VP": ("pvp", False),
    "Dividend Yield": ("dy", True),
    "Dividend Yield (DY)": ("dy", True),
    "Payout": ("payout", True),
    "ROE": ("roe", True),
    "ROIC": ("roic", True),
    "Margem Líquida": ("mrg_liq", True),
    "Margem Bruta": ("mrg_bruta", True),
    "EV/Ebitda": ("ev_ebitda", False),
    "EV/EBITDA": ("ev_ebitda", False),
    "Dívida Líquida / Ebitda": ("div_liq_ebitda", False),
    "Dívida Líquida / EBITDA": ("div_liq_ebitda", False),
    "Liquidez Corrente": ("liq_corr", False),
    "LPA": ("lpa", False),
    "VPA": ("vpa", False),
}

TARGET_YEARS = (
    "2016", "2017", "2018", "2019", "2020",
    "2021", "2022", "2023", "2024", "2025", "Atual",
)


def _parse_br_cell(cell: Any) -> Optional[float]:
    """Extrai valor numérico de célula da DFC do Investidor10 (ex: ['1,42 Bilhão', ' 1.421.379.000'] ou '35,90 %')."""
    if cell is None:
        return None
    raw = cell[1] if isinstance(cell, list) and len(cell) >= 2 else cell
    if raw is None:
        return None
    s = str(raw).strip().replace("%", "").replace("R$", "").strip()
    if not s or s in ("-", "N/D", "None", "nan"):
        return None
    # Formato brasileiro com ponto de milhar e vírgula decimal (ou só ponto de milhar em inteiros)
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif re.match(r"^-?\d{1,3}(\.\d{3})+$", s):
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return None


def parse_inv10_payload(raw_json: Dict[str, Any]) -> Dict[str, Dict[str, Optional[float]]]:
    by_year: Dict[str, Dict[str, Optional[float]]] = {y: {} for y in TARGET_YEARS}
    for inv_key, (out_key, is_pct) in INDICATOR_MAP.items():
        items = raw_json.get(inv_key)
        if not isinstance(items, list):
            continue
        for entry in items:
            yr = str(entry.get("year", "")).strip()
            if yr not in by_year:
                continue
            val = entry.get("value")
            if val is None or val == "" or str(val).strip() in ("-", "N/D", "None"):
                continue
            try:
                num = float(val)
                if is_pct:
                    num = round(num / 100.0, 4)
                else:
                    num = round(num, 2)
                by_year[yr][out_key] = num
            except (ValueError, TypeError):
                continue
    return {y: vals for y, vals in by_year.items() if vals}


def parse_cashflow_payload(raw_rows: Any) -> Optional[Dict[str, Any]]:
    """
    Converte a matriz trimestral de DFC do Investidor10 em métricas LTM (últimos 4 trimestres)
    e consistência anual (2021-2025) de FCO, FCF e CAPEX.
    """
    if not isinstance(raw_rows, list) or len(raw_rows) < 2:
        return None
    header = raw_rows[0]
    if not isinstance(header, list) or len(header) < 2:
        return None
    quarters = [str(q).strip() for q in header[1:]]

    row_map: Dict[str, List[Optional[float]]] = {}
    for row in raw_rows[1:]:
        if not isinstance(row, list) or len(row) < 2:
            continue
        label = str(row[0]).lower()
        vals = [_parse_br_cell(c) for c in row[1:]]
        if "operacional" in label and "(fco)" in label:
            row_map["fco"] = vals
        elif "investimento" in label and "(fci)" in label:
            row_map["fci"] = vals
        elif "financiamento" in label:
            row_map["fin"] = vals
        elif "caixa livre" in label:
            row_map["fcf"] = vals
        elif label.startswith("capex -"):
            row_map["capex"] = vals

    if "fco" not in row_map and "fcf" not in row_map:
        return None

    def sum_first_4(key: str) -> Optional[float]:
        arr = row_map.get(key)
        if not arr:
            return None
        valid = [v for v in arr[:4] if v is not None]
        if len(valid) < 4:
            return None
        return round(sum(valid), 2)

    fco_12m = sum_first_4("fco")
    fci_12m = sum_first_4("fci")
    capex_12m = sum_first_4("capex")
    fcf_12m = sum_first_4("fcf")
    if fcf_12m is None and fco_12m is not None and capex_12m is not None:
        fcf_12m = round(fco_12m - abs(capex_12m), 2)

    # Agregação anual por ano-calendário completo (4 trimestres)
    annual: Dict[str, Dict[str, float]] = {}
    for idx, q_lbl in enumerate(quarters):
        m = re.match(r"^([1-4])T(20\d{2})$", q_lbl)
        if not m:
            continue
        yr = m.group(2)
        annual.setdefault(yr, {"_n": 0, "fco": 0.0, "fcf": 0.0, "capex": 0.0})
        fco_v = row_map.get("fco", [None] * len(quarters))[idx] if idx < len(row_map.get("fco", [])) else None
        fcf_v = row_map.get("fcf", [None] * len(quarters))[idx] if idx < len(row_map.get("fcf", [])) else None
        cap_v = row_map.get("capex", [None] * len(quarters))[idx] if idx < len(row_map.get("capex", [])) else None
        if fco_v is not None:
            annual[yr]["_n"] += 1
            annual[yr]["fco"] += fco_v
            if fcf_v is not None:
                annual[yr]["fcf"] += fcf_v
            elif cap_v is not None:
                annual[yr]["fcf"] += (fco_v - abs(cap_v))
            if cap_v is not None:
                annual[yr]["capex"] += abs(cap_v)

    full_years = {
        yr: {"fco": round(v["fco"], 2), "fcf": round(v["fcf"], 2), "capex": round(v["capex"], 2)}
        for yr, v in sorted(annual.items())
        if v["_n"] == 4
    }
    anos_fco_pos = sum(1 for v in full_years.values() if v["fco"] > 0)
    anos_fcf_pos = sum(1 for v in full_years.values() if v["fcf"] > 0)

    return {
        "latest_quarter": quarters[0] if quarters else None,
        "fco_12m": fco_12m,
        "fci_12m": fci_12m,
        "capex_12m": capex_12m,
        "fcf_12m": fcf_12m,
        "anos_fco_pos": anos_fco_pos,
        "anos_fcf_pos": anos_fcf_pos,
        "total_anos_dfc": len(full_years),
        "annual": full_years,
    }


def parse_basileia_payload(raw_json: Any, company_name_hint: str = "") -> Optional[Dict[str, Any]]:
    """Extrai o Índice de Basileia mais recente e média histórica da série trimestral de bancos."""
    if not isinstance(raw_json, dict) or not raw_json:
        return None
    # A primeira chave (que não seja AVG) costuma ser o próprio banco consultado
    target_key = None
    for k, series in raw_json.items():
        if k.upper() == "AVG":
            continue
        if isinstance(series, list) and len(series) > 0:
            target_key = k
            break
    if not target_key:
        return None
    series = raw_json[target_key]
    parsed_pts = []
    for pt in series:
        try:
            v = float(str(pt.get("value", "")).replace(",", "."))
            q = str(pt.get("quarter", "")).strip()
            qn = int(pt.get("quarter_number") or 0)
            if 0.0 < v < 100.0:
                parsed_pts.append((qn, q, round(v, 2)))
        except (ValueError, TypeError):
            continue
    if not parsed_pts:
        return None
    parsed_pts.sort(key=lambda x: x[0])
    latest = parsed_pts[-1]
    recent_vals = [p[2] for p in parsed_pts[-8:]]
    return {
        "bank_label": target_key,
        "latest_quarter": latest[1],
        "latest_pct": latest[2],
        "avg_2y_pct": round(sum(recent_vals) / len(recent_vals), 2),
        "min_hist_pct": round(min(p[2] for p in parsed_pts), 2),
        "points_count": len(parsed_pts),
    }


def fetch_single_ticker(ticker: str) -> tuple[str, Optional[Dict[str, Any]], str]:
    t_low = ticker.lower()
    is_bdr = bool(re.search(r"(32|33|34|35|39)$", t_low))
    routes = (
        [
            (
                f"https://investidor10.com.br/bdrs/{t_low}/",
                r"/api/bdr/historico-indicadores/(\d+)/",
                [
                    "https://investidor10.com.br/api/bdr/historico-indicadores/{tid}/10/",
                    "https://investidor10.com.br/api/bdr/historico-indicadores/{tid}/5/",
                ],
            ),
            (
                f"https://investidor10.com.br/acoes/{t_low}/",
                r"/api/historico-indicadores/(\d+)/",
                [
                    "https://investidor10.com.br/api/historico-indicadores/{tid}/10/?v=2",
                    "https://investidor10.com.br/api/historico-indicadores/{tid}/5/?v=2",
                ],
            ),
        ]
        if is_bdr
        else [
            (
                f"https://investidor10.com.br/acoes/{t_low}/",
                r"/api/historico-indicadores/(\d+)/",
                [
                    "https://investidor10.com.br/api/historico-indicadores/{tid}/10/?v=2",
                    "https://investidor10.com.br/api/historico-indicadores/{tid}/5/?v=2",
                ],
            ),
            (
                f"https://investidor10.com.br/bdrs/{t_low}/",
                r"/api/bdr/historico-indicadores/(\d+)/",
                [
                    "https://investidor10.com.br/api/bdr/historico-indicadores/{tid}/10/",
                    "https://investidor10.com.br/api/bdr/historico-indicadores/{tid}/5/",
                ],
            ),
        ]
    )

    session = requests.Session()
    session.headers.update(HEADERS)
    last_status = "failed"

    for url, id_regex, api_tpls in routes:
        for attempt in range(2):
            try:
                r = session.get(url, timeout=15)
                if r.status_code == 404:
                    last_status = "404"
                    break
                if r.status_code != 200:
                    last_status = f"http_{r.status_code}"
                    time.sleep(0.8)
                    continue
                html = r.text
                m = re.search(id_regex, html)
                if not m:
                    last_status = "no_id"
                    break
                tid = m.group(1)

                # Tenta 10 anos primeiro, com fallback para 5 anos
                parsed = None
                used_api_url = None
                for api_tpl in api_tpls:
                    api_url = api_tpl.format(tid=tid)
                    r2 = session.get(api_url, headers={"Referer": url}, timeout=15)
                    if r2.status_code != 200:
                        last_status = f"api_{r2.status_code}"
                        continue
                    raw_json = r2.json()
                    if isinstance(raw_json, dict) and raw_json:
                        p = parse_inv10_payload(raw_json)
                        if p:
                            parsed = p
                            used_api_url = api_url
                            break

                if not parsed:
                    last_status = "no_years"
                    break

                # Extrai company_id para DFC (Fluxo de Caixa) e Basileia (Bancos)
                m_cid = re.search(r"/api/balancos/fluxocaixa/chart/(\d+)/", html)
                cid = int(m_cid.group(1)) if m_cid else None

                cashflow_data = None
                basileia_data = None
                if cid is not None:
                    # 1. DFC (Fluxo de Caixa Auditado)
                    try:
                        r_cf = session.get(
                            f"https://investidor10.com.br/api/balancos/fluxocaixa/chart/{cid}/10/annual",
                            headers={"Referer": url},
                            timeout=15,
                        )
                        if r_cf.status_code == 200:
                            cashflow_data = parse_cashflow_payload(r_cf.json())
                    except Exception:
                        pass

                    # 2. Índice de Basileia (apenas se a página mencionar basileia / setor bancário)
                    if "basileia" in html.lower():
                        try:
                            r_bas = session.get(
                                f"https://investidor10.com.br/api/balancos/indice-basileia-chart/{cid}/3650/?v=4",
                                headers={"Referer": url},
                                timeout=15,
                            )
                            if r_bas.status_code == 200:
                                basileia_data = parse_basileia_payload(r_bas.json())
                        except Exception:
                            pass

                if cashflow_data:
                    parsed["_cashflow"] = cashflow_data
                if basileia_data:
                    parsed["_basileia"] = basileia_data

                parsed["_meta"] = {
                    "ticker_id": int(tid),
                    "company_id": cid,
                    "source": used_api_url,
                    "years_collected": sorted([k for k in parsed.keys() if k.isdigit()]),
                    "has_cashflow": bool(cashflow_data),
                    "has_basileia": bool(basileia_data),
                }
                return ticker, parsed, "ok"
            except Exception as e:
                if attempt == 0:
                    time.sleep(1.0)
                else:
                    last_status = f"err:{e}"
    return ticker, None, last_status


def main() -> None:
    with open(STANDALONE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    tickers = [s["ticker"] for s in data.get("stocks", []) if s.get("ticker")]
    logger.info("Iniciando coleta 10A + DFC + Basileia no Investidor10 para %d ativos...", len(tickers))

    results: Dict[str, Any] = {}
    if os.path.exists(INV10_HISTORY_FILE):
        try:
            with open(INV10_HISTORY_FILE, "r", encoding="utf-8") as f:
                results = json.load(f)
        except Exception:
            results = {}

    ok_count = 0
    cf_count = 0
    bas_count = 0
    fail_list: List[tuple[str, str]] = []

    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(fetch_single_ticker, t): t for t in tickers}
        done = 0
        for fut in as_completed(futures):
            done += 1
            t, parsed, status = fut.result()
            if parsed:
                results[t] = parsed
                ok_count += 1
                if parsed.get("_cashflow"):
                    cf_count += 1
                if parsed.get("_basileia"):
                    bas_count += 1
            else:
                fail_list.append((t, status))
            if done % 25 == 0 or done == len(tickers):
                logger.info(
                    "Progresso: %d/%d (ok=%d, DFC=%d, Basileia=%d, falhas=%d)",
                    done, len(tickers), ok_count, cf_count, bas_count, len(fail_list),
                )

    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(INV10_HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    logger.info(
        "Salvo em %s (%d ativos | DFC=%d | Basileia=%d).",
        INV10_HISTORY_FILE, len(results), cf_count, bas_count,
    )
    if fail_list:
        logger.warning("Ativos sem dados no Investidor10 (%d): %s", len(fail_list), fail_list)


if __name__ == "__main__":
    main()
