# -*- coding: utf-8 -*-
"""
Auditoria automatizada de integridade e qualidade dos dados do Moat Terminal.

Funciona como gatekeeper pré-publicação:
- Verifica NaN / Infinity / campos críticos ausentes
- Verifica distorções de ROE (lucro negativo / patrimônio líquido negativo)
- Verifica receitas/margens zeradas anômalas
- Verifica consistência interna (resultado.php vs detalhes.php)
- Verifica cobertura histórica 5A (Investidor10 + BDRs) e saltos anômalos 2025->2026
- Cruza indicadores LTM (Fundamentus vs Investidor10 Atual) em ativos Score >= 65

Retorna exit code 0 se houver 0 erros críticos (avisos informativos são permitidos)
e exit code 1 se houver qualquer erro crítico que impeça publicação.
"""

import json
import math
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STANDALONE_JSON = os.path.join(BASE_DIR, "cache", "standalone_data.json")
INV10_JSON = os.path.join(BASE_DIR, "cache", "investidor10_history.json")


def _is_bad_number(val: Any) -> bool:
    if isinstance(val, bool):
        return False
    if isinstance(val, (int, float)):
        return math.isnan(val) or math.isinf(val)
    return False


def _scan_bad_numbers(obj: Any, path: str = "") -> List[str]:
    bad: List[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            bad.extend(_scan_bad_numbers(v, f"{path}.{k}" if path else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            bad.extend(_scan_bad_numbers(v, f"{path}[{i}]"))
    elif _is_bad_number(obj):
        bad.append(f"{path}={obj}")
    return bad


def _parse_br_num(val: Any) -> Optional[float]:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return None if _is_bad_number(val) else float(val)
    s = str(val).strip().replace("%", "")
    if not s or s in ("-", "N/A", "nan", "None"):
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        v = float(s)
        return None if _is_bad_number(v) else v
    except ValueError:
        return None


def run_audit(
    standalone_path: str = STANDALONE_JSON,
    inv10_path: str = INV10_JSON,
) -> Tuple[int, Dict[str, Any]]:
    if not os.path.exists(standalone_path):
        print(f"[CRÍTICO] Arquivo não encontrado: {standalone_path}")
        return 1, {}

    with open(standalone_path, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    inv10_cache: Dict[str, Any] = {}
    if os.path.exists(inv10_path):
        with open(inv10_path, "r", encoding="utf-8") as f:
            inv10_cache = json.load(f)

    stocks: List[Dict[str, Any]] = dataset.get("stocks", [])
    total = len(stocks)

    critical_errors: List[str] = []
    warnings: Dict[str, List[str]] = {
        "false_positive_roe": [],
        "zero_rev_or_margin": [],
        "ltm_divergence_score65": [],
        "hist_jump_2025_2026": [],
        "internal_mismatch": [],
        "missing_inv10_history": [],
    }

    if total < 150:
        critical_errors.append(f"Universo muito pequeno: apenas {total} ativos (esperado >= 150).")

    inv10_covered = 0
    bdr_tickers: List[Tuple[str, bool]] = []

    for s in stocks:
        ticker = s.get("ticker", "???")

        # 1. NaN / Infinity / campos críticos
        bad_nums = _scan_bad_numbers(s)
        if bad_nums:
            critical_errors.append(f"{ticker}: valores NaN/Infinity encontrados: {', '.join(bad_nums[:5])}")

        for req_field in ("cotacao", "quality_score", "pilar_rentabilidade", "pilar_solidez", "pilar_consistencia"):
            v = s.get(req_field)
            if v is None or not isinstance(v, (int, float)):
                critical_errors.append(f"{ticker}: campo obrigatório ausente ou inválido: {req_field}={v}")

        cot = s.get("cotacao")
        if isinstance(cot, (int, float)) and cot <= 0:
            critical_errors.append(f"{ticker}: cotação <= 0 ({cot})")

        qs = s.get("quality_score")
        if isinstance(qs, (int, float)) and not (0 <= qs <= 100):
            critical_errors.append(f"{ticker}: quality_score fora de [0, 100] ({qs})")

        details = s.get("details")
        hist = s.get("historical_5y")
        if not isinstance(details, dict) or not details:
            critical_errors.append(f"{ticker}: details ausente")
            details = {}
        if not isinstance(hist, dict) or not hist:
            critical_errors.append(f"{ticker}: historical_5y ausente")
            hist = {}

        # 2. Falso positivo de ROE (LL < 0 ou PL < 0 com ROE > 0)
        ll_12m = _parse_br_num(details.get("lucro_liq_12m"))
        pl_pat = _parse_br_num(details.get("patrimonio_liquido"))
        roe = s.get("roe")
        if isinstance(roe, (int, float)) and roe > 0:
            if (ll_12m is not None and ll_12m < 0) or (pl_pat is not None and pl_pat < 0):
                warnings["false_positive_roe"].append(
                    f"{ticker}: ROE={roe:.1f}% mas LL_12m={ll_12m}, PL={pl_pat}"
                )

        # 3. Receita ou margem zeradas
        rec_12m = _parse_br_num(details.get("receita_liq_12m"))
        mrg_liq = s.get("mrg_liq")
        is_fin = bool(s.get("is_financial"))
        if not is_fin:
            if rec_12m is not None and rec_12m == 0:
                warnings["zero_rev_or_margin"].append(f"{ticker}: receita_liq_12m == 0")
            elif mrg_liq is None or mrg_liq == 0:
                warnings["zero_rev_or_margin"].append(f"{ticker}: mrg_liq={mrg_liq}")

        # 4. Consistência interna resultado.php vs detalhes.php (raw_indicators)
        raw = details.get("raw_indicators") or {}
        raw_pl = _parse_br_num(raw.get("P/L"))
        top_pl = s.get("pl")
        if raw_pl is not None and isinstance(top_pl, (int, float)) and abs(top_pl) > 0.5 and abs(raw_pl) > 0.5:
            diff_rel = abs(top_pl - raw_pl) / max(abs(top_pl), abs(raw_pl))
            if diff_rel > 0.05:
                warnings["internal_mismatch"].append(
                    f"{ticker}: P/L top={top_pl:.2f} vs raw={raw_pl:.2f} ({diff_rel*100:.1f}%)"
                )

        # 5. Cobertura histórica Investidor10 & BDRs
        src = hist.get("history_source", "")
        has_inv10 = "investidor10" in str(src).lower()
        if has_inv10:
            inv10_covered += 1
        else:
            warnings["missing_inv10_history"].append(f"{ticker} (source={src or 'none'})")

        if any(ticker.endswith(suf) for suf in ("32", "33", "34", "35", "39")):
            bdr_tickers.append((ticker, has_inv10))

        # 5b. Saltos anômalos 2025 -> 2026 em pl_historico (apenas quando ambos > 2)
        years = hist.get("years") or []
        pl_hist = hist.get("pl_historico") or []
        if len(years) >= 2 and len(pl_hist) == len(years):
            try:
                idx_25 = years.index(2025) if 2025 in years else years.index("2025")
                idx_26 = years.index(2026) if 2026 in years else years.index("2026")
                p25 = pl_hist[idx_25]
                p26 = pl_hist[idx_26]
                if (
                    isinstance(p25, (int, float))
                    and isinstance(p26, (int, float))
                    and p25 > 2.0
                    and p26 > 2.0
                ):
                    ratio = max(p25, p26) / min(p25, p26)
                    if ratio > 2.5:
                        warnings["hist_jump_2025_2026"].append(
                            f"{ticker}: P/L 2025={p25:.1f}x -> 2026={p26:.1f}x ({ratio:.2f}x)"
                        )
            except ValueError:
                pass

        # 6. Divergência LTM Fundamentus vs Investidor10 Atual para Score >= 65
        if isinstance(qs, (int, float)) and qs >= 65:
            inv_entry = inv10_cache.get(ticker) or {}
            atual = inv_entry.get("Atual") or {}
            diffs: List[str] = []

            inv_pl = atual.get("pl")
            if isinstance(top_pl, (int, float)) and isinstance(inv_pl, (int, float)) and top_pl > 0 and inv_pl > 0:
                rel_pl = abs(top_pl - inv_pl) / max(top_pl, inv_pl)
                if rel_pl > 0.20:
                    diffs.append(f"P/L Fund={top_pl:.1f} vs Inv10={inv_pl:.1f} ({rel_pl*100:.0f}%)")

            top_dy = s.get("div_yield")
            inv_dy = atual.get("dy")
            if isinstance(top_dy, (int, float)) and isinstance(inv_dy, (int, float)):
                if abs(top_dy - inv_dy) > 3.0:
                    diffs.append(f"DY Fund={top_dy:.1f}% vs Inv10={inv_dy:.1f}%")

            inv_roe = atual.get("roe")
            if isinstance(roe, (int, float)) and isinstance(inv_roe, (int, float)):
                if abs(roe - inv_roe) > 5.0:
                    diffs.append(f"ROE Fund={roe:.1f}% vs Inv10={inv_roe:.1f}%")

            if diffs:
                warnings["ltm_divergence_score65"].append(
                    f"{ticker} (Score {qs:.0f}): " + " | ".join(diffs)
                )

    cov_pct = (inv10_covered / total * 100.0) if total else 0.0

    # Relatório formatado
    print("=" * 72)
    print("  MOAT TERMINAL — AUDITORIA DE SAÚDE DOS DADOS (GATEKEEPER)")
    print("=" * 72)
    print(f"Total de ativos auditados : {total}")
    print(f"Cobertura Investidor10 5A : {inv10_covered}/{total} ({cov_pct:.1f}%)")
    if bdr_tickers:
        bdr_str = ", ".join(f"{t} ({'OK' if ok else 'SEM HIST'})" for t, ok in bdr_tickers)
        print(f"BDRs no universo          : {bdr_str}")
    print(f"Erros CRÍTICOS            : {len(critical_errors)}")
    print("-" * 72)

    if critical_errors:
        print("\n[ERROS CRÍTICOS — BLOQUEIAM PUBLICAÇÃO]")
        for e in critical_errors[:25]:
            print(f"  ✗ {e}")
        if len(critical_errors) > 25:
            print(f"  ... e mais {len(critical_errors) - 25} erros críticos.")
    else:
        print("\n[OK] Zero erros críticos detectados (sem NaN/Inf, cotações válidas, scores [0-100]).")

    print("\n[VERIFICAÇÕES DE QUALIDADE E ALERTAS INFORMATIVOS]")
    labels = {
        "false_positive_roe": "Falsos positivos de ROE (LL<0 ou PL<0 com ROE>0)",
        "zero_rev_or_margin": "Não-financeiras com receita ou margem líquida zerada",
        "internal_mismatch": "Divergência interna >5% (resultado.php vs detalhes.php)",
        "missing_inv10_history": "Ativos sem histórico Investidor10 (fallback Fundamentus)",
        "hist_jump_2025_2026": "Saltos de P/L >2,5x entre 2025 e 2026 (mudança de lucro/ciclo)",
        "ltm_divergence_score65": "Divergência LTM Fund vs Inv10 em ativos Score >= 65",
    }
    for key, label in labels.items():
        items = warnings[key]
        status = "OK" if len(items) == 0 else f"{len(items)} aviso(s)"
        print(f"  • {label}: {status}")
        for it in items[:10]:
            print(f"      - {it}")
        if len(items) > 10:
            print(f"      ... (+{len(items) - 10} ocorrências)")

    print("=" * 72)
    summary = {
        "total": total,
        "inv10_covered": inv10_covered,
        "inv10_coverage_pct": round(cov_pct, 2),
        "bdrs": bdr_tickers,
        "critical_errors": critical_errors,
        "warnings": warnings,
    }
    return (1 if critical_errors else 0), summary


if __name__ == "__main__":
    code, _ = run_audit()
    sys.exit(code)
