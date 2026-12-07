"""
scoring_engine.py
=================
Motor Analítico Institucional de Charlie Munger para Ações da B3.
Implementa o Duplo Filtro Fundamentalista com 6 Critérios Quantitativos:
1. Business Quality Score (0 a 100) com Módulo Dedicado para Bancos/Financeiro.
2. Teste Ácido de Munger: Intensidade de Capital (EBIT / EBITDA & EV/EBIT).
3. Spread de Juro Real vs. NTN-B (Equity Risk Premium Local de 6,5% a.a.).
4. Alerta de Pico de Ciclo para Produtoras de Commodities (P/L baixo enganoso).
5. Filtro de Cobertura da Dívida pelo EBIT (Anti-Selic Alta).
6. Teste de Sustentabilidade de Proventos (Payout Implícito).
7. Síntese Executiva Fundamentalista (3 bullets estratégicos enriquecidos).
"""

from __future__ import annotations
import math
from typing import Dict, Any, Optional, Tuple, List

# Benchmarks Macroeconômicos Brasileiros
NTN_B_BENCHMARK = 6.50  # Taxa do Tesouro IPCA+ longo (Juro Real Livre de Risco: 6,5% a.a.)
CDI_BENCHMARK = 0.105   # Taxa Selic/CDI estimada de referência (10,5% a.a.)

COMMODITY_SECTORS = [
    "petróleo", "petroleo", "gás", "gas", "biocombustíveis", "biocombustiveis",
    "mineração", "mineracao", "minerais", "siderurgia", "metalurgia",
    "papel e celulose", "agropecuária", "agropecuaria", "açúcar e álcool", "acucar e alcool",
]

CYCLICAL_SECTORS = [
    "construção", "construcao", "incorporação", "incorporacao", "imobiliário", "imobiliario",
    "construção civil", "construcao civil", "incorporações", "incorporacoes",
    "automóveis e motocicletas", "automoveis e motocicletas", "material de transporte",
    "material rodoviário", "material rodoviario", "química", "quimica",
]

CYCLICAL_TICKERS = {
    "LEVE3", "TGMA3", "MILS3", "POMO4", "POMO3", "RAPT4", "RAPT3", "TUPY3",
    "FRAS3", "ROMI3", "KEPL3", "SHUL4", "VAMO3", "MOVI3", "JSLG3", "ARML3",
    "CURY3", "PLPL3", "DIRR3", "CYRE3", "CYRE4", "EZTC3", "MRVE3", "TEND3",
    "LAVV3", "EVEN3", "MDNE3", "HBOR3", "TRIS3", "MELK3", "MTRE3", "SIMH3",
}

CONSUMER_DISCRETIONARY_SECTORS = [
    "tecidos, vestuário e calçados", "tecidos, vestuario e calcados",
    "comércio", "comercio", "viagens e lazer", "hoteis e restaurantes",
]

REGULATED_UTILITY_SECTORS = [
    "energia elétrica", "energia eletrica", "água e saneamento", "agua e saneamento",
    "saneamento",
]

REGULATED_UTILITY_TICKERS = {
    "EGIE3", "TAEE11", "TAEE4", "TAEE3", "ISAE4", "TRPL4", "EQTL3", "CPFE3",
    "CMIG4", "CMIG3", "ENGI11", "ALUP11", "NEOE3", "CPLE3", "CPLE6", "SBSP3",
    "SAPR11", "SAPR4", "SAPR3", "CSMG3", "AURE3", "ENEV3",
}

FINANCIAL_SECTORS = [
    "banco", "intermediários financeiros", "intermediarios financeiros",
    "previdência e seguros", "previdencia e seguros", "segur", "serviços financeiros",
]


def is_financial_sector(sector_name: str, ticker: str = "") -> bool:
    """Detecta se o ativo pertence ao setor financeiro (bancos, seguradoras, corretoras, holdings bancárias)."""
    if ticker and ticker.upper() in ["ITSA3", "ITSA4"]:
        return True
    s = sector_name.lower().strip()
    return any(fin in s for fin in FINANCIAL_SECTORS)


def is_commodity_sector(sector_name: str) -> bool:
    """Detecta se o ativo é produtor de commodities cíclicas (tomador de preço)."""
    s = sector_name.lower().strip()
    return any(com in s for com in COMMODITY_SECTORS)


def is_cyclical_sector(sector_name: str, ticker: str = "") -> bool:
    """Detecta se o ativo opera em setor altamente sensível a ciclos macroeconômicos, industriais pesados e imobiliários."""
    t = (ticker or "").strip().upper()
    if t.startswith("WEGE"):
        return False
    if t in CYCLICAL_TICKERS or t[:4] in {x[:4] for x in CYCLICAL_TICKERS}:
        return True
    s = sector_name.lower().strip()
    return any(cyc in s for cyc in CYCLICAL_SECTORS)


def is_consumer_discretionary_sector(sector_name: str, ticker: str = "") -> bool:
    """Detecta varejo discricionário e vestuário (sensível ao ciclo de crédito e juros, porém mais resiliente que indústria pesada)."""
    t = (ticker or "").strip().upper()
    if t[:4] in {"RADL", "PGMN", "PNVL", "ASAI", "GMAT"}:  # Varejo farmacêutico e alimentar essencial
        return False
    s = sector_name.lower().strip()
    return any(cd in s for cd in CONSUMER_DISCRETIONARY_SECTORS)


def is_regulated_utility(sector_name: str, ticker: str = "") -> bool:
    """Detecta concessões de infraestrutura regulada (energia elétrica, transmissão, saneamento e telecom)."""
    t = (ticker or "").strip().upper()
    if t.startswith("LIGT"):  # Concessão em recuperação judicial
        return False
    if t in REGULATED_UTILITY_TICKERS or t[:4] in {x[:4] for x in REGULATED_UTILITY_TICKERS}:
        return True
    s = sector_name.lower().strip()
    return any(u in s for u in REGULATED_UTILITY_SECTORS)


def score_roic(roic: Optional[float]) -> float:
    """
    Régua Quantitativa e CFA Charterholder de Retorno sobre Capital (ROIC vs WACC Nominal ~13,5%):
    - ROIC < 10%: Abaixo do custo de capital (EVA negativo frente à NTN-B 6,5% + inflação 4,5% + risco). Nota < 50.
    - ROIC entre 10% e 13,5%: Retorno Neutro no limite do custo de oportunidade (50 a 65 pts).
    - ROIC > 14%: Geração Real de Valor Econômico com spread positivo sobre o WACC (> 68 a 93 pts).
    """
    if roic is None or math.isnan(roic):
        return 25.0
    r = roic * 100.0 if abs(roic) < 2.0 else roic
    if r <= 0.0:
        return max(5.0, 15.0 + r)
    elif r < 10.0:
        return 15.0 + (r / 10.0) * 33.0
    elif r <= 13.5:
        return 50.0 + ((r - 10.0) / 3.5) * 15.0
    else:
        excess = r - 13.5
        val = 68.0 + (math.log(max(1.0, excess + 1.0)) * 9.5)
        return min(93.0, max(68.0, val))


def score_roe(roe: Optional[float]) -> float:
    """Curva contínua logarítmica de ROE (10% -> ~48 | 20% -> ~75 | 30% -> ~86 | Max 92.0)."""
    if roe is None or math.isnan(roe):
        return 25.0
    r = roe * 100.0 if abs(roe) < 2.0 else roe
    if r <= 0.0:
        return max(5.0, 15.0 + r)
    val = 22.0 + (math.log(max(1.0, r + 1.0)) * 20.0)
    return min(92.0, max(5.0, val))


def score_mrg_liq(mrg: Optional[float]) -> float:
    """Curva contínua logarítmica de Margem Líquida (5% -> ~45 | 15% -> ~72 | 30% -> ~88 | Max 92.0)."""
    if mrg is None or math.isnan(mrg):
        return 25.0
    m = mrg * 100.0 if abs(mrg) < 2.0 else mrg
    if m <= 0.0:
        return max(5.0, 15.0 + m)
    val = 24.0 + (math.log(max(1.0, m + 1.0)) * 19.5)
    return min(92.0, max(5.0, val))


def score_div_liq_ebitda(dl_ebitda: Optional[float]) -> float:
    """
    Curva contínua de Solidez de Dívida Líquida / EBITDA:
    Caixa Líquido dá até 90.0 (não 100.0, pois excesso de caixa ocioso penaliza alocação ótima).
    0.0x a 1.0x (87 a 78) | 1.0x a 2.5x (78 a 57) | 2.5x a 3.5x (57 a 32) | > 3.5x (< 32).
    """
    if dl_ebitda is None or math.isnan(dl_ebitda):
        return 50.0
    if dl_ebitda < 0.0:
        return min(90.0, 87.0 + min(3.0, abs(dl_ebitda)))
    elif dl_ebitda <= 1.0:
        return 87.0 - (dl_ebitda * 9.0)
    elif dl_ebitda <= 2.5:
        return 78.0 - ((dl_ebitda - 1.0) * 14.0)
    elif dl_ebitda <= 3.5:
        return 57.0 - ((dl_ebitda - 2.5) * 25.0)
    else:
        return max(0.0, 32.0 - ((dl_ebitda - 3.5) * 15.0))


def score_liq_corr(liq_corr: Optional[float]) -> float:
    """Curva contínua de Liquidez Corrente (1.0x = 50 | 1.5x = 78 | >= 2.0x = 90.0)."""
    if liq_corr is None or math.isnan(liq_corr):
        return 50.0
    if liq_corr >= 2.0:
        return 90.0
    elif liq_corr >= 1.5:
        return 78.0 + ((liq_corr - 1.5) * 24.0)
    elif liq_corr >= 1.0:
        return 50.0 + ((liq_corr - 1.0) * 56.0)
    else:
        return max(5.0, liq_corr * 45.0)


