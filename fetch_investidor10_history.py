"""
fetch_investidor10_history.py
=============================
Coleta os indicadores históricos anuais reais (2021-2025) de todos os ativos da B3
a partir do Investidor10 (endpoint JSON público /api/historico-indicadores/{id}/5/?v=2)
para dupla checagem e calibração histórica (P/L, DY, ROIC, ROE, P/VP, Dív.Líq./EBITDA).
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
    "EV/Ebitda": ("ev_ebitda", False),
    "EV/EBITDA": ("ev_ebitda", False),
    "Dívida Líquida / Ebitda": ("div_liq_ebitda", False),
    "Dívida Líquida / EBITDA": ("div_liq_ebitda", False),
    "LPA": ("lpa", False),
    "VPA": ("vpa", False),
}

TARGET_YEARS = ("2021", "2022", "2023", "2024", "2025", "Atual")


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
    # Remove anos completamente vazios
    return {y: vals for y, vals in by_year.items() if vals}


def fetch_single_ticker(ticker: str) -> tuple[str, Optional[Dict[str, Any]], str]:
    t_low = ticker.lower()
    is_bdr = bool(re.search(r"(32|33|34|35|39)$", t_low))
    routes = (
        [
            (f"https://investidor10.com.br/bdrs/{t_low}/", r"/api/bdr/historico-indicadores/(\d+)/", "https://investidor10.com.br/api/bdr/historico-indicadores/{tid}/5/"),
            (f"https://investidor10.com.br/acoes/{t_low}/", r"/api/historico-indicadores/(\d+)/", "https://investidor10.com.br/api/historico-indicadores/{tid}/5/?v=2"),
        ]
        if is_bdr
        else [
            (f"https://investidor10.com.br/acoes/{t_low}/", r"/api/historico-indicadores/(\d+)/", "https://investidor10.com.br/api/historico-indicadores/{tid}/5/?v=2"),
            (f"https://investidor10.com.br/bdrs/{t_low}/", r"/api/bdr/historico-indicadores/(\d+)/", "https://investidor10.com.br/api/bdr/historico-indicadores/{tid}/5/"),
        ]
    )

    session = requests.Session()
    session.headers.update(HEADERS)
    last_status = "failed"

    for url, id_regex, api_tpl in routes:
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
                m = re.search(id_regex, r.text)
                if not m:
                    last_status = "no_id"
                    break
                tid = m.group(1)
                api_url = api_tpl.format(tid=tid)
                r2 = session.get(api_url, headers={"Referer": url}, timeout=15)
                if r2.status_code != 200:
                    last_status = f"api_{r2.status_code}"
                    time.sleep(0.8)
                    continue
                raw_json = r2.json()
                if not isinstance(raw_json, dict) or not raw_json:
                    last_status = "empty_json"
                    break
                parsed = parse_inv10_payload(raw_json)
                if not parsed:
                    last_status = "no_years"
                    break
                parsed["_meta"] = {"ticker_id": int(tid), "source": api_url}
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
    logger.info("Iniciando coleta de histórico 2021-2025 no Investidor10 para %d ativos...", len(tickers))

    results: Dict[str, Any] = {}
    if os.path.exists(INV10_HISTORY_FILE):
        try:
            with open(INV10_HISTORY_FILE, "r", encoding="utf-8") as f:
                results = json.load(f)
        except Exception:
            results = {}

    ok_count = 0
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
            else:
                fail_list.append((t, status))
            if done % 25 == 0 or done == len(tickers):
                logger.info("Progresso: %d/%d (sucesso: %d, falhas: %d)", done, len(tickers), ok_count, len(fail_list))

    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(INV10_HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    logger.info("Salvo em %s (%d ativos com histórico real).", INV10_HISTORY_FILE, len(results))
    if fail_list:
        logger.warning("Ativos sem dados no Investidor10 (%d): %s", len(fail_list), fail_list)


if __name__ == "__main__":
    main()