def score_cresc_rec5a(cresc: Optional[float]) -> float:
    """Curva contínua de Crescimento de Receita Quinquenal (0% = 45 | 10% = 75 | >= 25% = 90.0)."""
    if cresc is None or math.isnan(cresc):
        return 45.0
    c = cresc * 100.0 if abs(cresc) < 2.0 else cresc
    if c >= 25.0:
        return 90.0
    elif c >= 10.0:
        return 75.0 + ((c - 10.0) * 1.0)
    elif c >= 0.0:
        return 45.0 + (c * 3.0)
    else:
        return max(10.0, 45.0 + (c * 2.0))


def score_mrg_bruta(mrg_b: Optional[float]) -> float:
    """Curva contínua de Margem Bruta (Poder de Precificação: 20% = ~55 | 40% = ~77 | >= 70% = 91.0)."""
    if mrg_b is None or math.isnan(mrg_b):
        return 35.0
    b = mrg_b * 100.0 if abs(mrg_b) < 2.0 else mrg_b
    if b <= 0.0:
        return 10.0
    val = 20.0 + (math.log(max(1.0, b + 1.0)) * 17.5)
    return min(91.0, max(10.0, val))


def extract_historical_metrics(hist_data: Optional[Dict[str, Any]], cur_roe: Optional[float], cur_roic: Optional[float], cur_lucro: Optional[float], cur_rec: Optional[float]) -> Dict[str, Any]:
    """
    Extrai métricas consolidadas dos 5 anos (2022 a 2026 LTM) a partir do cache histórico auditado.
    Calcula o desvio padrão histórico do ROE para mensurar previsibilidade de fosso econômico.
    """
    if not hist_data or not isinstance(hist_data, dict):
        return {
            "has_history": False,
            "effective_roe": cur_roe,
            "effective_roic": cur_roic,
            "anos_com_lucro": 5,
            "total_anos_registrados": 5,
            "cagr_rec_pct": None,
            "cagr_lucro_pct": None,
            "roe_std": None,
        }

    past_years = ["2022", "2023", "2024", "2025"]
    roes = []
    lucros = []
    receitas = []

    for yr in past_years:
        d = hist_data.get(yr, {})
        if d.get("roe") is not None:
            roes.append(float(d["roe"]))
        if d.get("lucro_liquido") is not None:
            lucros.append(float(d["lucro_liquido"]))
        if d.get("receita") is not None and float(d["receita"]) > 0:
            receitas.append(float(d["receita"]))

    # Adiciona o ano corrente LTM se disponível
    if cur_lucro is not None:
        lucros.append(float(cur_lucro))
    if cur_rec is not None and cur_rec > 0:
        receitas.append(float(cur_rec))

    # 1. ROE / ROIC Efetivo com Memória Temporal (60% LTM + 40% Média 2022-2025)
    effective_roe = cur_roe
    effective_roic = cur_roic
    roe_std = None

    if len(roes) >= 2:
        avg_hist_roe = sum(roes) / len(roes)
        mean_r = avg_hist_roe
        var_r = sum((x - mean_r) ** 2 for x in roes) / (len(roes) - 1)
        roe_std = math.sqrt(var_r)

        if cur_roe is not None:
            effective_roe = (cur_roe * 0.60) + (avg_hist_roe * 0.40)
        else:
            effective_roe = avg_hist_roe

        if cur_roic is not None:
            if cur_roe is not None and abs(cur_roe) > 0.02 and cur_roic > 0:
                roic_to_roe_ratio = max(0.40, min(1.25, cur_roic / cur_roe))
                hist_roic_proxy = avg_hist_roe * roic_to_roe_ratio
            else:
                hist_roic_proxy = avg_hist_roe * 0.75
            effective_roic = (cur_roic * 0.60) + (hist_roic_proxy * 0.40)
        else:
            effective_roic = effective_roe

    # 2. Contagem de Anos com Lucro
    anos_com_lucro = sum(1 for l in lucros if l > 0)
    total_anos_registrados = len(lucros)

    # 3. CAGR Receita e Lucro
    cagr_rec = None
    if len(receitas) >= 2 and receitas[0] > 0 and receitas[-1] > 0:
        n_years = max(1, len(receitas) - 1)
        cagr_rec = (receitas[-1] / receitas[0]) ** (1.0 / n_years) - 1.0

    cagr_lucro = None
    if len(lucros) >= 2 and lucros[0] > 0 and lucros[-1] > 0:
        n_years = max(1, len(lucros) - 1)
        cagr_lucro = (lucros[-1] / lucros[0]) ** (1.0 / n_years) - 1.0

    return {
        "has_history": True,
        "effective_roe": effective_roe,
        "effective_roic": effective_roic,
        "anos_com_lucro": anos_com_lucro,
        "total_anos_registrados": total_anos_registrados,
        "cagr_rec_pct": cagr_rec,
        "cagr_lucro_pct": cagr_lucro,
        "roe_std": roe_std,
    }


def extract_10y_cycle_resilience(inv10_data: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Avalia a resiliência factual em ciclo econômico completo de até 10 anos (2016-2025)
    usando dados auditados do Investidor10 (recessão 2016, Selic 2%, pandemia 2020, Selic 15%).
    """
    if not inv10_data or not isinstance(inv10_data, dict):
        return {
            "anos_avaliados": 0,
            "anos_lucro": 0,
            "prejuizos": 0,
            "years_with_loss": [],
            "roe_medio_10a_pct": None,
            "roe_std_10a_pct": None,
        }
    years_10 = ("2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025")
    roes: List[float] = []
    loss_years: List[str] = []
    for yr in years_10:
        d = inv10_data.get(yr)
        if not isinstance(d, dict):
            continue
        r = d.get("roe")
        if r is not None:
            r_f = float(r)
            roes.append(r_f)
            if r_f <= 0.0:
                loss_years.append(yr)
    if not roes:
        return {
            "anos_avaliados": 0,
            "anos_lucro": 0,
            "prejuizos": 0,
            "years_with_loss": [],
            "roe_medio_10a_pct": None,
            "roe_std_10a_pct": None,
        }
    avg_r = sum(roes) / len(roes)
    std_r = math.sqrt(sum((x - avg_r) ** 2 for x in roes) / (len(roes) - 1)) if len(roes) >= 2 else None
    return {
        "anos_avaliados": len(roes),
        "anos_lucro": len(roes) - len(loss_years),
        "prejuizos": len(loss_years),
        "years_with_loss": loss_years,
        "roe_medio_10a_pct": round(avg_r * 100.0, 1),
        "roe_std_10a_pct": round(std_r * 100.0, 1) if std_r is not None else None,
    }


def calculate_financial_institution_quality(row: Dict[str, Any], hist_data: Optional[Dict[str, Any]] = None, sector_name: str = "") -> Dict[str, Any]:
    """
    MÓDULO BANCÁRIO & MOAT TERMINAL: Scoring Especializado para Instituições Financeiras.
    - Rentabilidade: ROE Efetivo Quinquenal (60% LTM + 40% Média Histórica).
    - Solidez: Escala Sistêmica de Balanço (Patrimônio Líquido), ajustada para Seguradoras Asset-Light, e colchão de solvência.
    - Consistência: Resiliência de lucros no quinquênio e penalização por volatilidade errática de ROE (risco de atacado).
    """
    ticker = str(row.get("ticker", "")).strip().upper()
    cur_roe = row.get("roe") or 0.0
    mrg_liq = row.get("mrg_liq") or 0.0
    cresc = row.get("cresc_rec5a")
    cur_lucro = row.get("lucro_liq")
    cur_rec = row.get("receita_liq")
    patrim_liq = row.get("patrim_liq")

    h_metrics = extract_historical_metrics(hist_data, cur_roe, cur_roe, cur_lucro, cur_rec)
    effective_roe = h_metrics["effective_roe"] if (h_metrics["has_history"] and h_metrics["effective_roe"] is not None) else cur_roe

    # Pilar 1: Rentabilidade Financeira (Peso 40%) - Curva Contínua Logarítmica de ROE
    s_roe = score_roe(effective_roe)
    m_val = (mrg_liq * 100.0 if abs(mrg_liq) < 2.0 else mrg_liq) if mrg_liq else None
    if m_val is not None and not math.isnan(m_val) and 10.0 <= m_val <= 80.0:
        s_mrg = score_mrg_liq(mrg_liq)
        score_pilar_rentabilidade = (s_roe * 0.85) + (s_mrg * 0.15)
    else:
        s_mrg = s_roe
        score_pilar_rentabilidade = s_roe

    # Pilar 2: Solidez Patrimonial e Escala Institucional (Peso 35%)
    # Seguradoras puras operam em modelo asset-light (alto payout e reservas técnicas líquidas), exigindo régua própria de PL
    full_sec = f"{sector_name} {row.get('setor', '')} {row.get('subsetor', '')}".lower()
    is_insurance = ("segur" in full_sec or "previd" in full_sec or ticker in {"BBSE3", "CXSE3", "PSSA3", "IRBR3", "WIZC3"})

    pl_val = float(patrim_liq or 0.0)
    if is_insurance:
        if pl_val >= 8_000_000_000:   # Seguradoras Líderes Sistêmicas (BB Seguridade, Caixa Seguridade, Porto Seguro)
            base_solidez = 91.0
        elif pl_val >= 3_000_000_000: # Seguradoras de Grande Porte
            base_solidez = 84.0
        elif pl_val >= 1_000_000_000: # Médio Porte / Resseguros / Corretagem
            base_solidez = 74.0
        else:
            base_solidez = 55.0
    else:
        if pl_val >= 50_000_000_000:  # Bancos Mega Sistêmicos (Itaú, BB, Bradesco, Santander)
            base_solidez = 91.0
        elif pl_val >= 15_000_000_000:  # Grandes Bancos / Holdings Líderes (BTG Pactual, Itaúsa)
            base_solidez = 86.0
        elif pl_val >= 5_000_000_000:  # Médio-Grande (ABC Brasil, Banrisul)
            base_solidez = 78.0
        elif pl_val >= 1_000_000_000:  # Médio Atacado / Nicho de Consignado (Pine, Mercantil, Daycoval)
            base_solidez = 62.0
        else:  # Pequeno Porte (< R$ 1 Bi)
            base_solidez = 46.0

    r_pct = effective_roe * 100.0 if abs(effective_roe) < 2.0 else effective_roe
    if r_pct >= 20.0:
        base_solidez = min(92.0, base_solidez + 2.0)
    elif r_pct < 10.0:
        base_solidez = max(30.0, base_solidez - 12.0)

    # Integração do Índice de Basileia Auditado (Bancos) na Solidez Patrimonial
    inv10_data = row.get("inv10_data") if isinstance(row.get("inv10_data"), dict) else {}
    bas_info = inv10_data.get("_basileia") if isinstance(inv10_data.get("_basileia"), dict) else None
    bas_pct = float(bas_info["latest_pct"]) if (bas_info and bas_info.get("latest_pct") is not None) else None
    bas_min = float(bas_info["min_hist_pct"]) if (bas_info and bas_info.get("min_hist_pct") is not None) else None
    ajustes_aplicados: List[str] = []

    if not is_insurance and bas_pct is not None:
        if bas_pct >= 16.0:
            base_solidez = min(94.0, base_solidez + 2.5)
            ajustes_aplicados.append(f"+2,5 pts Solidez: Basileia robusta ({bas_pct:.1f}%)")
        elif bas_pct >= 14.0:
            base_solidez = min(93.0, base_solidez + 0.5)
        elif bas_pct >= 12.0:
            base_solidez = max(30.0, base_solidez - 4.5)
            ajustes_aplicados.append(f"-4,5 pts Solidez: Basileia mais justa ({bas_pct:.1f}%)")
        else:
            base_solidez = max(25.0, base_solidez - 12.0)
            ajustes_aplicados.append(f"-12,0 pts Solidez: Basileia pressionada ({bas_pct:.1f}%)")
        if bas_min is not None and bas_min < 11.0:
            base_solidez = max(25.0, base_solidez - 2.0)
            ajustes_aplicados.append(f"-2,0 pts Solidez: Mínima histórica de Basileia < 11% ({bas_min:.1f}%)")

    score_pilar_solidez = base_solidez

    # Pilar 3: Consistência & Histórico (Peso 25%)
    anos_lucro = h_metrics["anos_com_lucro"]
    total_anos = h_metrics.get("total_anos_registrados", 5)
    if anos_lucro == total_anos:
        base_cons = 86.0
    elif anos_lucro == total_anos - 1:
        base_cons = 68.0
    else:
        base_cons = 45.0

    s_cresc = score_cresc_rec5a(cresc)
    score_pilar_consistencia = (base_cons * 0.70) + (s_cresc * 0.30)

    # Penalidade por Volatilidade Excessiva do ROE (Inexistência de Moat Estrutural / Risco Cíclico)
    roe_std = h_metrics.get("roe_std")
    if roe_std is not None and roe_std > 0.07:
        penalidade_vol = min(12.0, (roe_std - 0.07) * 100.0)
        score_pilar_consistencia = max(20.0, score_pilar_consistencia - penalidade_vol)

    # Resiliência de Ciclo Completo 10 Anos (2016-2025)
    res10 = extract_10y_cycle_resilience(inv10_data)
    if res10["anos_avaliados"] >= 8 and res10["prejuizos"] == 0 and (res10["roe_medio_10a_pct"] or 0.0) >= 12.0:
        score_pilar_consistencia = min(94.0, score_pilar_consistencia + 2.5)
        ajustes_aplicados.append(f"+2,5 pts Consistência: 100% lucrativa em {res10['anos_avaliados']} anos (ROE médio {res10['roe_medio_10a_pct']:.1f}%)")
    elif res10["anos_avaliados"] >= 7 and res10["prejuizos"] >= 3:
        score_pilar_consistencia = max(20.0, score_pilar_consistencia - 8.0)
        ajustes_aplicados.append(f"-8,0 pts Consistência: {res10['prejuizos']} anos de prejuízo no ciclo 10A")
    elif res10["anos_avaliados"] >= 7 and res10["prejuizos"] == 2:
        score_pilar_consistencia = max(20.0, score_pilar_consistencia - 4.0)
        ajustes_aplicados.append("-4,0 pts Consistência: 2 anos de prejuízo no ciclo 10A")
    elif res10["anos_avaliados"] >= 7 and res10["prejuizos"] == 1:
        score_pilar_consistencia = max(20.0, score_pilar_consistencia - 1.5)

    # Quality Score Final Ponderado
    quality_score = (
        (score_pilar_rentabilidade * 0.40) +
        (score_pilar_solidez * 0.35) +
        (score_pilar_consistencia * 0.25)
    )
    # Teto teórico assintótico (nenhuma empresa atinge 100.0)
    quality_score = round(max(5.0, min(92.5, quality_score)), 1)

    # Trava CFA de Custo de Capital Próprio Bancário (Ke ~14,5% a 15,0%) e Escala Prudencial (S1/S2 vs S3/S4):
    # Instituições financeiras com ROE abaixo de 15% não geram Economic Profit (EVA) suficiente para Tier 1 (Classe Mundial)
    cur_roe_pct = (cur_roe * 100.0 if abs(cur_roe) < 2.0 else cur_roe) if cur_roe is not None else 0.0
    min_roe_pct = min(r_pct, cur_roe_pct)
    if min_roe_pct < 10.0:
        roe_cap = round(50.0 + max(0.0, min_roe_pct) * 1.4, 1)
        if quality_score > roe_cap:
            ajustes_aplicados.append(f"Trava CFA: ROE abaixo de 10% (teto {roe_cap:.1f})")
        quality_score = min(quality_score, roe_cap)
    elif min_roe_pct < 15.0:
        if quality_score > 74.5:
            ajustes_aplicados.append("Trava CFA: ROE abaixo do Ke bancário de 15% (teto 74,5)")
        quality_score = min(quality_score, 74.5)

    # Trava de Escala Bancária (Bancos de pequeno porte / nicho com PL < R$ 4 Bilhões possuem funding mais caro e carteira concentrada)
    if not is_insurance and pl_val < 4_000_000_000:
        if quality_score > 72.5:
            ajustes_aplicados.append("Trava Prudencial: Banco de menor porte (PL < R$ 4 bi, teto 72,5)")
        quality_score = min(quality_score, 72.5)

    # Trava de Basileia Pressionada (< 12%) ou Ciclo 10A com >= 3 Prejuízos
    if not is_insurance and bas_pct is not None and bas_pct < 12.0:
        if quality_score > 70.0:
            ajustes_aplicados.append(f"Trava Prudencial: Basileia < 12% ({bas_pct:.1f}%, teto 70,0)")
        quality_score = min(quality_score, 70.0)
    if res10["anos_avaliados"] >= 7 and res10["prejuizos"] >= 3:
        if quality_score > 70.5:
            ajustes_aplicados.append(f"Trava Ciclo 10A: {res10['prejuizos']} prejuízos em 10 anos (teto 70,5)")
        quality_score = min(quality_score, 70.5)

    if quality_score >= 80.0:
        quality_tier = "Tier 1: Classe Mundial (Wide/Narrow Moat)"
        quality_tag = "CLASSE_MUNDIAL"
    elif quality_score >= 65.0:
        quality_tier = "Tier 2: Empresa Sólida / Saudável"
        quality_tag = "SOLIDA"
    elif quality_score >= 50.0:
        quality_tier = "Tier 3: Sem Fosso Claro / Sensível ao Ciclo"
        quality_tag = "MEDIOCRE"
    else:
        quality_tier = "Tier 4: Fragilidade Operacional / Risco de Capital"
        quality_tag = "RISCO_ESTRUTURAL"

    return {
        "quality_score": quality_score,
        "quality_tier": quality_tier,
        "quality_tag": quality_tag,
        "pilar_rentabilidade": round(score_pilar_rentabilidade, 1),
        "pilar_solidez": round(score_pilar_solidez, 1),
        "pilar_consistencia": round(score_pilar_consistencia, 1),
        "is_financial": True,
        "sub_scores": {
            "roic": s_roe,
            "roe": s_roe,
            "mrg_liq": s_mrg,
            "div_liq_ebitda": score_pilar_solidez,
            "liq_corr": score_pilar_solidez,
            "cresc_rec5a": s_cresc,
            "mrg_bruta": s_mrg,
        },
        "score_breakdown": {
            "pesos": {"rentabilidade": 40, "solidez": 35, "consistencia": 25},
            "basileia_pct": bas_pct,
            "basileia_quarter": bas_info.get("latest_quarter") if bas_info else None,
            "basileia_min_pct": bas_min,
            "resiliencia_10a": res10,
            "ajustes_aplicados": ajustes_aplicados,
        },
    }


def calculate_business_quality(row: Dict[str, Any], sector_name: str = "", hist_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Calcula o Moat Quality Score (0 a 92.5) com base estrita nos 3 pilares de Charlie Munger:
    - Rentabilidade: ROIC/ROE Efetivos com Memória Temporal Quinquenal (60% LTM + 40% Histórico).
    - Solidez: Balanço patrimonial, solvência líquida e liquidez corrente contínua.
    - Consistência: Resiliência de lucros no quinquênio e poder de precificação (Margem Bruta).
    - Desconto Cíclico: Incorporadoras imobiliárias e commodities recebem fator de previsibilidade de fosso econômico.
    """
    ticker = str(row.get("ticker", "")).strip().upper()
    if is_financial_sector(sector_name, ticker):
        return calculate_financial_institution_quality(row, hist_data, sector_name)

    cur_roe = row.get("roe")
    cur_roic = row.get("roic")
    cur_lucro = row.get("lucro_liq")
    cur_rec = row.get("receita_liq")
    full_sec_name = f"{sector_name} {row.get('setor', '')} {row.get('subsetor', '')}".strip()

    is_util = is_regulated_utility(full_sec_name, ticker)
    is_cyc = is_cyclical_sector(full_sec_name, ticker)
    is_com = is_commodity_sector(full_sec_name)
    is_disc = is_consumer_discretionary_sector(full_sec_name, ticker)

    h_metrics = extract_historical_metrics(hist_data, cur_roe, cur_roic, cur_lucro, cur_rec)
    effective_roe = h_metrics["effective_roe"] if (h_metrics["has_history"] and h_metrics["effective_roe"] is not None) else cur_roe
    effective_roic = h_metrics["effective_roic"] if (h_metrics["has_history"] and h_metrics["effective_roic"] is not None) else cur_roic

    # Para Concessões Reguladas (Energia/Saneamento/Telecom sob IFRIC 12), o ROIC contábil bruto subestima o retorno econômico real sobre a RAB
    if is_util and effective_roic is not None and effective_roe is not None and effective_roe > effective_roic and effective_roic > 0.08:
        effective_roic = (effective_roic * 0.50) + (effective_roe * 0.50)

    # Estrutura de capital para validação de Solidez, Interest Burden e Compounder
    dle_val = row.get("div_liq_ebitda")
    dle_num = float(dle_val) if dle_val is not None and str(dle_val).lower() not in ["none", "nan"] else None
    det = row.get("details", {}) or {}
    dl_val = det.get("divida_liquida")
    dl_num = float(dl_val) if dl_val is not None and str(dl_val).lower() not in ["none", "nan"] else None
    ebit_12m = det.get("ebit_12m")
    ebit_num = float(ebit_12m) if ebit_12m is not None and str(ebit_12m).lower() not in ["none", "nan"] else None
    lucro_12m = det.get("lucro_liq_12m") if det.get("lucro_liq_12m") is not None else cur_lucro
    lucro_num = float(lucro_12m) if lucro_12m is not None and str(lucro_12m).lower() not in ["none", "nan"] else None
    pl_num_det = float(det.get("patrimonio_liquido") or row.get("patrim_liq") or 0.0)
    mrg_liq_val = float(row.get("mrg_liq") or 0.0)

    is_net_cash = (dl_num is not None and dl_num < 0) or (dle_num is not None and dle_num < 0)
    is_controlled_debt = is_net_cash or (dle_num is not None and dle_num <= (3.2 if is_util else 1.8))

    # Sanitização CFA contra Lucro Líquido Inflado por Crédito Tributário One-Off (ex: VTRU3 onde Lucro > EBIT mesmo com dívida)
    has_tax_credit_distortion = (not is_net_cash and ebit_num is not None and ebit_num > 0 and lucro_num is not None and lucro_num > ebit_num * 0.90)
    if has_tax_credit_distortion and pl_num_det > 0:
        norm_lucro = ebit_num * 0.66
        cur_roe = norm_lucro / pl_num_det
        effective_roe = min(float(effective_roe or cur_roe), (cur_roe * 0.70) + (float(effective_roe or cur_roe) * 0.30))
        if cur_rec and float(cur_rec) > 0:
            mrg_liq_val = norm_lucro / float(cur_rec)

    # Teste DuPont de Erosão Financeira do EBIT (Interest Burden: quanto do EBIT sobra após juros e impostos)
    # Caso ASAI3 / Varejo Alavancado: EBIT alto, mas despesa financeira consome > 65% do EBIT e margem líquida < 3,5%
    # Diferenciação Forense: se a empresa tem Dívida/EBITDA baixa (<= 1,5x) e o lucro 3M anualizado é forte (> 35% do EBIT 12M),
    # a queda do Lucro 12M decorre de provisão/impairment não-caixa de 1 trimestre (ex: VALE3, SAPR11), e não de erosão por juros!
    l3_raw_chk = det.get("lucro_liq_3m")
    l3_num_chk = float(l3_raw_chk) if l3_raw_chk is not None and str(l3_raw_chk).lower() not in ["none", "nan"] else None
    is_non_cash_oneoff_provision = (
        (is_net_cash or (dle_num is not None and dle_num <= 1.5))
        and ebit_num is not None and ebit_num > 0
        and l3_num_chk is not None and (4.0 * l3_num_chk) >= ebit_num * 0.35
    )
    if is_non_cash_oneoff_provision and pl_num_det > 0 and l3_num_chk is not None:
        norm_roe_run = (4.0 * l3_num_chk) / pl_num_det
        if effective_roe is not None:
            effective_roe = max(float(effective_roe), min(norm_roe_run, 0.16))
        if cur_rec and float(cur_rec) > 0:
            mrg_liq_val = max(mrg_liq_val, (4.0 * l3_num_chk) / float(cur_rec))

    interest_burden = (lucro_num / ebit_num) if (ebit_num is not None and ebit_num > 0 and lucro_num is not None) else 1.0
    has_severe_interest_erosion = (not is_net_cash and not is_non_cash_oneoff_provision and interest_burden < 0.35 and mrg_liq_val < 0.035)

    # Obter ROIC efetivo e contábil LTM percentual (%):
    r_roic_pct = None
    if effective_roic is not None and not math.isnan(effective_roic):
        r_roic_pct = effective_roic * 100.0 if abs(effective_roic) < 2.0 else effective_roic

    # 1. Rentabilidade (Peso 40%) - ROIC, ROE e Margem Líquida em Curvas Contínuas
    s_roic = score_roic(effective_roic)
    s_roe = score_roe(effective_roe)
    s_mrg_liq = score_mrg_liq(mrg_liq_val)
    score_pilar_rentabilidade = (s_roic * 0.40) + (s_roe * 0.35) + (s_mrg_liq * 0.25)

    # 2. Solidez Financeira (Peso 35%) - 70% Dívida Líquida/EBITDA e 30% Liquidez Corrente (com ajuste p/ Ciclo de Caixa Negativo e Concessões)
    patrim_liq = row.get("patrim_liq")
    has_negative_equity = (patrim_liq is not None and patrim_liq < 0) or ("PATRIMONIO_LIQUIDO_NEGATIVO" in row.get("alert_flags", []))

    if has_negative_equity:
        s_dl_ebitda = 0.0
        s_liq_corr = 0.0
        score_pilar_solidez = 0.0
    else:
        effective_dle = (max(0.0, dle_num - 1.5) if (is_util and dle_num is not None and dle_num > 0) else dle_num)
        s_dl_ebitda = score_div_liq_ebitda(effective_dle)
        s_liq_corr = score_liq_corr(row.get("liq_corr"))
        # Empresas em Caixa Líquido comprovado ou Utilities com receita contratada não são punidas por ciclo de giro negativo
        if is_net_cash and s_liq_corr >= 45.0:
            s_liq_corr = max(78.0, s_liq_corr)
        elif is_util and s_liq_corr >= 35.0:
            s_liq_corr = max(72.0, s_liq_corr)
        score_pilar_solidez = (s_dl_ebitda * 0.70) + (s_liq_corr * 0.30)
        if has_severe_interest_erosion:
            score_pilar_solidez = max(25.0, score_pilar_solidez - 22.0)

    # 3. Consistência e Defensibilidade (Peso 25%)
    anos_lucro = h_metrics["anos_com_lucro"]
    total_anos = h_metrics.get("total_anos_registrados", 5)
    if anos_lucro == total_anos:
        base_cons = 86.0
    elif anos_lucro == total_anos - 1:
        base_cons = 68.0
    else:
        base_cons = 45.0

    s_cresc = score_cresc_rec5a(row.get("cresc_rec5a"))
    s_mrg_bruta = score_mrg_bruta(row.get("mrg_bruta"))

    # Ajuste de Intensidade de Capital (EBIT / EBITDA) - isenta concessões de infraestrutura
    ev_ebitda = row.get("ev_ebitda")
    ev_ebit = row.get("ev_ebit")
    capital_intensity = None
    if ev_ebitda and ev_ebit and ev_ebit > 0 and ev_ebitda > 0:
        capital_intensity = ev_ebitda / ev_ebit
        if capital_intensity < 0.60 and not is_util:
            s_mrg_bruta = max(20.0, s_mrg_bruta - 12.0)

    score_pilar_consistencia = (base_cons * 0.40) + (s_cresc * 0.30) + (s_mrg_bruta * 0.30)

    # Auditoria Factual de Caixa (DFC: FCO/LL e FCF) + Resiliência de Ciclo Completo 10 Anos (2016-2025)
    inv10_data = row.get("inv10_data") if isinstance(row.get("inv10_data"), dict) else {}
    cf_info = inv10_data.get("_cashflow") if isinstance(inv10_data.get("_cashflow"), dict) else None
    res10 = extract_10y_cycle_resilience(inv10_data)
    ajustes_aplicados: List[str] = []

    fco_12m = cf_info.get("fco_12m") if cf_info else None
    fcf_12m = cf_info.get("fcf_12m") if cf_info else None
    capex_12m = cf_info.get("capex_12m") if cf_info else None
    anos_fco_pos = cf_info.get("anos_fco_pos", 0) if cf_info else 0
    anos_fcf_pos = cf_info.get("anos_fcf_pos", 0) if cf_info else 0
    total_anos_dfc = cf_info.get("total_anos_dfc", 0) if cf_info else 0

    cash_conversion_pct: Optional[float] = None
    if fco_12m is not None and lucro_num is not None and lucro_num > 0:
        cash_conversion_pct = round((float(fco_12m) / float(lucro_num)) * 100.0, 1)

    val_merc = det.get("valor_mercado")
    fcf_yield_pct: Optional[float] = None
    if fcf_12m is not None and val_merc is not None and float(val_merc) > 0:
        fcf_yield_pct = round((float(fcf_12m) / float(val_merc)) * 100.0, 2)

    has_operating_cash_burn = False
    has_weak_cash_conversion = False
    if cf_info and fco_12m is not None and lucro_num is not None and lucro_num > 0:
        if float(fco_12m) < 0 and (fcf_12m is None or float(fcf_12m) < 0):
            if is_util:
                score_pilar_consistencia = max(20.0, score_pilar_consistencia - 4.0)
                ajustes_aplicados.append("-4,0 pts Consistência: FCO negativo em ciclo de Capex regulado")
            else:
                has_operating_cash_burn = True
                score_pilar_consistencia = max(15.0, score_pilar_consistencia - 10.0)
                ajustes_aplicados.append(f"-10,0 pts Consistência: Lucro contábil com queima de caixa operacional (FCO/LL {cash_conversion_pct:.0f}%)")
        elif (not is_util) and cash_conversion_pct is not None and cash_conversion_pct < 50.0 and (fcf_12m is not None and float(fcf_12m) < 0):
            has_weak_cash_conversion = True
            score_pilar_consistencia = max(20.0, score_pilar_consistencia - 6.0)
            ajustes_aplicados.append(f"-6,0 pts Consistência: Baixa conversão em caixa (FCO/LL {cash_conversion_pct:.0f}% e FCF negativo)")
        elif cash_conversion_pct is not None and cash_conversion_pct >= 85.0 and (fcf_12m is not None and float(fcf_12m) > 0) and (total_anos_dfc >= 3 and anos_fco_pos == total_anos_dfc):
            score_pilar_consistencia = min(94.0, score_pilar_consistencia + 3.0)
            ajustes_aplicados.append(f"+3,0 pts Consistência: Conversão de caixa auditada forte (FCO/LL {cash_conversion_pct:.0f}%, {anos_fco_pos}/{total_anos_dfc} anos FCO+)")

    if res10["anos_avaliados"] >= 8 and res10["prejuizos"] == 0 and (res10["roe_medio_10a_pct"] or 0.0) >= 12.0:
        score_pilar_consistencia = min(94.0, score_pilar_consistencia + 2.5)
        ajustes_aplicados.append(f"+2,5 pts Consistência: 100% lucrativa em {res10['anos_avaliados']} anos (ROE médio {res10['roe_medio_10a_pct']:.1f}%)")
    elif res10["anos_avaliados"] >= 7 and res10["prejuizos"] >= 3:
        score_pilar_consistencia = max(20.0, score_pilar_consistencia - 8.0)
        ajustes_aplicados.append(f"-8,0 pts Consistência: {res10['prejuizos']} anos de prejuízo no ciclo 10A ({', '.join(res10['years_with_loss'][:5])})")
    elif res10["anos_avaliados"] >= 7 and res10["prejuizos"] == 2:
        score_pilar_consistencia = max(20.0, score_pilar_consistencia - 4.0)
        ajustes_aplicados.append(f"-4,0 pts Consistência: 2 anos de prejuízo no ciclo 10A ({', '.join(res10['years_with_loss'])})")
    elif res10["anos_avaliados"] >= 7 and res10["prejuizos"] == 1:
        score_pilar_consistencia = max(20.0, score_pilar_consistencia - 1.5)

    # Prêmio CFA de Compounder (integrado DENTRO dos pilares; exige ROE >= 14.5% e crescimento positivo de receita, ou Caixa Líquido c/ ROIC >= 18%)
    cresc_raw = row.get("cresc_rec5a")
    cresc_val = float(cresc_raw) if cresc_raw is not None and str(cresc_raw).lower() not in ["none", "nan"] else 0.0
    if abs(cresc_val) > 2.0:
        cresc_val = cresc_val / 100.0
    cur_roe_num = float(cur_roe) if cur_roe is not None else 0.0
    cur_roic_num = float(cur_roic) if cur_roic is not None else 0.0
    is_genuine_compounder = (cur_roe_num >= 0.145 and cresc_val >= 0.02) or (is_net_cash and cur_roic_num >= 0.18)

    if (
        r_roic_pct is not None
        and r_roic_pct >= 15.5
        and is_genuine_compounder
        and is_controlled_debt
        and not has_negative_equity
        and not is_cyc
        and not is_com
        and anos_lucro == total_anos
    ):
        compounder_boost = min(6.5, 1.5 + ((r_roic_pct - 15.5) * 0.35))
        score_pilar_rentabilidade = min(94.0, score_pilar_rentabilidade + compounder_boost)
        score_pilar_solidez = min(93.0, score_pilar_solidez + (compounder_boost * 0.65))
        score_pilar_consistencia = min(92.0, score_pilar_consistencia + (compounder_boost * 0.60))

    # Ajuste Setorial de Previsibilidade de Fosso Econômico (aplicado proporcionalmente aos pilares para preservar a soma exata)
    sector_factor = 1.0
    if is_cyc:
        # Incorporadoras / Construção Civil / Autopeças / Bens de Capital Cíclicos
        sector_factor = 0.90
    elif is_com:
        # Produtores de Commodities: tomadores de preço, vulneráveis ao ciclo global
        sector_factor = 0.88
    elif is_disc:
        # Varejo Discricionário e Moda: sensível ao ciclo de crédito e juros domésticos
        sector_factor = 0.94

    if sector_factor < 1.0:
        score_pilar_rentabilidade *= sector_factor
        score_pilar_solidez *= sector_factor
        score_pilar_consistencia *= sector_factor

    # Quality Score Bruto Ponderado (100% fiel à média ponderada dos 3 pilares)
    raw_score = (
        (score_pilar_rentabilidade * 0.40) +
        (score_pilar_solidez * 0.35) +
        (score_pilar_consistencia * 0.25)
    )

    # Salvaguarda Munger: Empresas com Passivo a Descoberto NUNCA podem passar de Tier 4
    if has_negative_equity:
        quality_score = min(35.0, round(raw_score, 1))
        quality_tier = "Tier 4: Fragilidade Operacional / Risco de Capital"
        quality_tag = "RISCO_ESTRUTURAL"
    else:
        quality_score = round(max(5.0, min(92.5, raw_score)), 1)
        
        # Trava Crítica CFA de ROIC / Criação de Valor Econômico (WACC ~13,5%) e Remuneração ao Acionista (ROE):
        # 1. Nenhuma empresa comum com retorno abaixo do WACC (< 13,5%) pode entrar no Tier 2 (>= 65,0): curva contínua de 42 a 64,2 pts.
        # 2. Empresas com ROE recorrente < 11,5% (remuneração pífia ao acionista, ex: CSED3 4%, DESK3 5%, BLAU3 8%) ficam restritas ao Tier 3.
        l3_det = det.get("lucro_liq_3m")
        rr_roe_pct = ((4.0 * float(l3_det)) / pl_num_det * 100.0) if (l3_det is not None and float(l3_det) > 0 and pl_num_det > 0) else 0.0
        eff_roe_pct = (effective_roe * 100.0 if abs(effective_roe) < 2.0 else effective_roe) if effective_roe is not None else 0.0

        if r_roic_pct is not None:
            cur_roic_pct = (cur_roic * 100.0 if abs(cur_roic) < 2.0 else cur_roic) if cur_roic is not None else r_roic_pct
            cur_roe_pct = (cur_roe * 100.0 if abs(cur_roe) < 2.0 else cur_roe) if cur_roe is not None else cur_roic_pct
            recurring_roe_pct = max(cur_roe_pct or 0.0, min(eff_roe_pct, rr_roe_pct * 1.15) if rr_roe_pct > 0 else (cur_roe_pct or 0.0))
            if (cur_roic_pct or 0.0) >= 13.5 and (cur_roe_pct or 0.0) >= 14.0:
                check_roic_pct = max(r_roic_pct, cur_roic_pct or 0.0)
            elif (not is_util) and (cur_roic_pct or 0.0) < 13.0 and (cur_roe_pct or 0.0) < 11.5:
                # Trava de Deterioração Operacional Presente (Caso SAUD3 / RANI3): se AMBOS ROIC atual (<13%) e ROE atual (<11,5%)
                # caíram abaixo do custo de capital, o histórico antigo de 2022 não pode sustentar a empresa no Tier 2
                check_roic_pct = max(cur_roic_pct or 0.0, cur_roe_pct or 0.0)
            else:
                check_roic_pct = min(r_roic_pct, max(cur_roic_pct or 0.0, recurring_roe_pct))

            is_large_telecom = ticker in {"VIVT3", "TIMS3"}
            if check_roic_pct < 10.0:
                roic_cap = max(10.0, round(42.0 + (max(-22.0, check_roic_pct) * 1.5), 1))
                if (is_util or is_large_telecom) and ((recurring_roe_pct >= 12.0) or (dle_num is not None and dle_num <= 1.2 and recurring_roe_pct >= 9.5)):
                    roic_cap = max(roic_cap, 69.5)
                quality_score = min(quality_score, roic_cap)
            elif check_roic_pct < 13.5:
                if (is_util or is_large_telecom) and ((recurring_roe_pct >= 12.0 and (dle_num is None or dle_num <= 4.0)) or (dle_num is not None and dle_num <= 1.5 and recurring_roe_pct >= 9.5)):
                    cap_mid = 73.5 if recurring_roe_pct >= 14.0 else 70.5
                else:
                    cap_mid = round(57.0 + ((check_roic_pct - 10.0) / 3.5) * 7.2, 1)  # Máx 64.2 (Tier 3)
                quality_score = min(quality_score, cap_mid)
            elif cur_roe_num < 0.145 and not (is_net_cash and cur_roic_num >= 0.18):
                # Trava CFA de Custo de Capital Próprio (Ke ~14,5%): empresa com ROE < 14,5% e sem caixa líquido c/ super ROIC fica em Tier 2 (<= 77.5)
                quality_score = min(quality_score, 77.5)
            elif (not is_util) and ((cur_roic_pct or 0.0) < 15.2 or check_roic_pct < 14.5 or (capital_intensity is not None and capital_intensity < 0.56)):
                # Trava CFA de Tier 1 (Wide Moat): exige ROIC LTM >= 15,2%, ROIC histórico >= 14,5% e conversão saudável de EBITDA em EBIT (>= 56%)
                quality_score = min(quality_score, 76.5 if (capital_intensity is not None and capital_intensity < 0.56) else 78.5)

            # Trava de Remuneração Mínima ao Acionista (ROE Recorrente < 11,5% não pode ser Tier 2, salvo Telecom/Utility desavancada c/ ROE >= 9,5%)
            if recurring_roe_pct < 11.5:
                if (is_util or is_large_telecom) and recurring_roe_pct >= 9.5 and (dle_num is not None and dle_num <= 1.5):
                    quality_score = min(quality_score, 71.5 if check_roic_pct >= 11.5 else 68.5)
                else:
                    roe_sh_cap = max(10.0, round(48.0 + max(-20.0, recurring_roe_pct) * 1.40, 1))
                    quality_score = min(quality_score, roe_sh_cap)

        # Trava de Erosão Financeira do EBIT (Caso ASAI3: juros consomem > 65% do EBIT e margem líquida < 3,5%)
        if has_severe_interest_erosion:
            quality_score = min(quality_score, 61.5)

        # Trava de Desaceleração Severa de Lucro Recente (Queda de Run-Rate > 45% em empresa fora de caixa líquido)
        if not is_net_cash and not is_util and lucro_num is not None and lucro_num > 0 and l3_det is not None:
            rr_div_val = ((4.0 * float(l3_det)) - lucro_num) / lucro_num
            if rr_div_val <= -0.45:
                quality_score = min(quality_score, 63.5)

        # Trava Crítica de Alavancagem Munger:
        # - Empresas comuns: Dívida Líquida/EBITDA >= 3.5x OU (>= 2.5x com ROE < 0)
        # - Concessões Reguladas (Project Finance indexado à inflação / RAP): >= 5.5x OU (>= 4.0x com ROE < 0.10)
        roe_val = row.get("roe")
        max_dle_cap = 5.5 if is_util else 3.5
        if dle_num is not None:
            if dle_num >= max_dle_cap or (not is_util and dle_num >= 2.5 and roe_val is not None and roe_val < 0) or (is_util and dle_num >= 4.0 and roe_val is not None and roe_val < 0.10):
                quality_score = min(45.0 if not is_util else 55.0, quality_score)

        # Travas Factuais de Conversão de Caixa (DFC) e Ciclo Completo 10A
        if has_operating_cash_burn:
            cb_cap = 64.5 if (total_anos_dfc >= 3 and anos_fco_pos <= total_anos_dfc / 2.0) else 68.5
            if quality_score > cb_cap:
                ajustes_aplicados.append(f"Trava DFC: Queima de caixa operacional com lucro contábil (teto {cb_cap:.1f})")
            quality_score = min(quality_score, cb_cap)
        elif has_weak_cash_conversion:
            if quality_score > 76.5:
                ajustes_aplicados.append("Trava DFC: Conversão de caixa < 50% com FCF negativo (teto 76,5)")
            quality_score = min(quality_score, 76.5)

        if res10["anos_avaliados"] >= 7 and res10["prejuizos"] >= 3:
            if quality_score > 72.5:
                ajustes_aplicados.append(f"Trava Ciclo 10A: {res10['prejuizos']} anos de prejuízo em 10 anos (teto 72,5)")
            quality_score = min(quality_score, 72.5)
        elif res10["anos_avaliados"] >= 7 and res10["prejuizos"] == 2:
            if quality_score > 78.5:
                ajustes_aplicados.append("Trava Ciclo 10A: 2 anos de prejuízo em 10 anos (impede Tier 1, teto 78,5)")
            quality_score = min(quality_score, 78.5)

        quality_score = round(max(10.0, min(92.5, quality_score)), 1)

        if quality_score >= 80.0:
            quality_tier = "Tier 1: Classe Mundial (Wide/Narrow Moat)"
            quality_tag = "CLASSE_MUNDIAL"
        elif quality_score >= 65.0:
            quality_tier = "Tier 2: Empresa Sólida / Saudável"
            quality_tag = "SOLIDA"
        elif quality_score >= 50.0:
            quality_tier = "Tier 3: Sem Fosso Claro / Sensível ao Ciclo"
            quality_tag = "MEDIOCRE"
        else:
            quality_tier = "Tier 4: Fragilidade Operacional / Risco de Capital"
            quality_tag = "RISCO_ESTRUTURAL"

    return {
        "quality_score": quality_score,
        "quality_tier": quality_tier,
        "quality_tag": quality_tag,
        "pilar_rentabilidade": round(score_pilar_rentabilidade, 1),
        "pilar_solidez": round(score_pilar_solidez, 1),
        "pilar_consistencia": round(score_pilar_consistencia, 1),
        "is_financial": False,
        "capital_intensity": capital_intensity,
        "sub_scores": {
            "roic": s_roic,
            "roe": s_roe,
            "mrg_liq": s_mrg_liq,
            "div_liq_ebitda": s_dl_ebitda,
            "liq_corr": s_liq_corr,
            "cresc_rec5a": s_cresc,
            "mrg_bruta": s_mrg_bruta,
        },
        "score_breakdown": {
            "pesos": {"rentabilidade": 40, "solidez": 35, "consistencia": 25},
            "fco_12m": fco_12m,
            "fcf_12m": fcf_12m,
            "capex_12m": capex_12m,
            "cash_conversion_pct": cash_conversion_pct,
            "fcf_yield_pct": fcf_yield_pct,
            "anos_fco_pos": anos_fco_pos,
            "anos_fcf_pos": anos_fcf_pos,
            "total_anos_dfc": total_anos_dfc,
            "dfc_quarter": cf_info.get("latest_quarter") if cf_info else None,
            "resiliencia_10a": res10,
            "ajustes_aplicados": ajustes_aplicados,
        },
    }


def evaluate_entry_valuation(row: Dict[str, Any], sector_name: str = "", quality_score: float = None) -> Dict[str, Any]:
    """
    Filtro 2: Modelagem Fundamentalista de Múltiplos e Solvência:
    - Spread vs NTN-B (Equity Risk Premium Real)
    - Payout Implícito (DY / EY)
    - Alerta de Pico de Ciclo de Commodities
    - Cobertura da Dívida pelo EBIT (Anti-Selic Alta)
    """
    pl = row.get("pl")
    ev_ebitda = row.get("ev_ebitda")
    ev_ebit = row.get("ev_ebit")
    earnings_yield = row.get("earnings_yield")
    div_yield = row.get("div_yield") or 0.0
    div_liq_ebitda = row.get("div_liq_ebitda")
    roic = row.get("roic") or 0.0
    ticker = str(row.get("ticker", "")).strip().upper()
    is_fin = is_financial_sector(sector_name, ticker)
    is_com = is_commodity_sector(sector_name)

    # SALVAGUARDA INSTITUCIONAL INEGOCIÁVEL: Passivo a Descoberto (PL Negativo)
    patrim_liq = row.get("patrim_liq")
    has_negative_equity = (patrim_liq is not None and patrim_liq < 0) or ("PATRIMONIO_LIQUIDO_NEGATIVO" in row.get("alert_flags", []))

    if has_negative_equity:
        pl_val = f"{pl:.1f}x" if pl else "N/D"
        ey_val = round((100.0 / pl), 2) if (pl and pl > 0) else None
        ey_sp = round(ey_val - NTN_B_BENCHMARK, 2) if ey_val else None
        pl_num = abs(patrim_liq) / 1e9 if patrim_liq else 0
        return {
            "entry_status": "🔴 MÚLTIPLOS ELEVADOS / ALTO RISCO",
            "entry_tag": "ESTICADA",
            "entry_color": "#EF4444",
            "earnings_yield_pct": ey_val,
            "ey_spread": ey_sp,
            "payout_implicito": None,
            "payout_tag": "N/D (Insolvência Técnica)",
            "is_commodity_peak": False,
            "is_debt_vulnerable": True,
            "capital_intensity": None,
            "cfa_flags": ["PATRIMONIO_LIQUIDO_NEGATIVO", "PASSIVO_A_DESCOBERTO"],
            "rationale": (
                f"Patrimônio Líquido negativo de -R$ {pl_num:.2f} bilhões (passivo a descoberto). "
                f"O P/L aparente de {pl_val} decorre de renegociações contábeis não-caixa de dívida e variações cambiais. "
                "Incompatível com critérios de solidez contábil e preservação patrimonial."
            ),
        }

    if pl is None or pl <= 0:
        return {
            "entry_status": "🔴 MÚLTIPLOS ELEVADOS / SEM BASE DE LUCRO",
            "entry_tag": "ESTICADA",
            "entry_color": "#EF4444",
            "earnings_yield_pct": None,
            "ey_spread": None,
            "payout_implicito": None,
            "payout_tag": "N/D",
            "is_commodity_peak": False,
            "is_debt_vulnerable": False,
            "capital_intensity": None,
            "cfa_flags": ["PREJUIZO_CONTABIL"],
            "rationale": "Empresa reportando prejuízo contábil no período LTM (P/L negativo). Ausência de base de lucros operacionais para cálculo de múltiplos e rendimento.",
        }

    ey_pct = (earnings_yield * 100.0) if earnings_yield else (100.0 / pl)

    # CRITÉRIO 2: Spread de Earnings Yield vs. NTN-B (Equity Risk Premium Local)
    ey_spread = round(ey_pct - NTN_B_BENCHMARK, 2)

    # CRITÉRIO 6: Payout Implícito (Dividend Yield / Earnings Yield = DY * P/L)
    payout_implicito = round((div_yield * pl), 2) if (pl and div_yield is not None) else None
    if payout_implicito is not None:
        if payout_implicito > 1.05:
            payout_tag = "⚠️ INSUSTENTÁVEL (>100% dos Lucros)"
        elif 0.40 <= payout_implicito <= 0.85:
            payout_tag = "💎 SAUDÁVEL E DISCIPLINADO (40%-85%)"
        else:
            payout_tag = "📈 RETENÇÃO / REINVESTIMENTO"
    else:
        payout_tag = "N/D"

    # CRITÉRIO 4: Alerta de Pico de Ciclo de Commodities
    is_commodity_peak = False
    if is_com and pl < 6.5 and roic > 0.18:
        is_commodity_peak = True

    # CRITÉRIO 5: Cobertura da Dívida pelo EBIT (Anti-Selic Alta)
    # Se div_liq_ebitda for alto (>2.5x), estima-se que a Selic consumirá grande fatia do EBIT
    is_debt_vulnerable = False
    if not is_fin and div_liq_ebitda is not None and div_liq_ebitda > 2.8:
        is_debt_vulnerable = True

    # CRITÉRIO 1: Intensidade de Capital (EBITDA vs EBIT) - não aplicável a instituições financeiras
    capital_intensity = None
    if not is_fin and ev_ebitda and ev_ebit and ev_ebit > 0 and ev_ebitda > 0:
        capital_intensity = ev_ebitda / ev_ebit

    # Flags Institucionais de Risco / Auditoria
    cfa_flags = []
    if is_commodity_peak:
        cfa_flags.append("PICO_DE_CICLO_COMMODITIES")
    if is_debt_vulnerable:
        cfa_flags.append("ALTA_VULNERABILIDADE_JUROS")
    if ey_spread < 0.0:
        cfa_flags.append("PREMIO_RISCO_NEGATIVO_NTNB")
    if payout_implicito and payout_implicito > 1.05:
        cfa_flags.append("PAYOUT_DESALAVANCAGEM_ALERTA")

    # Classificação do Status de Entrada com Filtro Rigoroso (3 Alternativas Estritas)
    is_asymmetry = False
    is_stretched = False

    if is_fin:
        pvp_val = row.get("pvp")
        # Para bancos e holdings financeiras: P/L atrativo (< 9.5x) e spread sobre NTN-B (>= +3.5%)
        # Ou com P/VP em desconto patrimonial (P/VP <= 1.20x) com P/L de um dígito
        if (pl < 9.5 and ey_spread >= 3.5) or (pvp_val is not None and pvp_val <= 1.20 and pl < 10.5 and ey_spread >= 2.5):
            is_asymmetry = True
        elif pl > 15.0 or ey_spread < 0.0 or (pvp_val is not None and pvp_val > 3.0):
            is_stretched = True
    else:
        ev_cond = (ev_ebitda is not None and ev_ebitda > 0 and ev_ebitda < 6.0) or (ev_ebitda is None)
        # Assimetria requer: P/L < 8x, Spread NTN-B >= +5.0% e EV/EBITDA < 6x
        if pl < 8.0 and ey_spread >= 5.0 and ev_cond:
            # Se for pico de ciclo evidente de commodity, modera a classificação
            if not is_commodity_peak:
                is_asymmetry = True
        elif pl > 15.0 or (ev_ebitda is not None and ev_ebitda > 10.0) or ey_spread < 0.0:
            is_stretched = True

    # Regra de correção 1 (Curva Valor vs Qualidade Ajustada por Estrutura de Capital):
    # a) Se Caixa Líquido e EV/EBITDA <= 6.0x (mesmo com P/L entre 12x e 16x): bônus de desconto (eleva teto justo para até 16.5x)
    # b) Se Dívida Líquida/EBITDA > 2.5x: exige desconto de P/L 25% maior (reduz teto justo em 25%)
    qs = quality_score if quality_score is not None else row.get("quality_score")
    base_exp_pl = (3.5 + 20.0 * (((max(20.0, min(100.0, float(qs))) - 20.0) / 80.0) ** 1.6)) if qs is not None else 15.38
    exp_pl = base_exp_pl

    det = row.get("details", {}) or {}
    dl_val = det.get("divida_liquida")
    dl_num = float(dl_val) if dl_val is not None and str(dl_val).lower() not in ["none", "nan"] else None
    dle_val = row.get("div_liq_ebitda")
    dle_num = float(dle_val) if dle_val is not None and str(dle_val).lower() not in ["none", "nan"] else None
    eveb_val = row.get("ev_ebitda")
    eveb_num = float(eveb_val) if eveb_val is not None and str(eveb_val).lower() not in ["none", "nan"] else None
    is_net_cash = (dl_num is not None and dl_num < 0) or (dle_num is not None and dle_num < 0)

    is_high_debt = (not is_fin) and (dle_num is not None and dle_num > 2.5)
    is_net_cash_bonus = (not is_fin) and is_net_cash and (eveb_num is not None and 0 < eveb_num <= 6.0)

    if is_high_debt:
        exp_pl = base_exp_pl * 0.75  # Exige desconto 25% maior
    elif is_net_cash_bonus:
        exp_pl = max(base_exp_pl * 1.15, 13.5)  # Bônus de desconto por caixa líquido robusto (alinhado 100% com calcAdjustedFairPL)

    roe_cur = row.get("roe")
    pvp_cur = row.get("pvp")
    vpa_cur = det.get("vpa")
    has_neg_eq_val = has_negative_equity or (pvp_cur is not None and float(pvp_cur) < 0) or (vpa_cur is not None and float(vpa_cur) < 0)
    is_distressed_val = has_neg_eq_val or (not is_fin and dle_num is not None and dle_num >= 3.0 and roe_cur is not None and float(roe_cur) < 0)

    is_util_val = is_regulated_utility(sector_name, ticker)
    qs_num = float(qs or 50.0)
    roe_num_val = float(roe_cur or 0.0)
    roic_num_val = float(roic or 0.0)
    DISTRESSED_VAL_TICKERS = {"LIGT3", "AMER3", "OIBR3", "AZUL3", "AZUL4", "GOLL4", "CVCB3", "BHIA3", "PCAR3", "ONCO3", "RCSL4", "ENJU3"}
    is_debt_trap_val = (not is_fin) and (dle_num is not None) and (dle_num > (3.5 if (is_util_val and qs_num >= 68.0) else 2.5))
    is_value_trap = (qs_num < 60.0) or (roe_num_val < 0.10 and (is_fin or roic_num_val < 0.13)) or is_debt_trap_val or (ticker in DISTRESSED_VAL_TICKERS)

    is_above_curve = (pl is not None and pl > 0 and pl < exp_pl and not is_distressed_val and not is_value_trap)
    
    pl_rr = row.get("pl_run_rate")
    if pl_rr is None:
        pl_rr = det.get("pl_run_rate")
    is_low_pl = (pl is not None and pl > 0 and pl <= 12.0 and (pl_rr is None or pl_rr <= 12.0))

    if is_above_curve or is_low_pl or (is_net_cash_bonus and pl is not None and pl <= 16.5):
        is_stretched = False
        if not is_asymmetry:
            if (pl is not None and pl <= 10.0) or (ey_spread is not None and ey_spread >= 3.0) or is_above_curve or is_net_cash_bonus:
                is_asymmetry = True

    # Trava para empresas altamente endividadas: bloqueia assimetria favorável se não atingir desconto rigoroso
    if is_high_debt and (pl is not None and pl >= exp_pl):
        is_asymmetry = False

    # Alinhamento Rigoroso de Badges de Valuation (Eliminação de Contradições 100% igual ao Front-End):
    # - Se está Acima da Curva (Desconto) -> MÚLTIPLOS ATRATIVOS (se P/L <= 11x) ou DESCONTO RELATIVO AO MOAT (se P/L > 11x)
    # - Se está Abaixo da Curva (Prêmio) -> MÚLTIPLOS EXIGENTES (se P/L > 15x) ou PRÊMIO SOBRE A CURVA
    if is_distressed_val:
        status = "🔴 MÚLTIPLOS ELEVADOS / ALTO RISCO"
        tag = "ESTICADA"
        color = "#EF4444"
        rationale = (
            f"Balanço sob forte pressão financeira (Dívida Líq./EBITDA de {dle_num:.1f}x associada a prejuízo contábil/ROE negativo). "
            f"P/L de {pl:.1f}x não oferece margem de segurança frente ao risco de estrutura de capital."
        ) if dle_num is not None else "Estrutura patrimonial pressionada; múltiplos sem margem de segurança."
    elif is_above_curve:
        if pl is not None and pl <= 11.0:
            status = "🟢 MÚLTIPLOS ATRATIVOS"
            tag = "ASSIMETRIA_FAVORAVEL"
            color = "#10B981"
        else:
            status = "🔵 DESCONTO RELATIVO AO MOAT"
            tag = "DESCONTO_MOAT"
            color = "#0284C7"
        if is_net_cash_bonus:
            rationale = (
                f"Valuation atrativo ajustado por estrutura de capital: opera com Caixa Líquido e EV/EBITDA de {eveb_num:.1f}x (<= 6,0x), "
                f"neutralizando a distorção do P/L tradicional ({pl:.1f}x) e conferindo assimetria favorável."
            )
        else:
            rationale = (
                f"Earnings Yield de {ey_pct:.1f}% confere spread de {ey_spread:+.1f}% sobre a NTN-B real (6,5%). "
                f"P/L de {pl:.1f}x negocia abaixo da curva de referência ajustada ({exp_pl:.1f}x) para seu nível de qualidade."
            )
    else:
        if pl is not None and pl > 15.0:
            status = "🔴 MÚLTIPLOS EXIGENTES"
            tag = "ESTICADA"
            color = "#EF4444"
            spread_msg = f"Spread vs NTN-B comprimido em {ey_spread:+.1f}%" if ey_spread < 2.0 else f"P/L elevado de {pl:.1f}x"
            debt_warn = f" Alavancagem de {dle_num:.1f}x EBITDA impõe exigência de 25% a mais de desconto." if is_high_debt else ""
            rationale = (
                f"{spread_msg}.{debt_warn} Earnings Yield de {ey_pct:.1f}% reflete cotação negociando com prêmio em múltiplos frente aos pares e à taxa real soberana."
            )
        else:
            status = "🟡 PRÊMIO SOBRE A CURVA"
            tag = "PRECO_JUSTO"
            color = "#F59E0B"
            rationale = (
                f"P/L de {pl:.1f}x e Earnings Yield de {ey_pct:.1f}% (Spread de {ey_spread:+.1f}% sobre NTN-B). "
                f"Múltiplos negociam acima da curva de referência ajustada ({exp_pl:.1f}x) para o nível de qualidade do ativo."
            )

    return {
        "entry_status": status,
        "entry_tag": tag,
        "entry_color": color,
        "earnings_yield_pct": round(ey_pct, 2),
        "ey_spread": ey_spread,
        "payout_implicito": payout_implicito,
        "payout_tag": payout_tag,
        "is_commodity_peak": is_commodity_peak,
        "is_debt_vulnerable": is_debt_vulnerable,
        "capital_intensity": capital_intensity,
        "cfa_flags": cfa_flags,
        "rationale": rationale,
    }


def generate_cfa_verdict(
    ticker: str,
    company_name: str,
    quality_data: Dict[str, Any],
    valuation_data: Dict[str, Any],
    metrics: Dict[str, Any],
) -> List[Dict[str, str]]:
    """
    Síntese Executiva Fundamentalista baseada no Framework Munger & Balanços Auditados CVM.
    Incorpora 6 critérios analíticos em 3 bullets objetivos e aprofundados:
    1. Eficiência Operacional (Moat, ROIC, ROE, Margem e Disciplina de Capital)
    2. Estrutura de Capital & Riscos (Endividamento, Intensidade de Capital Capex e Ciclicalidade)
    3. Análise Quantitativa de Múltiplos & NTN-B (Spread real frente ao Tesouro IPCA+)
    """
    q_score = quality_data["quality_score"]
    is_fin = quality_data.get("is_financial", False)
    roic = metrics.get("roic") or 0.0
    roe = metrics.get("roe") or 0.0
    mrg_liq = metrics.get("mrg_liq") or 0.0
    cresc = metrics.get("cresc_rec5a") or 0.0
    dl_ebitda = metrics.get("div_liq_ebitda")
    is_net_cash = metrics.get("is_net_cash", False)
    ey = valuation_data.get("earnings_yield_pct")
    ey_spread = valuation_data.get("ey_spread")
    payout = valuation_data.get("payout_implicito")
    payout_tag = valuation_data.get("payout_tag", "")
    is_com_peak = valuation_data.get("is_commodity_peak", False)
    is_debt_vuln = valuation_data.get("is_debt_vulnerable", False)
    cap_intensity = valuation_data.get("capital_intensity")

    is_passivo_descoberto = valuation_data.get("entry_tag") == "PASSIVO_DESCOBERTO" or (metrics.get("patrim_liq") is not None and metrics.get("patrim_liq") < 0)

    q_score_str = f"{float(q_score):.1f}".replace(".", ",")

    # BULLET 1: Por que é boa? (Fosso & Eficiência de Capital)
    if is_passivo_descoberto:
        pl_val = abs(metrics.get("patrim_liq", 0)) / 1e9
        bullet_1 = (
            f"**Insolvência Técnica & Passivo a Descoberto:** {company_name} opera com patrimônio líquido negativo de -R$ {pl_val:.2f} bilhões. "
            f"Todos os ativos somados não cobrem o montante devido aos credores e arrendadores. "
            f"Quality Score limitado pelo modelo Munger em **{q_score_str}/100** ({quality_data['quality_tier']})."
        )
    else:
        positives = []
        if is_fin:
            positives.append(f"instituição financeira/holding bancária com ROE estrutural de {roe*100:.1f}%")
            if 0.15 <= mrg_liq <= 1.0:
                positives.append(f"alta margem líquida bancária de {mrg_liq*100:.1f}%")
            elif mrg_liq > 1.0:
                positives.append("geração robusta via equivalência patrimonial de coligadas")
        else:
            if roic >= 0.14:
                positives.append(f"geração real de valor econômico (ROIC de {roic*100:.1f}% com spread sobre WACC)")
            elif roe >= 0.18:
                positives.append(f"alta rentabilidade patrimonial (ROE de {roe*100:.1f}%)")
            elif roic >= 0.10:
                positives.append(f"retorno sobre capital estável (ROIC de {roic*100:.1f}%)")
            if mrg_liq >= 0.12:
                positives.append(f"poder de precificação sustentável (Margem Líquida de {mrg_liq*100:.1f}%)")
            if is_net_cash:
                positives.append("balanço ultraconservador em caixa líquido")
            elif dl_ebitda is not None and 0 <= dl_ebitda <= 1.5:
                positives.append(f"alavancagem controlada de {dl_ebitda:.2f}x Dív. Líq./EBITDA")

        if cresc >= 0.08:
            positives.append(f"expansão secular de receita de {cresc*100:.1f}% a.a. em 5 anos")

        if payout and 0.40 <= payout <= 0.85:
            positives.append(f"política de proventos sustentável (Payout Implícito de {payout*100:.0f}%)")

        if not positives:
            positives.append("empresa com liquidez auditada e operação estabelecida no mercado doméstico")

        bullet_1 = (
            f"**Fundamentos & Fosso Competitivo:** {company_name} apresenta {', '.join(positives[:3])}. "
            f"Quality Score consolidado em **{q_score_str}/100** ({quality_data['quality_tier']})."
        )

    # BULLET 2: Onde está o risco? (Teste Ácido de Juros, Capex e Ciclos)
    risks = []
    if is_com_peak:
        risks.append(
            "⚠️ **Alerta de Pico de Ciclo de Commodities**: Múltiplos baixos e retornos elevados refletem o ápice de preços de matérias-primas no mercado global, exigindo cautela com eventual reversão à média"
        )
    if not is_fin and is_debt_vuln:
        risks.append(
            f"⚠️ **Vulnerabilidade a Juros (Selic Alta)**: Alavancagem de {dl_ebitda:.2f}x Dív.Líq/EBITDA impõe expressiva carga de despesas financeiras em ambiente monetário restritivo"
        )
    if not is_fin and cap_intensity is not None and cap_intensity < 0.60:
        risks.append(
            f"⚠️ **Intensidade de Capital Elevada (Munger Acid Test)**: Apenas {cap_intensity*100:.0f}% do EBITDA se converte em EBIT, demonstrando pesado arrasto de Capex de manutenção e depreciação"
        )
    if payout and payout > 1.05:
        risks.append(
            f"⚠️ **Payout Excedente ({payout*100:.0f}%)**: Proventos superam o lucro líquido LTM gerado, sinalizando que a distribuição é financiada por desalavancagem de caixa ou endividamento"
        )
    if not is_fin and dl_ebitda is not None and dl_ebitda > 3.0 and not is_debt_vuln:
        risks.append(f"alavancagem de {dl_ebitda:.2f}x Dív.Líq/EBITDA requer monitoramento contínuo")
    if not is_fin and mrg_liq < 0.05 and mrg_liq > 0:
        risks.append(f"margem líquida comprimida ({mrg_liq*100:.1f}%), vulnerável a pressão inflacionária de insumos")
    if not is_fin and roic < 0.10 and not is_passivo_descoberto:
        risks.append(f"retorno sobre capital ({roic*100:.1f}%) abaixo do custo de oportunidade (WACC nominal ~13,5%), sinalizando destruição de valor econômico (EVA negativo)")

    if is_fin:
        risks.append("sensibilidade ao ciclo de crédito bancário (inadimplência/PDD), margem financeira de intermediação e oscilações da taxa Selic")

    if not risks:
        risks.append("riscos primariamente atrelados ao cenário macroeconômico doméstico, oscilações do câmbio e custo de crédito soberano")

    bullet_2 = f"**Pontos de Atenção & Riscos:** {'; '.join(risks[:2])}."

    # BULLET 3: Como está a entrada? (Spread Real vs NTN-B)
    if ey_spread is not None:
        spread_str = f"+{ey_spread:.1f}%" if ey_spread > 0 else f"{ey_spread:.1f}%"
    else:
        spread_str = "N/D"

    ey_str = f"**{ey:.1f}% a.a.**" if ey is not None else "**N/D (Prejuízo)**"
    bullet_3 = (
        f"**Comportamento de Múltiplos & NTN-B:** {valuation_data['entry_status']}. "
        f"Earnings Yield auditado em {ey_str} (Spread vs. NTN-B real de 6,5%: **{spread_str}**). "
        f"{valuation_data['rationale']}"
    )

    return [
        {"title": "1. Fundamentos & Eficiência Operacional", "content": bullet_1, "icon": "diamond"},
        {"title": "2. Estrutura de Capital & Riscos Observados", "content": bullet_2, "icon": "shield"},
        {"title": "3. Análise Quantitativa de Múltiplos & NTN-B", "content": bullet_3, "icon": "scale"},
    ]
