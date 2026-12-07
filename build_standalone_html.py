"""
build_standalone_html.py
========================
Gera a aplicacao web standalone institucional (single-file HTML) para o
JP Morgan e Charlie Munger B3 Terminal.
Embedda os dados auditados em JSON diretamente no arquivo e integra:
1. Botao "Atualizar Dados (Fundamentus)" conectado a API /api/refresh com fallback offline.
2. Filtro institucional de Volume Financeiro (Liquidez Media 2m >= R$ 1 Milhao).
3. Filtro de Tempestividade Contabil (Balanco do Ultimo Trimestre 2T26).
4. Matriz Munger 2x2 e Tabela Analitica com colunas de Volume e Ultimo Balanco.
"""

import json
import os

CACHE_FILE = "cache/standalone_data.json"
OUTPUT_HTML = "index.html"
ARTIFACT_HTML = r"C:\Users\dougl\.gemini\antigravity\brain\19bf6b03-9073-46f6-9498-57b18f1f9a41\munger_terminal.html"

with open(CACHE_FILE, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

json_data_str = json.dumps(raw_data, ensure_ascii=False)

html_template = f"""<!DOCTYPE html>
<html lang="pt-BR" class="light">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Moat Terminal: Análise Fundamentalista de Ações B3, Valuation e Moat Score</title>
  <meta name="description" content="Terminal institucional de inteligência fundamentalista e vantagens competitivas (Economic Moats) na B3. Matriz 2x2 Valor vs Qualidade, Preço Justo Graham, ROIC e triagem completa de ações.">
  <meta name="keywords" content="análise fundamentalista, ações B3, valuation, Graham, Bazin, ROIC, ROE, Economic Moats, fosso econômico, Ibovespa, dividend yield, múltiplos de mercado, terminal de investimentos">
  <meta name="author" content="MOAT TERMINAL">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://moatterminal.com.br/">
  <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
  <meta http-equiv="Pragma" content="no-cache">
  <meta http-equiv="Expires" content="0">

  <!-- Open Graph / Facebook / WhatsApp / LinkedIn -->
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://moatterminal.com.br/">
  <meta property="og:title" content="Moat Terminal: Análise Fundamentalista de Ações B3, Valuation e Moat Score">
  <meta property="og:description" content="Terminal institucional de inteligência fundamentalista e análise de vantagens competitivas (Economic Moats) na B3. Matriz 2x2, Preço Justo Graham e múltiplos auditados CVM.">
  <meta property="og:image" content="https://moatterminal.com.br/assets/og-image.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:site_name" content="MOAT TERMINAL">
  <meta property="og:locale" content="pt_BR">

  <!-- Twitter / X Cards -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:url" content="https://moatterminal.com.br/">
  <meta name="twitter:title" content="Moat Terminal: Análise Fundamentalista de Ações B3, Valuation e Moat Score">
  <meta name="twitter:description" content="Terminal de análise de ações da B3 focado em vantagens competitivas duradouras (Economic Moats) e alocação prudente de capital.">
  <meta name="twitter:image" content="https://moatterminal.com.br/assets/og-image.png">

  <!-- Schema.org JSON-LD Structured Data for Google Rich Results -->
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@graph": [
      {{
        "@type": "WebSite",
        "@id": "https://moatterminal.com.br/#website",
        "url": "https://moatterminal.com.br/",
        "name": "MOAT TERMINAL",
        "description": "Terminal institucional de inteligência fundamentalista e vantagens competitivas (Economic Moats) da B3",
        "inLanguage": "pt-BR",
        "publisher": {{
          "@type": "Organization",
          "name": "MOAT TERMINAL",
          "url": "https://moatterminal.com.br/"
        }},
        "potentialAction": {{
          "@type": "SearchAction",
          "target": "https://moatterminal.com.br/empresa.html?ticker={{search_term_string}}",
          "query-input": "required name=search_term_string"
        }}
      }},
      {{
        "@type": "SoftwareApplication",
        "name": "MOAT TERMINAL",
        "applicationCategory": "FinanceApplication",
        "operatingSystem": "Web",
        "url": "https://moatterminal.com.br/",
        "offers": {{
          "@type": "Offer",
          "price": "0",
          "priceCurrency": "BRL"
        }}
      }}
    ]
  }}
  </script>

  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32' fill='none'%3E%3Ccircle cx='16' cy='16' r='14' stroke='%2300A887' stroke-width='1.5'/%3E%3Cpath d='M16 4.6 L18.4 8.2 L22.4 7.6 L25.8 10.4 L24.2 14.4 L26.4 16 L24.2 17.6 L25.8 21.6 L22.4 24.4 L18.4 23.8 L16 27.4 L13.6 23.8 L9.6 24.4 L6.2 21.6 L7.8 17.6 L5.6 16 L7.8 14.4 L6.2 10.4 L9.6 7.6 L13.6 8.2 Z' stroke='%2300A887' stroke-width='1.5' fill='rgba(0,168,135,0.2)'/%3E%3Cpolygon points='16,10.6 19.6,16 16,21.4 12.4,16' fill='%2300A887'/%3E%3Cpolygon points='16,12.2 18.2,16 16,19.8 13.8,16' fill='%23FFFFFF'/%3E%3C/svg%3E">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;0,6..72,700;1,6..72,400&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">

  <!-- GOOGLE ADSENSE -->
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8661500874049196" crossorigin="anonymous"></script>

  <!-- Google Analytics 4 (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-QJPB4NM5PW"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());

    gtag('config', 'G-QJPB4NM5PW');
  </script>

  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {{
      darkMode: 'class',
      theme: {{
        extend: {{
          fontFamily: {{
            serif: ['Newsreader', 'Georgia', 'serif'],
            sans: ['Plus Jakarta Sans', 'Inter', 'sans-serif'],
            mono: ['JetBrains Mono', 'monospace'],
          }},
          colors: {{
            bcgForest: '#004B49',
            bcgDeep: '#003836',
            bcgMint: '#00A887',
            bcgLightMint: '#E6F4F1',
            bcgWarmBg: '#FBFBF9',
            bcgCard: '#FFFFFF',
            bcgBorder: '#E7E7E2',
            bcgMuted: '#5A6A68',
            bcgDark: '#111827',
          }}
        }}
      }}
    }}
  </script>
  <style>
    body {{
      background-color: #FBFBF9;
      background-image: 
        radial-gradient(circle at 10% 15%, rgba(0, 75, 73, 0.025) 0%, transparent 45%),
        radial-gradient(circle at 90% 80%, rgba(0, 168, 135, 0.025) 0%, transparent 45%);
      background-attachment: fixed;
      color: #1A202C;
      font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    }}
    .font-editorial {{
      font-family: 'Newsreader', Georgia, serif;
    }}
    .glass-panel {{
      background: #FFFFFF;
      border: 1px solid #E7E7E2;
      box-shadow: 0 4px 20px -2px rgba(0, 56, 54, 0.03);
    }}
    .glass-card {{
      background: #FFFFFF;
      border: 1px solid #E7E7E2;
      box-shadow: 0 1px 3px 0 rgba(0, 56, 54, 0.03);
      transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    }}
    .glass-card:hover {{
      background: #FFFFFF;
      border-color: #BCE5DC;
      box-shadow: 0 12px 28px -5px rgba(0, 56, 54, 0.07);
      transform: translateY(-1px);
    }}
    .glass-pill {{
      background: #F4F4F0;
      border: 1px solid #E7E7E2;
      color: #334155;
    }}
    .glass-pill:hover {{
      background: #EAEAE4;
      color: #0F172A;
    }}
    .mono-num, .font-mono, [data-num], table td, .tabular-nums {{
      font-family: 'JetBrains Mono', monospace;
      font-variant-numeric: tabular-nums lining-nums;
      font-feature-settings: "tnum" 1, "lnum" 1;
    }}
    ::-webkit-scrollbar {{
      width: 6px;
      height: 6px;
    }}
    ::-webkit-scrollbar-track {{
      background: #F8FAFC;
    }}
    ::-webkit-scrollbar-thumb {{
      background: #CBD5E1;
      border-radius: 9999px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
      background: #94A3B8;
    }}
    .sidebar-nav-btn {{
      color: #475569;
      border: 1px solid transparent;
      border-radius: 0.875rem;
      transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    }}
    .sidebar-nav-btn:hover {{
      color: #0F172A;
      background: #F1F5F9;
      border-color: #E2E8F0;
    }}
    .sidebar-nav-btn.active {{
      background: #004B49;
      color: #FFFFFF;
      border: 1px solid #004B49;
      font-weight: 700;
      box-shadow: 0 2px 8px rgba(0, 75, 73, 0.25);
    }}
    .tab-btn {{
      border-radius: 9999px;
      transition: all 0.2s ease;
      color: #64748B;
    }}
    .tab-btn.active {{
      background: #004B49;
      color: #FFFFFF;
      border: 1px solid #004B49;
      font-weight: 700;
    }}
    .filter-btn {{
      border-radius: 9999px;
      transition: all 0.2s ease;
      color: #475569;
    }}
    .filter-btn.active {{
      background: #004B49;
      border-color: #004B49;
      color: #FFFFFF;
      box-shadow: 0 2px 8px rgba(0, 75, 73, 0.25);
      font-weight: 700;
    }}
    .drawer-backdrop {{
      background-color: rgba(15, 23, 42, 0.45);
      backdrop-filter: blur(4px);
    }}
    .dot-pulse {{
      box-shadow: 0 0 10px rgba(16, 185, 129, 0.6);
    }}
    @keyframes spin-slow {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    .spin-active {{
      animation: spin-slow 1s linear infinite;
    }}

    .topbar-nav-btn {{
      color: #475569;
      border: 1px solid transparent;
      transition: all 0.15s ease;
      cursor: pointer;
    }}
    .topbar-nav-btn:hover {{
      color: #0F172A;
      background-color: rgba(0, 0, 0, 0.05);
    }}
    .topbar-nav-btn.active {{
      background-color: #004B49;
      color: #FFFFFF;
      border-color: #004B49;
      box-shadow: 0 1px 3px rgba(0, 75, 73, 0.25);
      font-weight: 600;
    }}
    .info-badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 14px;
      height: 14px;
      border-radius: 9999px;
      font-size: 10px;
      font-weight: 700;
      color: #64748B;
      background-color: #F1F5F9;
      border: 1px solid #CBD5E1;
      cursor: help;
      transition: all 0.15s ease;
      vertical-align: middle;
      margin-left: 3px;
      user-select: none;
    }}
    .info-badge:hover {{
      color: #0F172A;
      background-color: #E2E8F0;
      border-color: #94A3B8;
      transform: scale(1.15);
    }}
    .no-scrollbar::-webkit-scrollbar {{
      display: none;
    }}
    .no-scrollbar {{
      -ms-overflow-style: none;
      scrollbar-width: none;
      -webkit-overflow-scrolling: touch;
    }}
  </style>
</head>
<body class="h-screen text-[#1A202C] bg-[#FBFBF9] flex flex-col overflow-hidden font-sans antialiased selection:bg-[#00A887]/20 selection:text-[#003836]">

  <!-- GLOBAL INTERACTIVE EDUCATIONAL TOOLTIP (BALÃOZINHO INSTITUCIONAL) -->
  <div id="globalTooltip" class="fixed hidden z-[999999] max-w-xs sm:max-w-sm bg-slate-900 text-white p-3.5 rounded-2xl shadow-2xl border border-slate-700 pointer-events-none transition-opacity duration-150 text-xs font-sans">
    <div class="font-bold text-emerald-400 font-mono text-xs flex items-center gap-1.5 border-b border-slate-700/80 pb-1.5 mb-1.5" id="gtTitle"></div>
    <div class="text-slate-200 text-[11.5px] leading-relaxed font-sans" id="gtDesc"></div>
    <div class="text-slate-400 text-[10px] font-mono mt-2 pt-1.5 border-t border-slate-800 flex items-center justify-between" id="gtFoot"></div>
  </div>

  <!-- TOPBAR INSTITUCIONAL FULL-WIDTH (OPÇÃO 1: EXECUTIVE LIGHT RESPONSIVA MOBILE + DESKTOP) -->
  <header class="bg-white/95 backdrop-blur-md border-b border-[#E7E7E2] text-slate-900 z-40 flex-shrink-0 shadow-xs">
    
    <!-- Linha 1: Brand Institucional + Busca + Status + Guia (sem overflow para nunca cortar dropdowns) -->
    <div class="px-3 sm:px-6 h-14 sm:h-[68px] flex items-center justify-between gap-2 sm:gap-4 relative">
      
      <!-- Esquerda: Brand Institucional & Status Moat (Emblema Cidadela de Vauban 1A) -->
      <div onclick="goToHome()" class="flex items-center gap-2 sm:gap-3 cursor-pointer group select-none transition flex-shrink-0" title="Ir para o Panorama Geral (Home)">
        <div class="w-8 h-8 sm:w-10 sm:h-10 rounded-xl bg-[#003836] border border-[#004B49] flex items-center justify-center text-white shadow-xs flex-shrink-0 group-hover:scale-105 transition-all" title="Moat Terminal • Vantagens Competitivas B3">
          <svg class="w-5 h-5 sm:w-6 sm:h-6 text-[#00A887]" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="16" cy="16" r="14.2" stroke="currentColor" stroke-width="1.2" opacity="0.65" />
            <circle cx="16" cy="16" r="12.6" stroke="currentColor" stroke-width="0.75" stroke-dasharray="1.5 1.5" opacity="0.4" />
            <path d="M16 4.6 L18.4 8.2 L22.4 7.6 L25.8 10.4 L24.2 14.4 L26.4 16 L24.2 17.6 L25.8 21.6 L22.4 24.4 L18.4 23.8 L16 27.4 L13.6 23.8 L9.6 24.4 L6.2 21.6 L7.8 17.6 L5.6 16 L7.8 14.4 L6.2 10.4 L9.6 7.6 L13.6 8.2 Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" fill="rgba(0, 168, 135, 0.12)" />
            <circle cx="16" cy="16" r="6.6" stroke="currentColor" stroke-width="1.1" opacity="0.85" />
            <polygon points="16,10.6 19.6,16 16,21.4 12.4,16" fill="currentColor" />
            <polygon points="16,12.2 18.2,16 16,19.8 13.8,16" fill="#FFFFFF" opacity="0.95" />
          </svg>
        </div>
        <div class="flex flex-col">
          <div class="flex items-center gap-1.5 sm:gap-2">
            <span class="font-bold text-slate-900 text-xs sm:text-base tracking-[0.10em] sm:tracking-[0.14em] font-['Cinzel',serif] leading-none group-hover:text-[#004B49] transition-colors whitespace-nowrap">MOAT TERMINAL</span>
            <span class="px-1 py-0.2 sm:px-1.5 sm:py-0.5 text-[7.5px] sm:text-[8px] bg-[#E6F4F1] text-[#004B49] border border-[#BCE5DC] font-bold font-mono rounded tracking-wider flex-shrink-0">STRATEGY</span>
          </div>
          <div class="flex items-center gap-1.5 text-[9.5px] sm:text-[10px] text-slate-500 font-sans mt-0.5">
            <span class="font-medium hidden sm:inline text-slate-600">Economic Moats &amp; Capital Allocation</span>
            <span class="text-slate-300 hidden sm:inline">•</span>
            <span class="text-emerald-700 font-mono font-semibold flex items-center gap-1 whitespace-nowrap">
              <span class="w-1.5 h-1.5 rounded-full bg-[#00A887] animate-pulse"></span> <span id="topbar-quarter-badge">CVM Auditado</span>
            </span>
          </div>
        </div>
      </div>

      <!-- Centro no Desktop: Segmented Navigation Pills (Oculto no mobile, onde fica na Linha 2) -->
      <nav class="hidden md:flex items-center bg-[#F4F4F0] p-1 rounded-xl border border-[#E7E7E2] gap-1 font-sans text-xs flex-shrink-0">
        <button id="nav-home" onclick="switchWorkspace('home')" class="topbar-nav-btn active flex items-center gap-1.5 px-3 sm:px-3.5 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer flex-shrink-0">
          <svg class="w-3.5 h-3.5 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/></svg>
          <span class="hidden lg:inline">Panorama Geral</span>
          <span class="lg:hidden">Home</span>
        </button>
        <button id="nav-matrix" onclick="switchWorkspace('matrix')" class="topbar-nav-btn flex items-center gap-1.5 px-3 sm:px-3.5 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer flex-shrink-0">
          <svg class="w-3.5 h-3.5 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 4v16h16M4 12h16M12 4v16"/></svg>
          <span class="hidden lg:inline">Matriz Estratégica 2x2</span>
          <span class="lg:hidden">Matriz</span>
        </button>
        <button id="nav-table" onclick="switchWorkspace('table')" class="topbar-nav-btn flex items-center gap-1.5 px-3 sm:px-3.5 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer flex-shrink-0">
          <svg class="w-3.5 h-3.5 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-4.35-4.35"/></svg>
          <span>Scanner</span>
          <span class="text-[10px] text-slate-700 font-mono bg-white px-1.5 py-0.2 rounded font-bold border border-slate-200 hidden md:inline-block" id="sidebarUniverseCount">--</span>
        </button>
        <a href="/acoes/" class="topbar-nav-btn flex items-center gap-1.5 px-3 sm:px-3.5 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer flex-shrink-0" title="Diretório Completo de Empresas B3">
          <svg class="w-3.5 h-3.5 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/></svg>
          <span>Empresas</span>
        </a>
      </nav>

      <!-- Direita: Busca Universal, Status de Atualização & Guia (Flex-shrink-0) -->
      <div class="flex items-center gap-1.5 sm:gap-2.5 flex-shrink-0">
        
        <!-- Input de Busca Universal -->
        <div class="relative" id="searchWrapper">
          <div class="relative flex items-center">
            <span class="absolute left-2.5 text-slate-400 pointer-events-none">
              <svg class="w-3.5 h-3.5 stroke-[2]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-4.35-4.35"/></svg>
            </span>
            <input type="text" id="searchInput" 
                   oninput="handleSearchInput(this.value)" 
                   onkeydown="handleSearchKeydown(event)" 
                   onfocus="handleSearchFocus()" 
                   placeholder="Buscar ativo ou empresa... (Ctrl+K)" 
                   autocomplete="off"
                   class="w-24 xs:w-28 sm:w-44 md:w-56 bg-[#F4F4F0] border border-[#E7E7E2] rounded-xl pl-8 pr-2 sm:pr-14 py-1 sm:py-1.5 text-xs text-slate-900 placeholder-slate-400 focus:outline-none focus:bg-white focus:border-[#004B49] focus:ring-1 focus:ring-[#004B49]/20 font-sans transition shadow-xs">
            <kbd class="hidden sm:inline-flex items-center gap-0.5 absolute right-2 text-[10px] font-mono text-slate-400 bg-white border border-[#E7E7E2] px-1.5 py-0.5 rounded shadow-3xs pointer-events-none select-none"><span>Ctrl</span><span>K</span></kbd>
          </div>

          <!-- Dropdown de Sugestões em Tempo Real (Fixo no mobile para ocupar a tela com perfeição, absoluto ancorado no desktop) -->
          <div id="searchDropdown" class="hidden fixed left-3 right-3 top-16 sm:absolute sm:top-full sm:left-auto sm:right-0 sm:w-96 sm:mt-1.5 bg-white border border-slate-200/90 rounded-2xl shadow-2xl z-[999999] max-h-96 overflow-y-auto overflow-x-hidden divide-y divide-slate-100 font-sans text-slate-800">
            <!-- Injetado dinamicamente via JS -->
          </div>
        </div>

        <!-- Elementos ocultos para manter compatibilidade JS sem poluir a barra -->
        <span id="topSelectedTickerBadge" class="hidden">--</span>
        <span id="displayedCount" class="hidden">--</span>
        <span id="totalUniverseCount" class="hidden">--</span>

        <!-- Selo 'Atualizado' com Balãozinho de Data e Hora no Hover/Touch -->
        <div class="relative group cursor-pointer flex-shrink-0" id="lastUpdateBadgeWrapper" onclick="const p=this.querySelector('.update-tooltip-popup'); if(p) p.classList.toggle('!block');">
          <div class="flex items-center gap-1 sm:gap-1.5 px-2 sm:px-3 py-1 sm:py-1.5 rounded-xl bg-[#E6F4F1] hover:bg-[#DCF0EC] border border-[#BCE5DC] text-[#004B49] font-sans text-xs font-semibold shadow-xs transition select-none">
            <span class="w-1.5 h-1.5 sm:w-2 sm:h-2 rounded-full bg-[#00A887] animate-pulse flex-shrink-0"></span>
            <span class="text-[10.5px] sm:text-xs whitespace-nowrap">Atualizado</span>
          </div>

          <!-- Balãozinho Suspenso no Hover (Data e Hora) -->
          <div class="update-tooltip-popup absolute right-0 top-full mt-2 hidden group-hover:block z-[999999] w-64 p-3 bg-slate-900 text-white rounded-xl shadow-2xl border border-slate-700 text-xs font-sans transition-all duration-200">
            <div class="font-mono font-bold text-emerald-400 text-[11.5px] flex items-center gap-1.5 border-b border-slate-700/80 pb-1.5 mb-1.5">
              <svg class="w-3.5 h-3.5 stroke-[2]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
              <span>Última Atualização dos Dados</span>
            </div>
            <div class="text-slate-200 text-[11px] space-y-1">
              <div class="font-mono font-bold text-white text-xs" id="badgeUpdateDateTime">--/--/---- às 07:20</div>
              <p class="text-slate-400 leading-tight text-[10.5px]">
                Rotina processada 4x ao dia na nuvem (07:20, 13:20, 19:20 e 22:30 BRT).
              </p>
            </div>
            <div class="mt-2 pt-1.5 border-t border-slate-800 text-[9.5px] font-mono text-slate-400 flex items-center justify-between">
              <span>Base CVM Vigente (2T/3T)</span>
              <span class="text-emerald-400 font-bold">Liquidez &gt; R$ 1M</span>
            </div>
          </div>
        </div>

        <!-- Botão Guia & Isenção -->
        <button onclick="openWelcomeGuide()" class="px-2 sm:px-3 py-1 sm:py-1.5 bg-white hover:bg-slate-50 border border-[#E7E7E2] text-slate-700 hover:text-slate-900 font-medium rounded-xl text-xs font-sans cursor-pointer transition flex items-center gap-1 shadow-xs flex-shrink-0" title="Apresentação do Terminal, Guia e Termo de Responsabilidade CVM">
          <svg class="w-3.5 h-3.5 text-[#004B49] stroke-[2]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path stroke-linecap="round" stroke-linejoin="round" d="M12 16v-4m0-4h.01"/></svg>
          <span class="hidden sm:inline">Guia</span>
        </button>

      </div>
    </div>

    <!-- Linha 2 Mobile: Navegação Touch com Scroll Lateral Fluido (visível apenas em telas < md) -->
    <div class="md:hidden border-t border-[#E7E7E2] bg-[#FBFBF9] px-2.5 py-1.5 flex items-center gap-1.5 overflow-x-auto no-scrollbar touch-pan-x select-none">
      <button id="nav-home-m" onclick="switchWorkspace('home')" class="topbar-nav-btn active flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer flex-shrink-0 whitespace-nowrap">
        <svg class="w-3.5 h-3.5 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/></svg>
        <span>Panorama Geral</span>
      </button>
      <button id="nav-matrix-m" onclick="switchWorkspace('matrix')" class="topbar-nav-btn flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer flex-shrink-0 whitespace-nowrap">
        <svg class="w-3.5 h-3.5 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 4v16h16M4 12h16M12 4v16"/></svg>
        <span>Matriz Estratégica 2x2</span>
      </button>
      <button id="nav-table-m" onclick="switchWorkspace('table')" class="topbar-nav-btn flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer flex-shrink-0 whitespace-nowrap">
        <svg class="w-3.5 h-3.5 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-4.35-4.35"/></svg>
        <span>Scanner</span>
        <span class="text-[10px] text-slate-700 font-mono bg-white px-1.5 py-0.2 rounded font-bold border border-slate-200" id="sidebarUniverseCountMobile">200</span>
      </button>
      <a href="/acoes/" class="topbar-nav-btn flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition cursor-pointer flex-shrink-0 whitespace-nowrap">
        <svg class="w-3.5 h-3.5 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/></svg>
        <span>Empresas</span>
      </a>
    </div>

  </header>

  <!-- PAINEL PRINCIPAL FULL-WIDTH COM SCROLL NATURAL -->
  <div class="flex-1 flex flex-col min-w-0 overflow-hidden">

    <!-- BANNER DE STATUS / TOAST DE ATUALIZAÇÃO -->
    <div id="statusToast" class="hidden mx-6 mt-3 p-2.5 rounded-lg border text-xs font-mono flex items-center justify-between transition-all flex-shrink-0">
      <div class="flex items-center gap-2" id="statusToastContent"></div>
      <button onclick="hideToast()" class="text-slate-400 hover:text-slate-900 text-xs">✕</button>
    </div>

    <!-- CANVAS DOS WORKSPACES COM SCROLL NATURAL E ESPAÇOSO -->
    <main class="flex-1 min-h-0 relative overflow-y-auto p-4 sm:p-6 bg-[#FBFBF9]" id="workspaceContainer">

      <!-- WORKSPACE 0: 🏠 HOME (PANORAMA GERAL EXECUTIVO • BCG EDITORIAL DESIGN) -->
      <section id="view-home" class="w-full rounded-3xl flex flex-col space-y-8 max-w-7xl mx-auto">
        
        <!-- 1. BCG HERO EDITORIAL BRIEFING -->
        <div class="p-8 sm:p-12 rounded-3xl bg-white border border-[#E7E7E2] shadow-sm relative overflow-hidden flex-shrink-0">
          <div class="absolute -top-24 -right-24 w-96 h-96 bg-[#00A887]/8 rounded-full blur-3xl pointer-events-none"></div>
          <div class="absolute bottom-0 right-1/4 w-64 h-64 bg-[#003836]/5 rounded-full blur-2xl pointer-events-none"></div>
          
          <div class="relative z-10 max-w-4xl space-y-5">
            <div class="inline-flex items-center gap-2.5 px-3.5 py-1 rounded-full bg-[#E6F4F1] border border-[#BCE5DC] text-[#004B49] text-xs font-mono font-bold tracking-wider uppercase">
              <span class="w-2 h-2 rounded-full bg-[#00A887] animate-pulse"></span>
              <span id="heroQuarterBadge">Inteligência Estratégica B3 • CVM Auditado</span>
            </div>
            
            <h1 class="text-3xl sm:text-5xl lg:text-6xl font-editorial font-bold text-slate-950 tracking-tight leading-[1.12]">
              Onde o fosso competitivo encontra a disciplina de valor.
            </h1>
            
            <p class="text-sm sm:text-lg text-slate-600 font-sans leading-relaxed max-w-3xl pt-1">
              Terminal de alta convicção analítica inspirado em <b>Charlie Munger e Benjamin Graham</b>. Triagem fundamentalista de <b>ações que possuem mais de R$ 1 milhão de liquidez diária</b> com foco em vantagens competitivas duráveis (<i>Economic Moats</i>), retorno sobre capital (<i>ROIC &amp; ROE</i>) e prêmio real sobre o custo soberano.
            </p>

            <!-- Ações Executivas Diretas -->
            <div class="flex flex-wrap items-center gap-3.5 pt-3">
              <button type="button" onclick="switchWorkspace('table')" class="inline-flex items-center gap-2.5 px-6 py-3 rounded-xl bg-[#003836] hover:bg-[#004B49] text-white font-mono text-xs font-bold shadow-md transition-all cursor-pointer hover:shadow-lg hover:-translate-y-0.5">
                <span>Explorar Scanner B3</span>
                <span class="text-emerald-300">➜</span>
              </button>
              <button type="button" onclick="switchWorkspace('matrix')" class="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-[#F4F4F0] hover:bg-[#EAEAE4] border border-[#E7E7E2] text-slate-800 font-mono text-xs font-semibold transition cursor-pointer">
                <span>Matriz Estratégica 2x2</span>
                <span class="text-slate-500">📊</span>
              </button>
              <button type="button" onclick="setFilterAndGoTable('IBOV')" class="inline-flex items-center gap-2 px-4 py-3 rounded-xl bg-white hover:bg-[#F4F4F0] border border-[#E7E7E2] text-slate-700 font-mono text-xs font-medium transition cursor-pointer">
                <span>🇧🇷 Carteira Ibovespa (76)</span>
              </button>
              <button type="button" onclick="openWelcomeGuide()" class="inline-flex items-center gap-2 px-3.5 py-3 rounded-xl text-slate-500 hover:text-slate-800 text-xs font-mono transition cursor-pointer underline underline-offset-4">
                <span>Guia Regulatório CVM 20/2021</span>
              </button>
            </div>
          </div>
        </div>

        <!-- 2. TRÊS PILARES MACRO (ESCALA EDITORIAL BCG) -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-5 flex-shrink-0">
          
          <!-- Pilar 1: Sovereign Benchmark -->
          <div class="glass-card rounded-3xl p-7 border border-[#E7E7E2] flex flex-col justify-between hover:border-[#00A887] transition-all bg-white group">
            <div class="space-y-3">
              <div class="flex items-center justify-between text-xs font-sans">
                <span class="text-slate-400 uppercase tracking-widest text-[10.5px] font-bold">Régua Soberana Livre de Risco</span>
                <span class="px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-800 text-[10px] font-bold font-sans">NTN-B 2035</span>
              </div>
              <div class="text-4xl font-mono font-bold text-[#003836] tracking-tight group-hover:text-[#00A887] transition-colors">IPCA + 6,50%</div>
              <p class="text-xs text-slate-600 leading-relaxed font-sans pt-1">
                O custo de oportunidade soberano do Brasil. Qualquer investimento na bolsa precisa entregar retorno operacional excedente para justificar o prêmio de risco do equity.
              </p>
            </div>
            <div class="pt-5 mt-5 border-t border-[#F2F2ED] flex items-center justify-between text-xs font-sans text-slate-500">
              <span class="text-[11px]">Benchmark Soberano</span>
              <span class="text-[#004B49] font-bold flex items-center gap-1">
                <span>Taxa Real</span> <span class="text-xs">🛡️</span>
              </span>
            </div>
          </div>

          <!-- Pilar 2: Market Multiple -->
          <div class="glass-card rounded-3xl p-7 border border-[#E7E7E2] flex flex-col justify-between hover:border-[#00A887] transition-all bg-white group">
            <div class="space-y-3">
              <div class="flex items-center justify-between text-xs font-mono">
                <span class="text-slate-400 uppercase tracking-widest text-[10.5px] font-bold">Valuation Consolidado B3</span>
                <span class="px-2.5 py-0.5 rounded-full bg-amber-50 text-amber-900 border border-amber-200 text-[10px] font-bold font-sans" id="home-stat-pl-tag">Barato</span>
              </div>
              <div class="text-4xl font-mono font-bold text-slate-900 tracking-tight" id="home-stat-pl">9,1x P/L</div>
              <p class="text-xs text-slate-600 leading-relaxed font-sans pt-1">
                Múltiplo mediano Preço/Lucro LTM do universo monitorado. Sinaliza dispersão favorável de múltiplos com desconto em relação à média decenal da B3.
              </p>
            </div>
            <div class="pt-5 mt-5 border-t border-[#F2F2ED] flex items-center justify-between text-xs font-sans text-slate-500">
              <span class="text-[11px]">Preço / Lucro Mediano</span>
              <span class="text-amber-800 font-bold flex items-center gap-1">
                <span>Desconto Histórico</span> <span class="text-xs">📉</span>
              </span>
            </div>
          </div>

          <!-- Pilar 3: Return on Capital -->
          <div class="glass-card rounded-3xl p-7 border border-[#E7E7E2] flex flex-col justify-between hover:border-[#00A887] transition-all bg-white group">
            <div class="space-y-3">
              <div class="flex items-center justify-between text-xs font-mono">
                <span class="text-slate-400 uppercase tracking-widest text-[10.5px] font-bold">Eficiência &amp; Retorno do Capital</span>
                <span class="px-2.5 py-0.5 rounded-full bg-[#E6F4F1] text-[#004B49] border border-[#BCE5DC] text-[10px] font-bold font-sans" id="home-stat-spread-tag">Prêmio Positivo</span>
              </div>
              <div class="text-4xl font-mono font-bold text-[#00A887] tracking-tight" id="home-stat-roic">10,2% ROIC</div>
              <p class="text-xs text-slate-600 leading-relaxed font-sans pt-1">
                Retorno médio gerado pelo capital empregado. Ativos classificados como Tier 1 (Wide Moat) operam com ROIC acima de 18% a.a., ampliando a barreira contra concorrentes.
              </p>
            </div>
            <div class="pt-5 mt-5 border-t border-[#F2F2ED] flex items-center justify-between text-xs font-sans text-slate-500">
              <span class="text-[11px]">Spread Médio vs NTN-B</span>
              <span class="text-[#004B49] font-bold flex items-center gap-1">
                <span id="home-stat-spread">+4,1%</span> <span class="text-xs">🏰</span>
              </span>
            </div>
          </div>

        </div>

        <!-- 3. DESTAQUES ESTRATÉGICOS (BRIEFINGS EXECUTIVOS TIER 1 & BAZIN) -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 flex-shrink-0">
          
          <!-- Card 1: Wide Moat Tier 1 -->
          <div class="glass-card rounded-3xl flex flex-col overflow-hidden border border-[#E7E7E2] shadow-xs bg-white p-6 sm:p-7 space-y-4">
            <div class="border-b border-[#F2F2ED] pb-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div class="space-y-1">
                <span class="text-[10.5px] font-sans font-bold tracking-widest uppercase text-amber-900 bg-amber-50 border border-amber-200 px-3 py-1 rounded-full inline-block">
                  ALTA CONVICÇÃO • TIER 1
                </span>
                <h3 class="text-xl sm:text-2xl font-editorial font-bold text-slate-900 pt-1">
                  Empresas com Fosso Econômico (Wide Moat)
                </h3>
                <p class="text-xs text-slate-600 font-sans leading-relaxed">
                  Negócios líderes com barreiras competitivas duradouras, precificação resiliente e alto retorno sobre o capital.
                </p>
              </div>
              <button onclick="setFilterAndGoTable('CAT_TIER1')" class="text-xs font-sans font-bold text-[#004B49] hover:text-[#00A887] transition cursor-pointer flex items-center gap-1 self-start sm:self-center flex-shrink-0">
                <span>Ver Todos</span> <span>➜</span>
              </button>
            </div>
            <div class="space-y-2.5 font-mono text-xs pt-1" id="home-list-munger">
              <!-- Renderizado via JS -->
            </div>
          </div>

          <!-- Card 2: Vacas Leiteiras Bazin -->
          <div class="glass-card rounded-3xl flex flex-col overflow-hidden border border-[#E7E7E2] shadow-xs bg-white p-6 sm:p-7 space-y-4">
            <div class="border-b border-[#F2F2ED] pb-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div class="space-y-1">
                <span class="text-[10.5px] font-sans font-bold tracking-widest uppercase text-[#004B49] bg-[#E6F4F1] border border-[#BCE5DC] px-3 py-1 rounded-full inline-block">
                  FLUXO DE CAIXA • BAZIN
                </span>
                <h3 class="text-xl sm:text-2xl font-editorial font-bold text-slate-900 pt-1">
                  Dividendos Sustentáveis (&gt; 6% a.a.)
                </h3>
                <p class="text-xs text-slate-600 font-sans leading-relaxed">
                  Companhias maduras e geradoras de caixa com histórico de proventos regulares protegidos por balanços sólidos.
                </p>
              </div>
              <button onclick="setFilterAndGoTable('CAT_DIVIDENDS')" class="text-xs font-sans font-bold text-[#004B49] hover:text-[#00A887] transition cursor-pointer flex items-center gap-1 self-start sm:self-center flex-shrink-0">
                <span>Ver Todos</span> <span>➜</span>
              </button>
            </div>
            <div class="space-y-2.5 font-mono text-xs pt-1" id="home-list-dividends">
              <!-- Renderizado via JS -->
            </div>
          </div>

        </div>

        <!-- 3. Momentos Contábeis 2T26 & Solvência Munger -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 flex-shrink-0">
          
          <!-- Lucro Acelerando (Expansão) -->
          <div class="glass-card rounded-2xl flex flex-col overflow-hidden border border-slate-200/90 shadow-2xs bg-white">
            <div class="p-3 border-b border-slate-100 flex items-center justify-between">
              <div class="flex items-center gap-1.5 min-w-0">
                <span class="text-teal-600 flex items-center"><svg class="w-4 h-4 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg></span>
                <span class="text-xs font-sans font-bold text-slate-900 truncate">Lucro Acelerando (Expansão)</span>
                <span class="text-[10px] font-mono text-teal-700 font-bold" id="cnt-cat-accel">(--)</span>
              </div>
              <button onclick="setFilterAndGoTable('CAT_EXPANSION')" class="text-[10.5px] font-sans font-bold text-teal-700 hover:text-teal-900 transition cursor-pointer flex-shrink-0" title="Ver todas as empresas com lucro acelerando">
                Ver todos ➜
              </button>
            </div>
            <div class="p-2.5 flex-1 space-y-1.5 font-mono text-xs" id="home-list-accelerating"></div>
          </div>

          <!-- Lucro em Retração (Desaceleração) -->
          <div class="glass-card rounded-2xl flex flex-col overflow-hidden border border-slate-200/90 shadow-2xs bg-white">
            <div class="p-3 border-b border-slate-100 flex items-center justify-between">
              <div class="flex items-center gap-1.5 min-w-0">
                <span class="text-amber-600 flex items-center"><svg class="w-4 h-4 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 9v4m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/></svg></span>
                <span class="text-xs font-sans font-bold text-slate-900 truncate">Lucro em Retração (Desaceleração)</span>
                <span class="text-[10px] font-mono text-amber-700 font-bold" id="cnt-cat-decel">(--)</span>
              </div>
              <button onclick="setFilterAndGoTable('CAT_DECELERATION')" class="text-[10.5px] font-sans font-bold text-amber-700 hover:text-amber-900 transition cursor-pointer flex-shrink-0" title="Ver todas as empresas com lucro em desaceleração">
                Ver todos ➜
              </button>
            </div>
            <div class="p-2.5 flex-1 space-y-1.5 font-mono text-xs" id="home-list-decelerating"></div>
          </div>

          <!-- Balanço Forte (Caixa Líquido) -->
          <div class="glass-card rounded-2xl flex flex-col overflow-hidden border border-slate-200/90 shadow-2xs bg-white">
            <div class="p-3 border-b border-slate-100 flex items-center justify-between">
              <div class="flex items-center gap-1.5 min-w-0">
                <span class="text-emerald-600 flex items-center"><svg class="w-4 h-4 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg></span>
                <span class="text-xs font-sans font-bold text-slate-900 truncate">Caixa Líquido</span>
                <span class="text-[10px] font-mono text-emerald-700 font-bold" id="cnt-cat-netcash">(--)</span>
              </div>
              <button onclick="setFilterAndGoTable('CAT_NET_CASH')" class="text-[10.5px] font-sans font-bold text-emerald-700 hover:text-emerald-900 transition cursor-pointer flex-shrink-0" title="Ver todas as empresas com caixa líquido">
                Ver todos ➜
              </button>
            </div>
            <div class="p-2.5 flex-1 space-y-1.5 font-mono text-xs" id="home-list-netcash"></div>
          </div>

          <!-- Sensibilidade Selic (Dívida Alta) -->
          <div class="glass-card rounded-2xl flex flex-col overflow-hidden border border-slate-200/90 shadow-2xs bg-white">
            <div class="p-3 border-b border-slate-100 flex items-center justify-between">
              <div class="flex items-center gap-1.5 min-w-0">
                <span class="text-rose-600 flex items-center"><svg class="w-4 h-4 stroke-[1.75]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 9v4m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/></svg></span>
                <span class="text-xs font-sans font-bold text-slate-900 truncate">Alavancagem Alta (> 2.5x)</span>
                <span class="text-[10px] font-mono text-rose-700 font-bold" id="cnt-cat-highdebt">(--)</span>
              </div>
              <button onclick="setFilterAndGoTable('CAT_HIGH_DEBT')" class="text-[10.5px] font-sans font-bold text-rose-700 hover:text-rose-900 transition cursor-pointer flex-shrink-0" title="Ver todas as empresas com dívida alta">
                Ver todos ➜
              </button>
            </div>
            <div class="p-2.5 flex-1 space-y-1.5 font-mono text-xs" id="home-list-highdebt"></div>
          </div>

        </div>

        <!-- 5. Carteira Teórica Ibovespa Vigente (76 Ativos Oficiais B3) -->
        <div class="glass-card rounded-2xl p-5 border border-slate-200/90 shadow-2xs flex-shrink-0">
          <!-- Cabeçalho com Título, Badges e Botão de Ação -->
          <div class="flex flex-col md:flex-row md:items-center justify-between gap-3 mb-4 pb-3 border-b border-slate-100">
            <div>
              <div class="flex items-center gap-2">
                <span class="px-2 py-0.5 rounded-md bg-indigo-100 text-indigo-900 border border-indigo-200 text-[10px] font-sans font-bold uppercase tracking-wider">Índice Oficial B3</span>
                <span class="text-xs font-sans font-bold text-slate-900 uppercase tracking-wider flex items-center gap-1.5">
                  CARTEIRA TEÓRICA IBOVESPA VIGENTE (SET-DEZ/2026)
                </span>
              </div>
              <p class="text-xs text-slate-500 font-sans mt-0.5">
                Os 76 ativos com maior representatividade e liquidez do mercado brasileiro. Selecione um filtro ou ativo abaixo:
              </p>
            </div>
            <div class="flex items-center gap-2">
              <button onclick="setFilterAndGoTable('IBOV')" class="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-xs font-mono font-bold transition shadow-xs cursor-pointer group" title="Filtrar os 76 componentes do Ibovespa no Scanner">
                <svg class="w-3.5 h-3.5 stroke-[2] text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z"/></svg>
                <span>Filtrar 76 Ativos no Scanner B3</span>
                <span class="group-hover:translate-x-0.5 transition-transform text-slate-400">➜</span>
              </button>
            </div>
          </div>

          <!-- Micro-Dashboard de Estatísticas do Ibovespa -->
          <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5 mb-4">
            <div class="p-2.5 rounded-xl bg-slate-50/80 border border-slate-200/70">
              <div class="text-[10.5px] font-sans uppercase text-slate-500 font-semibold tracking-wider">Total de Ativos</div>
              <div class="text-lg font-bold font-mono text-slate-900" id="home-ibov-count">76 papéis</div>
              <div class="text-[10px] text-slate-500 font-sans">74 empresas listadas</div>
            </div>
            <div class="p-2.5 rounded-xl bg-slate-50/80 border border-slate-200/70">
              <div class="text-[10.5px] font-sans uppercase text-slate-500 font-semibold tracking-wider">Concentração Top 5</div>
              <div class="text-lg font-bold font-mono text-indigo-800">36,9%</div>
              <div class="text-[10px] text-slate-500 font-sans">VALE, ITUB, PETR (x2), AXIA</div>
            </div>
            <div class="p-2.5 rounded-xl bg-slate-50/80 border border-slate-200/70">
              <div class="text-[10.5px] font-sans uppercase text-slate-500 font-semibold tracking-wider">P/L Mediano Ibov</div>
              <div class="text-lg font-bold font-mono text-emerald-800" id="home-ibov-median-pl">12,1x</div>
              <div class="text-[10px] text-slate-500 font-sans">Múltiplo de lucro corrente</div>
            </div>
            <div class="p-2.5 rounded-xl bg-slate-50/80 border border-slate-200/70">
              <div class="text-[10.5px] font-sans uppercase text-slate-500 font-semibold tracking-wider">DY Médio Ponderado</div>
              <div class="text-lg font-bold font-mono text-teal-800" id="home-ibov-dy-ponderado">5,5%</div>
              <div class="text-[10px] text-slate-500 font-sans">Remuneração em proventos</div>
            </div>
          </div>

          <!-- Barra de Filtros Internos do Card e Busca -->
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 mb-3">
            <div class="flex flex-wrap items-center gap-1.5 font-sans text-xs" id="home-ibov-filter-buttons">
              <button onclick="setHomeIbovFilter('ALL')" id="hibov-flt-ALL" class="hibov-btn active px-2.5 py-1 rounded-lg border border-slate-900 bg-slate-900 text-white font-bold transition cursor-pointer">
                Todos (76)
              </button>
              <button onclick="setHomeIbovFilter('TOP15')" id="hibov-flt-TOP15" class="hibov-btn px-2.5 py-1 rounded-lg border border-slate-200 bg-white text-slate-700 font-semibold hover:border-slate-300 transition cursor-pointer">
                Top 15 Pesos (62,5%)
              </button>
              <button onclick="setHomeIbovFilter('ASSIMETRIA')" id="hibov-flt-ASSIMETRIA" class="hibov-btn px-2.5 py-1 rounded-lg border border-emerald-300 bg-emerald-50 text-emerald-900 font-semibold hover:bg-emerald-100 transition cursor-pointer">
                🟢 Múltiplos Atrativos (<span id="hibov-cnt-assimetria">14</span>)
              </button>
              <button onclick="setHomeIbovFilter('DESCONTO_MOAT')" id="hibov-flt-DESCONTO_MOAT" class="hibov-btn px-2.5 py-1 rounded-lg border border-sky-300 bg-sky-50 text-sky-900 font-semibold hover:bg-sky-100 transition cursor-pointer">
                🔵 Desconto ao Moat (<span id="hibov-cnt-desconto">10</span>)
              </button>
              <button onclick="setHomeIbovFilter('PRECO_JUSTO')" id="hibov-flt-PRECO_JUSTO" class="hibov-btn px-2.5 py-1 rounded-lg border border-amber-300 bg-amber-50 text-amber-900 font-semibold hover:bg-amber-100 transition cursor-pointer">
                🟡 Prêmio s/ Curva (<span id="hibov-cnt-precojusto">18</span>)
              </button>
              <button onclick="setHomeIbovFilter('ESTICADA')" id="hibov-flt-ESTICADA" class="hibov-btn px-2.5 py-1 rounded-lg border border-rose-300 bg-rose-50 text-rose-900 font-semibold hover:bg-rose-100 transition cursor-pointer">
                🔴 Múltiplos Exigentes (<span id="hibov-cnt-esticada">34</span>)
              </button>
            </div>
            <div class="relative w-full sm:w-48">
              <input type="text" id="homeIbovSearchInput" oninput="handleHomeIbovSearch()" placeholder="Buscar ação no Ibov..." class="w-full bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1 text-xs font-mono text-slate-800 placeholder-slate-400 focus:outline-hidden focus:border-indigo-400">
            </div>
          </div>

          <!-- Grid dos Ativos do Ibovespa -->
          <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2 max-h-[380px] overflow-y-auto pr-1" id="home-ibov-grid">
            <!-- Renderizado dinamicamente via JS -->
          </div>

          <!-- Rodapé do Card -->
          <div class="mt-3 pt-2.5 border-t border-slate-100 flex flex-col sm:flex-row items-center justify-between gap-2 text-[11px] font-mono text-slate-500">
            <span>💡 Clique em qualquer ativo para abrir o Dossiê 360° com histórico, múltiplos e indicadores contábeis.</span>
            <button onclick="setFilterAndGoTable('IBOV')" class="text-indigo-700 hover:text-indigo-900 font-bold hover:underline cursor-pointer">
              Ver todos os 76 no Scanner Fundamentalista ➜
            </button>
          </div>
        </div>

        <!-- ESPAÇO PUBLICITÁRIO / PARCERIAS ESTRATÉGICAS (GOOGLE ADSENSE / AFILIADOS CORRETORAS) -->
        <div class="p-4 rounded-xl border border-slate-200 bg-white shadow-2xs space-y-2 flex-shrink-0">
          <div class="flex items-center justify-between border-b border-slate-100 pb-1.5 text-[10px] font-mono text-slate-400 uppercase tracking-wider">
            <span class="flex items-center gap-1.5"><span class="text-amber-500">📢</span> PUBLICIDADE &amp; PARCERIAS ESTRATÉGICAS</span>
            <span class="text-slate-400 hover:text-slate-600 transition">Espaço Patrocinado</span>
          </div>
          <div id="ad-slot-home" class="min-h-[80px] w-full flex flex-col md:flex-row items-center justify-between gap-3 p-3.5 rounded-lg bg-slate-50 border border-dashed border-slate-300 text-slate-600">
            <div class="flex items-center gap-3">
              <div class="w-9 h-9 rounded-lg bg-emerald-100 text-emerald-800 flex items-center justify-center font-bold text-base flex-shrink-0">
                🏦
              </div>
              <div>
                <div class="font-bold text-xs text-slate-800 font-mono">Espaço Reservado para Google AdSense ou Corretora Parceira</div>
                <div class="text-[11px] text-slate-500">Banner responsivo pronto para receber o bloco do AdSense (728x90 / 320x50) ou campanha de parceiro afiliado (BTG, Avenue, etc.).</div>
              </div>
            </div>
            <div class="flex items-center gap-2 flex-shrink-0">
              <span class="px-2.5 py-1 rounded bg-white border border-slate-200 text-[10px] font-mono text-slate-500 font-medium">Slot: #AD-HOME-BANNER</span>
            </div>
          </div>
        </div>

        <!-- SEÇÃO EDITORIAL E METODOLÓGICA (VALOR SUBSTANCIAL E EDUCAÇÃO FINANCEIRA) -->
        <section class="bg-white border border-[#E7E7E2] rounded-2xl p-5 sm:p-7 shadow-2xs space-y-5 flex-shrink-0">
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-3">
            <div>
              <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-[#E6F4F1] text-[#004B49] border border-[#BCE5DC] text-[10.5px] font-mono font-bold uppercase">
                <span>📚 Guia Editorial &amp; Metodologia</span>
              </div>
              <h2 class="text-base sm:text-lg font-bold font-serif text-slate-900 mt-1">
                Fundamentos de Alocação de Capital e Análise de Fosso Econômico (Moats)
              </h2>
            </div>
            <a href="/sobre.html" class="inline-flex items-center gap-1 text-xs font-sans font-semibold text-[#004B49] hover:underline self-start sm:self-auto">
              <span>Ler metodologia completa</span> <span>➔</span>
            </a>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div class="p-4 rounded-xl bg-[#FBFBF9] border border-[#E7E7E2] space-y-2">
              <h3 class="font-bold text-slate-900 font-serif text-sm flex items-center gap-1.5">
                <span class="text-emerald-700">🏰</span> O que é um Economic Moat?
              </h3>
              <p class="text-slate-600 leading-relaxed font-sans">
                Inspirado em Charlie Munger e Warren Buffett, o <b>Fosso Econômico</b> é a barreira estrutural que impede que concorrentes corroam a lucratividade de uma empresa. Negócios com alto ROIC sustentado por anos possuem vantagens de escala, custos de substituição elevados ou forte poder de precificação.
              </p>
            </div>

            <div class="p-4 rounded-xl bg-[#FBFBF9] border border-[#E7E7E2] space-y-2">
              <h3 class="font-bold text-slate-900 font-serif text-sm flex items-center gap-1.5">
                <span class="text-emerald-700">⚖️</span> Valuation: Graham vs. Bazin
              </h3>
              <p class="text-slate-600 leading-relaxed font-sans">
                O modelo combina a <b>Fórmula de Benjamin Graham</b> (avaliação de patrimônio e lucro com margem de segurança) com o <b>Método Décio Bazin</b> (preço teto para garantir rendimento mínimo de 6% em proventos), gerando faixas de assimetria favorável para o investidor de valor.
              </p>
            </div>

            <div class="p-4 rounded-xl bg-[#FBFBF9] border border-[#E7E7E2] space-y-2">
              <h3 class="font-bold text-slate-900 font-serif text-sm flex items-center gap-1.5">
                <span class="text-emerald-700">📈</span> Prêmio de Risco vs. NTN-B
              </h3>
              <p class="text-slate-600 leading-relaxed font-sans">
                No Brasil, o custo de oportunidade é o título soberano IPCA+ (NTN-B 2035). Calculamos o <b>Earnings Yield Spread</b> para identificar quais ações geram retorno operacional real substancialmente acima da taxa livre de risco da economia brasileira.
              </p>
            </div>
          </div>
        </section>

        <!-- Rodapé Regulatório Legal CVM e Metodologia na Home -->
        <footer class="p-4 rounded-xl border border-slate-200 bg-slate-50 text-slate-600 text-xs leading-relaxed space-y-2 flex-shrink-0">
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-1 border-b border-slate-200/80 pb-1.5">
            <div class="font-mono font-bold text-slate-800 flex items-center gap-1.5 text-[11px]">
              <span>⚖️</span> CONFORMIDADE REGULATÓRIA &amp; AUDITORIA CONTÁBIL (RESOLUÇÃO CVM Nº 20/2021)
            </div>
            <div class="flex items-center gap-3 text-[11px] font-sans font-medium">
              <a href="/acoes/" class="text-slate-700 hover:text-[#004B49] underline underline-offset-2">Empresas</a>
              <span>•</span>
              <a href="/sobre.html" class="text-slate-700 hover:text-[#004B49] underline underline-offset-2">Sobre &amp; Metodologia</a>
              <span>•</span>
              <a href="/contato.html" class="text-slate-700 hover:text-[#004B49] underline underline-offset-2">Contato</a>
              <span>•</span>
              <a href="/termos.html" class="text-slate-700 hover:text-[#004B49] underline underline-offset-2">Termos de Uso</a>
              <span>•</span>
              <a href="/privacidade.html" class="text-slate-700 hover:text-[#004B49] underline underline-offset-2">Política de Privacidade</a>
            </div>
          </div>
          <p class="text-[11px] text-slate-500">
            O <b>MOAT TERMINAL</b> é uma ferramenta computacional independente para triagem quantitativa e análise fundamentalista. 
            Todas as métricas, múltiplos e scores resultam exclusivamente de modelagem matemática sobre dados públicos divulgados pelas companhias abertas na CVM e B3.
            <b>Este conteúdo tem finalidade estritamente educacional e informativa, não constituindo consultoria, análise individualizada, oferta pública ou recomendação de compra e venda de valores mobiliários</b>. 
            Rentabilidade e lucros passados não garantem retornos futuros. A alocação de recursos deve respeitar seu perfil de risco e critérios próprios de investimento.
          </p>
          <div class="pt-1.5 border-t border-slate-200/60 flex flex-col sm:flex-row items-center justify-between text-[10px] font-mono text-slate-500 gap-1">
            <span>© 2026 MOAT TERMINAL • Todos os direitos reservados.</span>
            <span>Contato institucional: <a href="mailto:contato@moatterminal.com.br" class="hover:text-emerald-700 underline">contato@moatterminal.com.br</a></span>
          </div>
        </footer>

      </section>

    <!-- WORKSPACE 1: 📊 MATRIZ MUNGER 2X2 EM TELA CHEIA (100% DA VIEWPORT) -->
    <section id="view-matrix" class="hidden w-full h-full glass-panel rounded-2xl flex flex-col min-h-0 overflow-hidden shadow-2xl">
      <!-- Header da Matriz: Título e Ações Rápidas -->
      <div class="px-3 sm:px-4 py-2 sm:py-2.5 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2 sm:gap-3 bg-slate-50 flex-shrink-0">
        <div class="flex items-center gap-2 sm:gap-3">
          <span class="text-xs sm:text-sm font-mono font-bold uppercase tracking-wider text-slate-900 flex items-center gap-2">
            <span class="text-emerald-700"><svg class="w-4 h-4 stroke-[2] inline-block" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 4v16h16M4 12h16M12 4v16"/></svg></span>
            <span class="hidden sm:inline">MATRIZ ESTRATÉGICA 2x2: VALOR vs QUALIDADE</span>
            <span class="sm:hidden">MATRIZ 2X2</span>
          </span>
          <span class="text-[11px] font-mono text-slate-700 bg-white border border-slate-200 px-3 py-0.5 rounded-full hidden md:inline font-medium shadow-2xs">
            Eixo X: <b class="text-slate-900" id="lbl-matrix-axis-x">P/L (0-25x)</b> | Eixo Y: <b class="text-slate-900">Score de Qualidade (20-100)</b>
          </span>
        </div>

        <div class="flex items-center gap-1.5 sm:gap-2.5 text-xs font-mono ml-auto">
          <!-- Botão de Atalho para Filtros no Celular -->
          <button type="button" onclick="scrollToMatrixFilters()" class="lg:hidden px-2.5 h-7 flex items-center gap-1 text-slate-700 bg-white border border-slate-200 rounded-lg text-xs font-medium hover:bg-slate-100 shadow-2xs cursor-pointer" title="Ver filtros da matriz">
            <span>⚙️ Filtros</span>
          </button>

          <!-- Zoom & Pan -->
          <div class="flex items-center gap-1">
            <button onclick="zoomMatrix(1.3)" class="w-7 h-7 flex items-center justify-center text-slate-700 hover:text-slate-900 bg-white border border-slate-200 rounded-lg font-bold transition hover:bg-slate-100 shadow-2xs cursor-pointer" title="Zoom +">+</button>
            <button onclick="zoomMatrix(0.77)" class="w-7 h-7 flex items-center justify-center text-slate-700 hover:text-slate-900 bg-white border border-slate-200 rounded-lg font-bold transition hover:bg-slate-100 shadow-2xs cursor-pointer" title="Zoom -">−</button>
            <button onclick="resetMatrixZoom()" class="px-2 sm:px-2.5 h-7 flex items-center gap-1 text-slate-700 hover:text-slate-900 bg-white border border-slate-200 rounded-lg text-xs font-medium transition hover:bg-slate-100 shadow-2xs cursor-pointer" title="Reset Zoom">
              <span>↺</span> <span id="matrixZoomLabel" class="text-[10px] sm:text-xs font-bold font-mono">100%</span>
            </button>
          </div>
          <span id="matrixVisibleCount" class="hidden">0</span>

          <!-- Ação Rápida: Abrir Selecionada no Dossiê -->
          <button onclick="openSelectedInDossier()" class="px-2.5 sm:px-3.5 h-7 flex items-center gap-1.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-lg text-xs transition shadow-sm cursor-pointer" title="Ver Dossiê da Empresa Selecionada">
            <span class="hidden sm:inline">Ver no Dossiê ➜</span>
            <span class="sm:hidden">Dossiê ➜</span>
          </button>
        </div>
      </div>

      <!-- Barra de Filtros Rápidos de Quadrante & Setor (Anti-Poluição Visual) -->
      <div class="px-3 sm:px-4 py-2 bg-slate-50/90 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2 text-xs font-mono flex-shrink-0 z-10 shadow-3xs">
        <div class="flex items-center gap-1.5 flex-wrap">
          <span class="text-[10.5px] font-bold text-slate-500 uppercase tracking-wider hidden sm:inline mr-1">Filtro Rápido:</span>
          
          <button id="mqf-ALL" onclick="setMatrixQuickFilter('ALL')" class="matrix-qbtn active px-2.5 py-1 rounded-lg border text-xs font-semibold transition cursor-pointer bg-emerald-700 text-white border-emerald-800 shadow-2xs">
            Todos
          </button>
          
          <button id="mqf-COMPOUNDERS" onclick="setMatrixQuickFilter('COMPOUNDERS')" class="matrix-qbtn px-2.5 py-1 rounded-lg border text-xs font-semibold transition cursor-pointer bg-white text-emerald-950 border-emerald-300 hover:bg-emerald-50 shadow-2xs">
            ⭐ Compounders Descontadas (Q1)
          </button>
          
          <button id="mqf-TIER1" onclick="setMatrixQuickFilter('TIER1')" class="matrix-qbtn px-2.5 py-1 rounded-lg border text-xs font-semibold transition cursor-pointer bg-white text-slate-800 border-slate-300 hover:bg-slate-100 shadow-2xs">
            🏆 Apenas Tier 1 (Score ≥ 80)
          </button>

          <button id="mqf-TIER1_2" onclick="setMatrixQuickFilter('TIER1_2')" class="matrix-qbtn px-2.5 py-1 rounded-lg border text-xs font-semibold transition cursor-pointer bg-white text-slate-800 border-slate-300 hover:bg-slate-100 shadow-2xs">
            🛡️ Tier 1 &amp; 2 (Score ≥ 65)
          </button>
          
          <button id="mqf-BELOW_NTNB" onclick="setMatrixQuickFilter('BELOW_NTNB')" class="matrix-qbtn px-2.5 py-1 rounded-lg border text-xs font-semibold transition cursor-pointer bg-white text-slate-800 border-slate-300 hover:bg-slate-100 shadow-2xs">
            📉 Abaixo da NTN-B (P/L ≤ 15,4x)
          </button>
        </div>

        <div class="flex items-center gap-2 ml-auto">
          <span class="text-[11px] text-slate-500 hidden md:inline">Setor:</span>
          <select id="matrixSectorQuickSelect" onchange="setMatrixSectorFilter(this.value)" class="bg-white border border-slate-200 rounded-lg px-2.5 py-1 text-xs text-slate-800 font-sans focus:outline-none focus:border-emerald-600 shadow-3xs">
            <option value="ALL">Todos os Setores</option>
          </select>
        </div>
      </div>

      <!-- Faixa de Auditoria do Eixo X & Tratamento de Ativos Fora do Eixo (Prejuízo LTM) -->
      <div id="matrixAxisStatusRow" class="px-3 sm:px-4 py-1.5 bg-[#FAFBF9] border-b border-slate-200/80 flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono flex-shrink-0 z-10">
        <div class="flex items-center gap-2 text-slate-600">
          <span class="inline-block w-1.5 h-1.5 rounded-full bg-emerald-600"></span>
          <span id="matrixEdgeStatusText">Exibindo <b class="text-slate-900 font-bold" id="cntInGraph">--</b> ativos com lucro na matriz (fora da matriz: <b class="text-rose-700 font-bold" id="cntHiddenLoss">--</b> com prejuízo LTM)</span>
        </div>
        <div class="flex items-center gap-2 ml-auto">
          <button id="btnToggleMatrixEdges" type="button" onclick="toggleMatrixEdges()" class="px-2.5 py-0.5 rounded-md border border-slate-300 bg-white hover:bg-slate-50 text-slate-700 text-[11px] font-semibold transition cursor-pointer flex items-center gap-1.5 shadow-3xs" title="Alternar visibilidade dos ativos com prejuízo LTM fixados na borda esquerda do gráfico">
            <span id="toggleMatrixEdgesIcon" class="text-[10px]">📌</span>
            <span id="toggleMatrixEdgesLabel">Mostrar na borda</span>
          </button>
        </div>
      </div>

      <!-- Corpo da Matriz: Gráfico Amplo SVG + Painel Lateral de Filtros (Empilhado no Mobile, Lateral no Desktop) -->
      <div id="matrixMainWrapper" class="flex-1 flex flex-col lg:flex-row overflow-y-auto lg:overflow-hidden min-h-0 bg-white">
        
        <!-- ÁREA PRINCIPAL DO GRÁFICO (NO TOPO NO MOBILE, À DIREITA NO DESKTOP) -->
        <main id="matrixContainer" class="order-1 lg:order-2 relative w-full lg:flex-1 h-[380px] sm:h-[460px] lg:h-full bg-white flex-shrink-0 flex items-center justify-center select-none border-b lg:border-b-0 overflow-hidden">
          
          <!-- Dica Flutuante Mobile de Gesto de Pinça (Desaparece após interação) -->
          <div id="matrixTouchHint" class="lg:hidden absolute top-2.5 left-1/2 -translate-x-1/2 z-20 pointer-events-none transition-all duration-300 opacity-95">
            <div class="flex items-center gap-1.5 px-3 py-1 bg-slate-900/85 backdrop-blur-md text-white text-[11px] font-mono rounded-full shadow-md border border-white/20">
              <span class="text-xs">🤏</span>
              <span>Pinça c/ 2 dedos p/ zoom • Toque 2x rápido</span>
            </div>
          </div>

          <!-- Mini Controles Flutuantes Touch (Canto Inferior Direito no Mobile) -->
          <div class="lg:hidden absolute bottom-3 right-3 z-20 flex flex-col items-center gap-1 bg-white/95 backdrop-blur-md p-1 rounded-xl shadow-lg border border-slate-200/90 font-mono text-xs select-none">
            <button type="button" onclick="zoomMatrix(1.35)" class="w-8 h-8 flex items-center justify-center text-slate-800 active:bg-slate-200 active:scale-95 rounded-lg font-bold text-base transition cursor-pointer" title="Aproximar">+</button>
            <button type="button" onclick="zoomMatrix(0.74)" class="w-8 h-8 flex items-center justify-center text-slate-800 active:bg-slate-200 active:scale-95 rounded-lg font-bold text-base transition cursor-pointer" title="Afastar">−</button>
            <button id="matrixMobileResetBtn" type="button" onclick="resetMatrixZoom()" class="px-1.5 py-1 flex items-center justify-center text-[10px] text-slate-700 active:bg-slate-200 rounded-lg font-bold border-t border-slate-200 transition cursor-pointer" title="Redefinir Zoom">
              <span id="matrixMobileZoomPercent">100%</span>
            </button>
          </div>

          <!-- Card Flutuante de Ação Rápida Mobile para Ativo Selecionado -->
          <div id="matrixMobileSelectedCard" class="lg:hidden absolute bottom-3 left-3 right-16 z-20 hidden transition-all duration-200 shadow-xl rounded-2xl bg-white/95 backdrop-blur-md border border-slate-300 p-2.5 font-mono text-xs">
            <div class="flex items-start justify-between gap-1.5 mb-1.5">
              <div class="flex items-center gap-2 min-w-0">
                <div id="mobCardLogo" class="w-7 h-7 rounded-lg overflow-hidden flex items-center justify-center bg-slate-50 border border-slate-200 flex-shrink-0"></div>
                <div class="min-w-0">
                  <div class="flex items-center gap-1.5">
                    <span id="mobCardTicker" class="font-bold text-slate-900 text-sm">--</span>
                    <span id="mobCardScore" class="text-[10px] px-1.5 py-0.2 rounded font-bold bg-emerald-100 text-emerald-900">Score --</span>
                  </div>
                  <div id="mobCardEmpresa" class="text-[11px] text-slate-500 font-sans truncate">--</div>
                </div>
              </div>
              <button type="button" onclick="closeMobileSelectedCard()" class="w-6 h-6 rounded-full bg-slate-100 text-slate-500 hover:text-slate-900 flex items-center justify-center text-xs font-bold cursor-pointer" title="Fechar">✕</button>
            </div>
            <div class="flex items-center justify-between gap-2 pt-1.5 border-t border-slate-100 text-[11px]">
              <div class="text-slate-700 truncate">
                P/L: <b id="mobCardPl" class="text-slate-900 font-bold">--</b> • <span id="mobCardTag" class="font-semibold text-emerald-800">--</span>
              </div>
              <button type="button" onclick="openSelectedInDossier()" class="px-2.5 py-1 bg-emerald-700 hover:bg-emerald-800 text-white rounded-lg font-bold text-[11px] shadow-xs flex items-center gap-1 cursor-pointer flex-shrink-0">
                <span>Dossiê</span> <span>➜</span>
              </button>
            </div>
          </div>

          <svg id="matrixSvg" class="w-full h-full cursor-crosshair select-none touch-none" viewBox="0 0 1200 700">
            <!-- Renderizado dinamicamente via JS -->
          </svg>
          <div id="matrixTooltip" class="absolute pointer-events-none hidden bg-white/95 backdrop-blur-md rounded-xl p-3.5 text-xs text-slate-900 shadow-2xl z-50 font-mono border border-slate-300"></div>
        </main>

        <!-- SIDEBAR LATERAL DE FILTROS & CONFIGURAÇÕES (ABAIXO NO MOBILE, À ESQUERDA NO DESKTOP) -->
        <aside id="matrixSidebar" class="order-2 lg:order-1 w-full lg:w-72 xl:w-80 border-t lg:border-t-0 lg:border-r border-slate-200 bg-slate-50/70 p-3.5 flex flex-col gap-3.5 overflow-y-visible lg:overflow-y-auto flex-shrink-0 text-xs font-mono">
          
          <!-- Seção 1: Filtros da Matriz -->
          <div class="flex flex-col gap-1.5">
            <div class="flex items-center justify-between text-xs font-mono font-bold uppercase tracking-wider text-slate-700 px-1 mb-0.5">
              <span>Filtros da Matriz</span>
              <span class="text-[11px] font-normal text-slate-500">Plotados: <b class="text-emerald-700 font-bold" id="matrixPlotCount">--</b></span>
            </div>

            <!-- Botões Verticais de Filtro (7 Filtros Inteligentes Multi-Fator 5A) -->
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-1 gap-1.5">
              <button id="btn-mat-ALL" onclick="setMatrixFilter('ALL')" class="w-full flex items-center justify-between px-3 py-2 rounded-xl border border-slate-200 bg-white hover:bg-slate-100 text-slate-800 text-xs font-semibold transition cursor-pointer text-left shadow-2xs">
                <span class="flex items-center gap-2"><span>🌐</span><span>Todos os Ativos</span></span>
                <span class="bg-slate-100 text-slate-700 px-2 py-0.5 rounded-full text-[10px] font-bold" id="stat-mat-all">--</span>
              </button>

              <button id="btn-mat-CAT_TIER1" onclick="setMatrixFilter('CAT_TIER1')" class="w-full flex items-center justify-between px-3 py-2 rounded-xl border border-emerald-200 bg-white hover:bg-emerald-50 text-emerald-950 text-xs font-semibold transition cursor-pointer text-left shadow-2xs" title="Elite Moat Tier 1: Score ≥ 80, 5/5 anos de lucro e ROIC/ROE superiores">
                <span class="flex items-center gap-2"><span>🏆</span><span>Elite Moat (Tier 1)</span></span>
                <span class="bg-emerald-100 text-emerald-900 px-2 py-0.5 rounded-full text-[10px] font-bold" id="stat-mat-tier1">--</span>
              </button>

              <button id="btn-mat-CAT_DISCOUNT" onclick="setMatrixFilter('CAT_DISCOUNT')" class="w-full flex items-center justify-between px-3 py-2 rounded-xl border border-emerald-200 bg-white hover:bg-emerald-50 text-emerald-950 text-xs font-semibold transition cursor-pointer text-left shadow-2xs" title="Assimetria 5A: Score ≥ 65, 5/5 anos de lucro, P/L ≤ 11x e abaixo da média de 5 anos">
                <span class="flex items-center gap-2"><span>🟢</span><span>Assimetria de Valor 5A</span></span>
                <span class="bg-emerald-100 text-emerald-900 px-2 py-0.5 rounded-full text-[10px] font-bold" id="stat-mat-discount">--</span>
              </button>

              <button id="btn-mat-CAT_DIVIDENDS" onclick="setMatrixFilter('CAT_DIVIDENDS')" class="w-full flex items-center justify-between px-3 py-2 rounded-xl border border-cyan-200 bg-white hover:bg-cyan-50 text-cyan-950 text-xs font-semibold transition cursor-pointer text-left shadow-2xs" title="Vacas Leiteiras 5A: DY atual ≥ 6%, DY médio 5A ≥ 6% e 3+ de 5 anos pagando ≥ 5,5%">
                <span class="flex items-center gap-2"><span>💰</span><span>Vacas Leiteiras 5A</span></span>
                <span class="bg-cyan-100 text-cyan-900 px-2 py-0.5 rounded-full text-[10px] font-bold" id="stat-dividends">--</span>
              </button>

              <button id="btn-mat-CAT_MOAT_EXPANSION" onclick="setMatrixFilter('CAT_MOAT_EXPANSION')" class="w-full flex items-center justify-between px-3 py-2 rounded-xl border border-teal-200 bg-white hover:bg-teal-50 text-teal-950 text-xs font-semibold transition cursor-pointer text-left shadow-2xs" title="Fosso & Lucro em Expansão 5A: Score subindo + Lucro e Patrimônio crescendo em 5 anos">
                <span class="flex items-center gap-2"><span>📈</span><span>Fosso em Expansão 5A</span></span>
                <span class="bg-teal-100 text-teal-900 px-2 py-0.5 rounded-full text-[10px] font-bold" id="stat-expansion">--</span>
              </button>

              <button id="btn-mat-CAT_DESCONTO_MOAT" onclick="setMatrixFilter('CAT_DESCONTO_MOAT')" class="w-full flex items-center justify-between px-3 py-2 rounded-xl border border-sky-200 bg-white hover:bg-sky-50 text-sky-950 text-xs font-semibold transition cursor-pointer text-left shadow-2xs" title="Compounders GARP: Score ≥ 74, ROE ≥ 15% e P/L abaixo do teto Munger">
                <span class="flex items-center gap-2"><span>🔵</span><span>Compounders GARP</span></span>
                <span class="bg-sky-100 text-sky-900 px-2 py-0.5 rounded-full text-[10px] font-bold" id="stat-mat-desconto-moat">--</span>
              </button>

              <button id="btn-mat-CAT_NET_CASH" onclick="setMatrixFilter('CAT_NET_CASH')" class="w-full flex items-center justify-between px-3 py-2 rounded-xl border border-slate-200 bg-white hover:bg-slate-100 text-slate-800 text-xs font-semibold transition cursor-pointer text-left shadow-2xs" title="Fortaleza de Caixa Líquido: Dívida Líquida negativa, Score ≥ 65 e 5/5 anos de lucro">
                <span class="flex items-center gap-2"><span>🛡️</span><span>Fortaleza Caixa Líq.</span></span>
                <span class="bg-slate-100 text-slate-700 px-2 py-0.5 rounded-full text-[10px] font-bold" id="stat-mat-cash">--</span>
              </button>
            </div>
          </div>

          <!-- Seção 2: Parâmetros dos Eixos & Dimensões -->
          <div class="flex flex-col gap-2 pt-3 border-t border-slate-200">
            <span class="text-xs font-mono font-bold uppercase tracking-wider text-slate-700 px-1">Eixos &amp; Visualização</span>
            
            <div class="grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-1 gap-2">
              <!-- Eixo X -->
              <div class="flex items-center justify-between bg-white p-2 rounded-xl border border-slate-200 shadow-2xs">
                <span class="text-[11px] text-slate-600 font-semibold">Métrica Eixo X:</span>
                <div class="inline-flex bg-slate-100 border border-slate-200 rounded-lg p-0.5">
                  <button type="button" id="btn-x-pl" onclick="switchMatrixX('pl')" class="px-2.5 py-0.5 rounded-md bg-amber-100 text-amber-900 font-bold border border-amber-300">P/L</button>
                  <button type="button" id="btn-x-ey" onclick="switchMatrixX('ey')" class="px-2.5 py-0.5 rounded-md text-slate-600 hover:text-slate-900 font-medium">EY%</button>
                </div>
              </div>

              <!-- Tamanho da Bolha -->
              <div class="flex items-center justify-between bg-white p-2 rounded-xl border border-slate-200 shadow-2xs">
                <span class="text-[11px] text-slate-600 font-semibold">Tamanho Bolha:</span>
                <select id="sel-bubble-metric" onchange="switchBubbleMetric(this.value)" class="bg-slate-50 border border-slate-200 rounded-lg px-2 py-1 text-slate-800 text-[11px] font-medium focus:outline-none cursor-pointer">
                  <option value="mcap">Valor Mercado</option>
                  <option value="volume">Volume Diário</option>
                  <option value="fixed">Fixo</option>
                </select>
              </div>

              <!-- Cor da Bolha -->
              <div class="flex items-center justify-between bg-white p-2 rounded-xl border border-slate-200 shadow-2xs">
                <span class="text-[11px] text-slate-600 font-semibold">Colorir por:</span>
                <select id="sel-bubble-color" onchange="switchBubbleColor(this.value)" class="bg-slate-50 border border-slate-200 rounded-lg px-2 py-1 text-slate-900 font-bold text-[11px] focus:outline-none cursor-pointer max-w-[140px]">
                  <option value="asymmetry" selected>Valuation</option>
                  <option value="quadrant">Quadrantes 2x2</option>
                  <option value="momentum">Momento Trimestral</option>
                  <option value="dividend">Dividend Yield</option>
                  <option value="sector">Setores B3</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Seção 3: Legenda Dinâmica -->
          <div class="flex flex-col gap-1.5 pt-3 border-t border-slate-200">
            <span class="text-xs font-mono font-bold uppercase tracking-wider text-slate-700 px-1">Legenda da Cor</span>
            <div id="matrixLegendContainer" class="flex flex-col gap-1.5 bg-white p-2.5 rounded-xl border border-slate-200 shadow-2xs">
              <!-- Legenda dinâmica inserida via JS -->
            </div>
          </div>

          <div class="text-[11px] text-slate-400 font-sans p-2 bg-slate-100/60 rounded-xl border border-slate-200/60 leading-tight">
            💡 <b>Dica:</b> Arraste para navegar (pan) e use os botões + e − para zoom. Toque na bolha para selecionar.
          </div>

        </aside>

      </div>
    </section>

    <!-- WORKSPACE 2: 🔍 SCANNER B3 & ATIVOS (TABELA FULL-WIDTH COM TOOLBAR INTEGRADA) -->
    <section id="view-table" class="hidden w-full space-y-4">
      
      <!-- TOOLBAR INTEGRADA E MINIMALISTA DO SCANNER B3 -->
      <div id="global-filters-toolbar" class="bg-white border border-slate-200 rounded-2xl p-3 flex flex-wrap items-center justify-between gap-3 shadow-xs">
        
        <!-- Esquerda: Presets Essenciais -->
        <div class="flex items-center gap-1.5 flex-wrap">
          <span class="text-xs font-sans text-slate-400 font-bold uppercase mr-1">Filtro:</span>
          
          <button onclick="setFilter('ALL')" id="flt-ALL" class="filter-btn active rounded-full px-3 py-1 text-xs font-sans font-semibold hover:text-slate-900 cursor-pointer">
            Todos (<span id="cnt-ALL">--</span>)
          </button>
          
          <button onclick="setFilter('IBOV')" id="flt-IBOV" class="filter-btn rounded-full px-3 py-1 text-xs font-sans font-semibold hover:text-slate-900 text-indigo-900 bg-indigo-50 border border-indigo-200 hover:bg-indigo-100 transition cursor-pointer flex items-center gap-1.5" title="Filtrar os 76 componentes oficiais do Ibovespa">
            <span class="w-1.5 h-1.5 rounded-full bg-indigo-600"></span>
            <span>Ibovespa</span>
            <span class="bg-indigo-200/70 text-indigo-950 px-1.5 py-0.2 rounded-full text-[10px]" id="cnt-IBOV">--</span>
          </button>

          <button onclick="setFilter('CAT_TIER1')" id="flt-CAT_TIER1" class="filter-btn rounded-full px-3 py-1 text-xs font-sans font-semibold hover:text-slate-900 text-slate-700 bg-slate-50 border border-slate-200 hover:bg-slate-100 transition cursor-pointer flex items-center gap-1.5" title="Elite Moat (Tier 1: Score ≥ 80, 5/5 anos de lucro, ROIC ≥ 15,2% / ROE ≥ 18% e balanço forte)">
            <span>🏆 Elite Moat (Tier 1)</span>
            <span class="text-slate-500 text-[10px]" id="cnt-TIER1">--</span>
          </button>

          <button onclick="setFilter('CAT_DIVIDENDS')" id="flt-CAT_DIVIDENDS" class="filter-btn rounded-full px-3 py-1 text-xs font-sans font-semibold hover:text-slate-900 text-slate-700 bg-slate-50 border border-slate-200 hover:bg-slate-100 transition cursor-pointer flex items-center gap-1.5" title="Vacas Leiteiras 5A: DY Atual ≥ 6%, Média 5A ≥ 6%, 3+ de 5 anos pagando ≥ 5,5%, Score ≥ 65 e 5/5 anos de lucro">
            <span>💰 Vacas Leiteiras 5A</span>
            <span class="text-slate-500 text-[10px]" id="sb-cnt-div">--</span>
          </button>

          <button onclick="setFilter('CAT_DISCOUNT')" id="flt-CAT_DISCOUNT" class="filter-btn rounded-full px-3 py-1 text-xs font-sans font-semibold hover:text-slate-900 text-slate-700 bg-slate-50 border border-slate-200 hover:bg-slate-100 transition cursor-pointer flex items-center gap-1.5" title="Assimetria de Valor 5A: Score ≥ 65, 5/5 anos de lucro, P/L ≤ 11x e abaixo da média de 5 anos">
            <span>🟢 Assimetria 5A (Bom &amp; Barato)</span>
            <span class="text-slate-500 text-[10px]" id="cnt-DISCOUNT">--</span>
          </button>

          <!-- Seletor Rápido de Estratégias Inteligentes (Enxuto, 6 Filtros Multi-Fator 5A) -->
          <div class="relative inline-flex items-center">
            <select id="secondaryCategorySelect" onchange="if(this.value) setFilter(this.value)" class="bg-slate-50 border border-slate-200 rounded-full px-3 py-1 text-xs text-slate-700 font-sans focus:outline-none focus:border-emerald-500 cursor-pointer">
              <option value="" disabled selected>+ Estratégias 5A...</option>
              <optgroup label="🏰 1. Qualidade &amp; Expansão 5 Anos">
                <option value="CAT_MOAT_EXPANSION">📈 Fosso &amp; Lucro em Expansão 5A (Score ↑ + CAGR ≥ 8%)</option>
                <option value="CAT_NET_CASH">🛡️ Fortaleza de Caixa Líquido (Dívida Zero • 5/5 Lucro)</option>
              </optgroup>
              <optgroup label="📐 2. Valuation &amp; GARP 5 Anos">
                <option value="CAT_DESCONTO_MOAT">🔵 Compounders a Preço Justo (GARP • Score ≥ 74)</option>
                <option value="CAT_GRAHAM">📐 Desconto Graham 5A (Margem &gt; 18% • P/L ≤ Média 5A)</option>
              </optgroup>
              <optgroup label="🚨 3. Alertas de Risco &amp; Red Flags">
                <option value="CAT_MOAT_EROSION">⚠️ Alerta: Fosso em Erosão (Queda de Score 5A)</option>
                <option value="CAT_HIGH_DEBT">🚨 Alerta: Alavancagem Crítica (Dívida &gt; 2,5x EBITDA)</option>
              </optgroup>
            </select>
          </div>
        </div>

        <!-- Direita: Setor + Contador de Ativos -->
        <div class="flex items-center gap-2.5 flex-wrap">
          <div class="flex items-center gap-1.5">
            <span class="text-xs font-sans text-slate-400 font-semibold uppercase">Setor:</span>
            <select id="sectorSelect" onchange="handleSectorChange(this.value)" class="bg-slate-50 border border-slate-200 rounded-full px-3 py-1 text-xs text-slate-800 font-sans focus:outline-none focus:border-emerald-500 cursor-pointer">
              <option value="ALL">Todos os Setores</option>
            </select>
          </div>

          <div class="h-4 w-px bg-slate-200 hidden sm:block"></div>

          <span class="text-xs font-mono font-bold text-emerald-800 bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 rounded-full" id="tableCountBadge">-- ativos</span>
        </div>

      </div>

      <!-- BARRA DE CHIPS DE FILTRO ATIVO COM LIMPEZA RÁPIDA [✕] -->
      <div id="activeFilterChipsContainer" class="hidden flex items-center gap-2 flex-wrap text-xs font-mono py-1 px-1"></div>

      <div class="glass-panel rounded-2xl p-5 flex flex-col lg:flex-row items-stretch justify-between gap-5 flex-shrink-0 shadow-sm border border-slate-200">
        <!-- KPIs da Categoria -->
        <div class="flex-1 flex flex-col justify-between gap-3">
          <div class="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2">
            <span class="text-xs font-sans font-bold text-slate-900 uppercase tracking-wider flex items-center gap-1.5" id="catActiveTitle">
              <span>📊</span> MÉDIAS PONDERADAS DA CATEGORIA
            </span>
            <span class="text-xs font-mono text-indigo-700 font-semibold bg-indigo-50 px-2.5 py-0.5 rounded-full border border-indigo-200" id="catActiveCount">-- ativos</span>
          </div>

          <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 font-mono">
            <div class="p-3 rounded-xl glass-card text-center">
              <div class="text-[11px] text-slate-500 uppercase font-semibold">Total Ativos</div>
              <div class="text-base font-bold text-slate-900 mt-0.5" id="kp-cat-total">--</div>
            </div>
            <div class="p-3 rounded-xl glass-card text-center">
              <div class="text-[11px] text-slate-500 uppercase font-semibold">P/L Médio</div>
              <div class="text-base font-bold text-slate-900 mt-0.5" id="kp-cat-pl">--</div>
            </div>
            <div class="p-3 rounded-xl glass-card text-center">
              <div class="text-[11px] text-slate-500 uppercase font-semibold">ROIC / ROE Médio</div>
              <div class="text-base font-bold text-emerald-800 mt-0.5" id="kp-cat-roic">--</div>
            </div>
            <div class="p-3 rounded-xl glass-card text-center">
              <div class="text-[11px] text-slate-500 uppercase font-semibold">Div. Yield Médio</div>
              <div class="text-base font-bold text-emerald-800 mt-0.5" id="kp-cat-dy">--</div>
            </div>
            <div class="p-3 rounded-xl glass-card text-center">
              <div class="text-[11px] text-slate-500 uppercase font-semibold">Spread NTN-B Médio</div>
              <div class="text-base font-bold text-sky-800 mt-0.5" id="kp-cat-spread">--</div>
            </div>
            <div class="p-3 rounded-xl glass-card text-center border-indigo-200 bg-indigo-50/50">
              <div class="text-[11px] text-indigo-900 uppercase font-semibold">Score Médio</div>
              <div class="text-base font-bold text-indigo-900 mt-0.5" id="kp-cat-score">--</div>
            </div>
          </div>
        </div>

        <!-- Racional Metodológico da Categoria -->
        <div class="w-full lg:w-96 glass-card rounded-xl p-4 flex flex-col justify-between gap-2.5 flex-shrink-0 border border-slate-200 bg-slate-50/60">
          <div>
            <div class="text-xs font-sans font-bold text-slate-900 flex items-center gap-1.5 mb-1">
              <span>📐</span> RACIONAL METODOLÓGICO
            </div>
            <p class="text-xs text-slate-600 leading-relaxed font-sans" id="catActiveRationale">
              Critério quantitativo auditado.
            </p>
          </div>
          <div class="pt-2 border-t border-slate-200 flex items-center justify-between text-[11px] font-mono text-slate-500">
            <span>Fonte de dados: <b class="text-slate-800">CVM / Fundamentus</b></span>
            <span class="text-emerald-700 font-bold flex items-center gap-1 font-mono text-[10px]">
              <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span> Auditado CVM Vigente
            </span>
          </div>
        </div>
      </div>

      <!-- Tabela de Ativos da Categoria Selecionada -->
      <div class="glass-panel rounded-2xl flex flex-col shadow-sm overflow-hidden flex-shrink-0 border border-slate-200">
        <div class="p-4 border-b border-slate-200 bg-slate-50 flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center gap-2.5">
            <span class="text-sm font-sans font-bold text-slate-900 flex items-center gap-1.5" id="catTableTitle">
              <span>📋</span> ATIVOS ENQUADRADOS NA CATEGORIA
            </span>
            <span class="text-xs text-indigo-800 font-mono font-semibold" id="catTableSubtitle">(-- ativos)</span>
          </div>
          <div class="text-xs font-mono text-slate-500 hidden sm:block">
            💡 Clique em qualquer linha para abrir o <b class="text-slate-800">Dossiê 360°</b> ou na etiqueta para filtrar
          </div>
          <div class="sm:hidden text-[11px] font-mono text-emerald-950 bg-emerald-50/80 border border-emerald-200 px-2.5 py-1 rounded-lg flex items-center justify-between w-full">
            <span>👉 <b>Dica:</b> Deslize para o lado para ver todos os múltiplos</span>
            <span class="font-bold text-emerald-700">➔</span>
          </div>
        </div>

        <div class="overflow-x-auto">
          <table class="w-full text-left border-collapse text-xs">
            <thead class="bg-[#F4F4F0] border-b border-[#E7E7E2] font-sans text-[#003836] uppercase text-[11px] font-bold tracking-wider">
              <tr>
                <th onclick="sortTable('ticker')" class="py-3 px-3 cursor-pointer hover:text-[#00A887] select-none" title="Ordenar por Ticker">Ativo / Empresa ↕</th>
                <th onclick="sortTable('cotacao')" class="py-3 px-2 text-right cursor-pointer hover:text-[#00A887] select-none" title="Ordenar por Cotação">Cotação ↕</th>
                <th onclick="sortTable('quality_score')" class="py-3 px-2 text-center cursor-pointer hover:text-[#00A887] select-none" title="Moat Score (0 a 100): Avaliação da largura e sustentabilidade do fosso econômico">Moat Score <span class="info-badge cursor-pointer" data-tooltip="quality_score">ⓘ</span> ↕</th>
                <th onclick="sortTable('pl')" class="py-3 px-2.5 text-right cursor-pointer hover:text-[#00A887] select-none" title="Ordenar por P/L Histórico &amp; Run-Rate">P/L (12M &amp; RR) <span class="info-badge cursor-pointer" data-tooltip="pl_ltm">ⓘ</span> ↕</th>
                <th onclick="sortTable('ev_ebitda')" class="py-3 px-2 text-right cursor-pointer hover:text-[#00A887] select-none" title="Múltiplo EV / EBITDA (Valor da Firma)">EV/EBITDA <span class="info-badge cursor-pointer" data-tooltip="ev_ebitda">ⓘ</span> ↕</th>
                <th onclick="sortTable('roic')" class="py-3 px-2 text-right cursor-pointer hover:text-[#00A887] select-none" title="Retorno sobre Capital Investido">ROIC <span class="info-badge cursor-pointer" data-tooltip="roic">ⓘ</span> ↕</th>
                <th onclick="sortTable('roe')" class="py-3 px-2 text-right cursor-pointer hover:text-[#00A887] select-none" title="Retorno sobre Patrimônio Líquido">ROE <span class="info-badge cursor-pointer" data-tooltip="roe">ⓘ</span> ↕</th>
                <th onclick="sortTable('div_yield')" class="py-3 px-2 text-right cursor-pointer hover:text-[#00A887] select-none" title="Ordenar por Dividend Yield">Div. Yield <span class="info-badge cursor-pointer" data-tooltip="payout">ⓘ</span> ↕</th>
                <th onclick="sortTable('div_liq_ebitda')" class="py-3 px-2 text-right cursor-pointer hover:text-[#00A887] select-none" title="Dívida Líquida / EBITDA (Alavancagem ou Caixa Líquido)">Dív. Líq. <span class="info-badge cursor-pointer" data-tooltip="debt">ⓘ</span> ↕</th>
                <th onclick="sortTable('ey_spread')" class="py-3 px-2.5 text-right cursor-pointer hover:text-[#00A887] select-none" title="Spread Real sobre a NTN-B 2035 (IPCA + 6,5% a.a.)">Spread NTN-B <span class="info-badge cursor-pointer" data-tooltip="ey_spread">ⓘ</span> ↕</th>
                <th class="py-3 px-3 text-[#003836] font-bold">Enquadramentos &amp; Momento</th>
              </tr>
            </thead>
            <tbody id="stocksTableBody" class="divide-y divide-[#E7E7E2] font-sans"></tbody>
          </table>
        </div>
      </div>

      <!-- Rodapé Regulatório Legal CVM -->
      <footer class="p-4 rounded-xl border border-slate-200 bg-slate-50 text-slate-600 text-xs leading-relaxed space-y-2">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-1 border-b border-slate-200/80 pb-1.5">
          <div class="font-mono font-bold text-slate-800 flex items-center gap-1.5 text-[11px]">
            <span>⚖️</span> AVISO DE CONFORMIDADE REGULATÓRIA (RESOLUÇÃO CVM Nº 20/2021)
          </div>
          <div class="flex items-center gap-3 text-[11px] font-sans font-medium">
            <a href="/acoes/" class="text-slate-700 hover:text-[#004B49] underline underline-offset-2">Empresas</a>
            <span>•</span>
            <a href="/sobre.html" class="text-slate-700 hover:text-[#004B49] underline underline-offset-2">Sobre &amp; Metodologia</a>
            <span>•</span>
            <a href="/contato.html" class="text-slate-700 hover:text-[#004B49] underline underline-offset-2">Contato</a>
            <span>•</span>
            <a href="/termos.html" class="text-slate-700 hover:text-[#004B49] underline underline-offset-2">Termos de Uso</a>
            <span>•</span>
            <a href="/privacidade.html" class="text-slate-700 hover:text-[#004B49] underline underline-offset-2">Política de Privacidade</a>
          </div>
        </div>
        <p class="text-[11px] text-slate-500">
          As categorias, filtros quantitativos e notas fundamentalistas exibidos nesta plataforma decorrem de cálculos matemáticos objetivos e algoritmos públicos aplicados a dados contábeis auditados disponibilizados pela CVM e Fundamentus. 
          Este conteúdo tem caráter <b>exclusivamente educacional, de pesquisa e análise quantitativa independente</b>. 
          Não constitui oferta de compra ou venda de ativos, consultoria, recomendação de investimento ou relatório de análise na acepção da Resolução CVM nº 20/2021. 
          Decisões de investimento devem ser tomadas individualmente com base em juízo próprio de risco e adequação.
        </p>
        <div class="pt-1.5 border-t border-slate-200/60 flex flex-col sm:flex-row items-center justify-between text-[10px] font-mono text-slate-500 gap-1">
          <span>© 2026 MOAT TERMINAL • Todos os direitos reservados.</span>
          <span>Contato institucional: <a href="mailto:contato@moatterminal.com.br" class="hover:text-emerald-700 underline">contato@moatterminal.com.br</a></span>
        </div>
      </footer>

    </section>

  </main>
</div> <!-- Fechamento da coluna de conteúdo principal -->

<!-- SLIDE-OVER DRAWER PARA DOSSIÊ FUNDAMENTALISTA 360° -->
<div id="dossierDrawerBackdrop" onclick="closeDossierDrawer()" class="fixed inset-0 drawer-backdrop z-40 hidden transition-opacity duration-300"></div>
<aside id="dossierDrawer" class="fixed top-0 right-0 bottom-0 w-full sm:w-[580px] md:w-[640px] xl:w-[700px] bg-white border-l border-slate-200 z-50 shadow-2xl flex flex-col transform translate-x-full transition-transform duration-300 ease-in-out">
  <!-- Drawer Topbar -->
  <div class="p-4 border-b border-slate-200 bg-slate-50 flex items-center justify-between flex-shrink-0">
    <div class="flex items-center gap-2">
      <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 shadow-md shadow-emerald-400/50"></span>
      <span class="font-mono font-bold text-xs text-slate-900 uppercase tracking-wider">Dossiê Fundamentalista 360°</span>
    </div>
    <div class="flex items-center gap-2">
      <button onclick="openDedicatedCompanyPage()" class="px-3 py-1.5 rounded-full text-[11px] font-mono text-white bg-emerald-600 hover:bg-emerald-700 transition cursor-pointer flex items-center gap-1.5 shadow-2xs font-semibold" title="Abrir página dedicada da empresa em tela cheia">
        <span>Página Completa ↗</span>
      </button>
      <button onclick="openSelectedInMatrix()" class="px-3 py-1.5 rounded-full text-[11px] font-mono text-slate-700 hover:text-slate-900 bg-white border border-slate-200 hover:border-slate-300 transition cursor-pointer flex items-center gap-1.5" title="Ver este ativo plotado na Matriz 2x2">
        <span><svg class="w-4 h-4 stroke-[1.75] inline-block text-emerald-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 4v16h16M4 12h16M12 4v16"/></svg> Ver na Matriz</span>
      </button>
      <button onclick="closeDossierDrawer()" class="p-1 rounded-full text-slate-400 hover:text-slate-900 hover:bg-slate-100 text-sm font-bold transition px-2.5 cursor-pointer" title="Fechar (ESC)">✕</button>
    </div>
  </div>

  <!-- Header do Ativo Selecionado (Dossiê) -->
  <div class="p-4 border-b border-slate-200 bg-white/[0.01] flex-shrink-0" id="diagHeaderCard">
    <!-- Renderizado dinamicamente via renderDiagnosis() -->
  </div>

  <!-- Abas de Diagnóstico Segmentadas em Relevo -->
  <div class="flex border-b border-slate-200 text-xs font-mono font-medium bg-slate-100/80 flex-shrink-0 p-1.5 gap-1.5">
    <button onclick="switchDiagTab('radar')" id="dtab-radar" class="tab-btn active flex-1 py-1.5 rounded-lg text-center text-slate-900 bg-white font-bold shadow-xs border border-slate-200/90 transition cursor-pointer">
      Gauges &amp; Radar
    </button>
    <button onclick="switchDiagTab('history')" id="dtab-history" class="tab-btn flex-1 py-1.5 rounded-lg text-center text-slate-600 hover:text-slate-900 hover:bg-white/60 font-medium transition cursor-pointer">
      Histórico 5A
    </button>
    <button onclick="switchDiagTab('balance')" id="dtab-balance" class="tab-btn flex-1 py-1.5 rounded-lg text-center text-slate-600 hover:text-slate-900 hover:bg-white/60 font-medium transition cursor-pointer">
      Balanço &amp; DRE
    </button>
    <button onclick="switchDiagTab('sintese')" id="dtab-sintese" class="tab-btn flex-1 py-1.5 rounded-lg text-center text-slate-600 hover:text-slate-900 hover:bg-white/60 font-medium transition cursor-pointer">
      Síntese Contábil
    </button>
  </div>

  <!-- Conteúdo do Dossiê com Scroll Interno Próprio -->
  <div class="flex-1 overflow-y-auto p-4 flex flex-col gap-3.5">
    <!-- ABA 1: GAUGES & RADAR & KPIS -->
    <div id="dview-radar" class="flex flex-col gap-3.5">
      <!-- 3 GAUGES ANALÓGICOS BLOOMBERG -->
      <div class="glass-card rounded-xl p-4 border border-slate-200">
        <div class="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-800 mb-2.5 flex items-center justify-between">
          <span>⚡ Indicadores Contábeis Auditados</span>
          <span class="text-[9px] text-slate-500 font-normal">100% Real • Fundamentus</span>
        </div>
        <div class="grid grid-cols-3 gap-1">
          <div class="flex flex-col items-center justify-center">
            <svg id="gaugeRoe" class="w-full h-[88px]" viewBox="0 0 160 92"></svg>
          </div>
          <div class="flex flex-col items-center justify-center border-x border-slate-200 px-1">
            <svg id="gaugeDebt" class="w-full h-[88px]" viewBox="0 0 160 92"></svg>
          </div>
          <div class="flex flex-col items-center justify-center">
            <svg id="gaugeSpread" class="w-full h-[88px]" viewBox="0 0 160 92"></svg>
          </div>
        </div>
      </div>

      <!-- RADAR PENTAGONAL DE 5 PILARES (ESTILO SIMPLY WALL ST) -->
      <div class="glass-card rounded-xl p-4 flex flex-col gap-3 border border-slate-200">
        <div class="text-[10px] font-mono font-bold uppercase tracking-wider text-emerald-800 flex items-center justify-between">
          <span class="flex items-center gap-1.5"><span>⚡</span> RADAR DE 5 PILARES (SIMPLY WALL ST STYLE)</span>
          <span class="text-[9px] text-slate-400 font-normal">Escala de 0 a 100</span>
        </div>
        <div class="w-full h-56 flex items-center justify-center py-1">
          <svg id="radarSvg" class="w-full h-56" viewBox="-145 -145 290 290"></svg>
        </div>
        <!-- 5 Mini-Cards com notas dos Pilares -->
        <div class="grid grid-cols-2 sm:grid-cols-5 gap-2 text-center" id="radarPillarsGrid"></div>
      </div>

      <!-- GRID DE KPIS COMPLEMENTARES -->
      <div class="grid grid-cols-3 gap-2 text-[11px] font-mono" id="kpiGrid"></div>
    </div>

    <!-- ABA 2: HISTÓRICO & CONSISTÊNCIA 5 ANOS (NOVA) -->
    <div id="dview-history" class="hidden flex flex-col gap-3.5 text-xs pb-8"></div>

    <!-- ABA 3: ESPELHO FUNDAMENTUS -->
    <div id="dview-balance" class="hidden text-xs flex flex-col gap-3">
      <div class="text-[10px] text-slate-400 font-mono flex items-center justify-between" id="auditSourceText">
        <span>Fonte: Fundamentus</span>
        <span id="balanceRecencyTag" class="px-2 py-0.5 rounded-full text-[9px] font-bold"></span>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3" id="balanceSheetDetails"></div>
    </div>

    <!-- ABA 4: SÍNTESE FUNDAMENTALISTA DE BALANÇO -->
    <div id="dview-sintese" class="hidden flex flex-col gap-3 text-xs">
      <div id="sinteseStatusBanner"></div>
      <div id="sinteseFlagsContainer" class="flex flex-wrap gap-1"></div>
      <div id="sinteseBulletsList" class="flex flex-col gap-2.5"></div>
    </div>
  </div>
</aside>

  <!-- DADOS EMBUTIDOS E ENGINE JS -->
  <script>
    let APP_DATA = {json_data_str};
    let currentFilter = 'ALL';
    let activeFilters = new Set();
    let currentSector = 'ALL';
    let currentSortCol = 'quality_score';
    let currentSortAsc = false;
    let currentXMetric = 'pl';
    let selectedTicker = APP_DATA.stocks[0].ticker;
    let searchQuery = '';
    let isRefreshing = false;

    // Estado das Carteiras Recomendadas
    let currentPortfolioKey = 'CAT_TIER1'; // 'munger', 'dividends', 'asymmetry', 'cfa_ultra'
    let currentSimulatedCapital = 50000;

    // Estado da Matriz Interativa (Zoom, Pan, 3ª Dimensão)
    let matrixBubbleMetric = 'mcap'; // 'fixed', 'mcap', 'volume'
    let matrixColorMode = 'asymmetry'; // 'asymmetry', 'momentum', 'dividend', 'sector', 'relative'
    let matrixZoom = 1.0;
    let matrixCenterX = 17.5;
    let matrixCenterY = 60.0;
    let isPanning = false;
    let panStartX = 0;
    let panStartY = 0;
    let panStartCenterX = 17.5;
    let panStartCenterY = 60.0;
    let hasMovedDuringPan = false;
    let showMatrixEdges = false;

    // Curva Munger Compounder Pró-Qualidade:
    // P/L Teórico = 3.5 + 20.0 * ((Quality - 20) / 80) ^ 1.6
    function calcFairPL(qualityScore) {{
      const q = Math.max(20.0, Math.min(100.0, qualityScore || 50.0));
      const norm = (q - 20.0) / 80.0;
      return 3.5 + 20.0 * Math.pow(norm, 1.6);
    }}

    // Curva de Regressão Ajustada por Estrutura de Capital (CFA: EV/EBITDA + P/L)
    function calcAdjustedFairPL(s) {{
      if (!s) return 15.38;
      const baseExp = calcFairPL(s.quality_score);
      if (s.is_financial) return baseExp;

      const dle = (s.div_liq_ebitda !== null && s.div_liq_ebitda !== undefined) ? Number(s.div_liq_ebitda) : null;
      const eveb = (s.ev_ebitda !== null && s.ev_ebitda !== undefined) ? Number(s.ev_ebitda) : null;
      const det = s.details || {{}};
      const dl = (det.divida_liquida !== null && det.divida_liquida !== undefined) ? Number(det.divida_liquida) : null;
      const isNetCash = isNetCashStock(s);

      // Penalidade: Dívida Líquida/EBITDA acima do limite seguro exige desconto 25% maior (teto de P/L reduzido em 25%)
      const secStrPl = `${{s.setor || ''}} ${{s.subsetor || ''}}`.toLowerCase();
      const isUtilPl = secStrPl.includes('energia') || secStrPl.includes('saneamento') || secStrPl.includes('água') || secStrPl.includes('telecom');
      const maxSafeDlePl = (isUtilPl && (s.quality_score || 0) >= 68.0) ? 5.2 : 2.5;
      if (dle !== null && dle > maxSafeDlePl) {{
        return baseExp * 0.75;
      }}
      // Bônus: Caixa Líquido relevante e EV/EBITDA <= 6,0x (mesmo com P/L entre 12x e 16x)
      if (isNetCash && eveb !== null && eveb > 0 && eveb <= 6.0) {{
        return Math.max(baseExp * 1.15, 13.5);
      }}

      return baseExp;
    }}

    // Salvaguarda Munger: Alinhar Múltiplos com Curva de Referência Ajustada e Travas Anti-Value Trap
    function sanitizeStockValuation(s) {{
      if (!s) return;
      const expPL = calcAdjustedFairPL(s);
      const det = s.details || {{}};
      const hasNegEquity = (s.pvp !== null && Number(s.pvp) < 0) || (det.vpa !== null && Number(det.vpa) < 0);
      const dle = (s.div_liq_ebitda !== null && s.div_liq_ebitda !== undefined) ? Number(s.div_liq_ebitda) : null;
      const qs = Number(s.quality_score || 0);
      const roeNum = Number(s.roe || 0);
      const roicNum = Number(s.roic || 0);
      const secStr = `${{s.setor || ''}} ${{s.subsetor || ''}}`.toLowerCase();
      const isUtil = secStr.includes('energia') || secStr.includes('saneamento') || secStr.includes('água') || secStr.includes('telecom');
      const DISTRESSED_SET = new Set(['LIGT3', 'AMER3', 'OIBR3', 'AZUL3', 'AZUL4', 'GOLL4', 'CVCB3', 'BHIA3', 'PCAR3', 'ONCO3', 'RCSL4', 'ENJU3']);

      const isDistressedVal = hasNegEquity || DISTRESSED_SET.has(s.ticker) || (!s.is_financial && dle !== null && dle >= 3.0 && roeNum < 0);
      const isDebtTrap = !s.is_financial && dle !== null && (dle > (isUtil && qs >= 68.0 ? 5.2 : 2.5));
      const isValueTrap = (qs < 60.0) || (roeNum < 0.10 && (s.is_financial || roicNum < 0.13)) || isDebtTrap || isDistressedVal;
      const isAbove = !!(s.pl && s.pl > 0 && s.pl < expPL && !isValueTrap);

      if (s.pl === null || s.pl === undefined || Number(s.pl) <= 0) {{
        s.entry_tag = 'ESTICADA';
        s.entry_status = '🔴 MÚLTIPLOS ELEVADOS / SEM BASE DE LUCRO';
        s.entry_color = '#EF4444';
      }} else if (isDistressedVal || (qs < 48.0 && isDebtTrap)) {{
        s.entry_tag = 'ESTICADA';
        s.entry_status = '🔴 MÚLTIPLOS ELEVADOS / ALTO RISCO';
        s.entry_color = '#EF4444';
      }} else if (isAbove) {{
        if (Number(s.pl) <= 11.0) {{
          s.entry_tag = 'ASSIMETRIA_FAVORAVEL';
          s.entry_status = '🟢 MÚLTIPLOS ATRATIVOS';
          s.entry_color = '#10B981';
        }} else {{
          s.entry_tag = 'DESCONTO_MOAT';
          s.entry_status = '🔵 DESCONTO RELATIVO AO MOAT';
          s.entry_color = '#0284C7';
        }}
      }} else {{
        if (Number(s.pl) <= 15.0) {{
          s.entry_tag = 'PRECO_JUSTO';
          s.entry_status = '🟡 PRÊMIO SOBRE A CURVA';
          s.entry_color = '#F59E0B';
        }} else {{
          s.entry_tag = 'ESTICADA';
          s.entry_status = '🔴 MÚLTIPLOS EXIGENTES';
          s.entry_color = '#EF4444';
        }}
      }}
    }}
    if (typeof APP_DATA !== 'undefined' && APP_DATA && APP_DATA.stocks) {{
      APP_DATA.stocks.forEach(sanitizeStockValuation);
    }}

    // Inicialização do cabeçalho
    function updateHeaderInfo() {{
      const ts = document.getElementById('auditTimestamp');
      if (ts) ts.innerText = 'Auditado em: ' + APP_DATA.audit_timestamp;
      const bdt = document.getElementById('badgeUpdateDateTime');
      if (bdt) {{
        if (APP_DATA.audit_timestamp) {{
          bdt.innerText = APP_DATA.audit_timestamp + ' BRT';
        }} else {{
          bdt.innerText = 'Auditado recentemente';
        }}
      }}
      const lq = APP_DATA.latest_quarter || '3T26';
      const topBadge = document.getElementById('topbar-quarter-badge');
      if (topBadge) topBadge.innerText = 'Safra ' + lq + ' • CVM';
      const heroBadge = document.getElementById('heroQuarterBadge');
      if (heroBadge) heroBadge.innerText = 'Inteligência Estratégica B3 • Base CVM Vigente';
      const chkLbl = document.getElementById('chkBalLabel');
      if (chkLbl) chkLbl.innerText = 'Balanço Vigente';

      const liq = document.getElementById('cnt-liq-badge');
      if (liq) liq.innerText = APP_DATA.stocks.filter(s => s.is_liquid_1m).length;
      const bal = document.getElementById('cnt-bal-badge');
      if (bal) bal.innerText = APP_DATA.stocks.filter(s => s.is_latest_balanco).length;
      const rec = document.getElementById('cnt-rec-badge');
      if (rec) rec.innerText = APP_DATA.stocks.filter(s => !s.is_distorted).length;
      const total = document.getElementById('totalUniverseCount');
      if (total) total.innerText = APP_DATA.stocks.length;
    }}

    function formatNumberBR(value, decimals = 1, suffix = '') {{
      if (value === null || value === undefined || value === '' || value === 'N/D' || value === 'N/A') return 'N/D';
      const num = Number(value);
      if (isNaN(num)) return 'N/D';
      return num.toLocaleString('pt-BR', {{ minimumFractionDigits: decimals, maximumFractionDigits: decimals }}) + suffix;
    }}

    function formatCurrency(v) {{
      if (v === null || v === undefined) return 'N/D';
      return 'R$ ' + Number(v).toLocaleString('pt-BR', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
    }}

    function formatBillions(v) {{
      if (v === null || v === undefined) return 'N/D';
      const abs = Math.abs(v);
      if (abs >= 1e9) return 'R$ ' + (v / 1e9).toFixed(2).replace('.', ',') + ' B';
      if (abs >= 1e6) return 'R$ ' + (v / 1e6).toFixed(2).replace('.', ',') + ' M';
      return formatCurrency(v);
    }}

    function formatPercent(v) {{
      if (v === null || v === undefined) return 'N/D';
      const num = Math.abs(v) < 2.0 ? v * 100 : v;
      return formatNumberBR(num, 1, '%');
    }}

    
    // BIBLIOTECA DE ÍCONES MINIMALISTAS EM TRAÇO ARABESCO (SVG LINE ICONS)
    const APP_ICONS = {{
      home: '<svg class="w-4 h-4 stroke-[1.75] inline-block" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/></svg>',
      briefcase: '<svg class="w-4 h-4 stroke-[1.75] inline-block" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M20 7h-4V4a2 2 0 00-2-2h-4a2 2 0 00-2 2v3H4a2 2 0 00-2 2v11a2 2 0 002 2h16a2 2 0 002-2V9a2 2 0 00-2-2zM10 4h4v3h-4V4zM4 9h16v3.5a1.5 1.5 0 01-1.5 1.5h-13A1.5 1.5 0 014 12.5V9z"/></svg>',
      search: '<svg class="w-4 h-4 stroke-[1.75] inline-block" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-4.35-4.35"/></svg>',
      matrix: '<svg class="w-4 h-4 stroke-[1.75] inline-block" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 4v16h16M4 12h16M12 4v16"/></svg>',
      trophy: '<svg class="w-4 h-4 stroke-[1.75] inline-block text-amber-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M8 21h8m-4-4v4m-6-13a4 4 0 008 0V4H6v4zm0 0H4a2 2 0 00-2 2v1a3 3 0 003 3h1m8-6h2a2 2 0 012 2v1a3 3 0 01-3 3h-1"/></svg>',
      diamond: '<svg class="w-4 h-4 stroke-[1.75] inline-block text-amber-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M6 3h12l4 6-10 12L2 9l4-6z"/></svg>',
      chartUp: '<svg class="w-4 h-4 stroke-[1.75] inline-block text-sky-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"/></svg>',
      chartDown: '<svg class="w-4 h-4 stroke-[1.75] inline-block text-amber-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13 17h8m0 0V9m0 8l-8-8-4 4-6-6"/></svg>',
      dividend: '<svg class="w-4 h-4 stroke-[1.75] inline-block text-emerald-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path stroke-linecap="round" stroke-linejoin="round" d="M12 7v10m-3-7.5a2.5 2.5 0 015 0c0 2-3 2-3 4h3"/></svg>',
      shield: '<svg class="w-4 h-4 stroke-[1.75] inline-block text-indigo-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
      zap: '<svg class="w-4 h-4 stroke-[1.75] inline-block text-teal-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><polygon stroke-linecap="round" stroke-linejoin="round" points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
      alert: '<svg class="w-3.5 h-3.5 stroke-[1.75] inline-block text-amber-700 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 9v4m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/></svg>',
      alertRose: '<svg class="w-3.5 h-3.5 stroke-[1.75] inline-block text-rose-700 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 9v4m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/></svg>',
      check: '<svg class="w-3.5 h-3.5 stroke-[2] inline-block text-emerald-700 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"/></svg>',
      building: '<svg class="w-4 h-4 stroke-[1.75] inline-block text-slate-700 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M3 21h18M5 21V5a2 2 0 012-2h10a2 2 0 012 2v16M9 9h1m4 0h1M9 13h1m4 0h1M9 17h1m4 0h1"/></svg>',
      fileText: '<svg class="w-4 h-4 stroke-[1.75] inline-block text-slate-700 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline stroke-linecap="round" stroke-linejoin="round" points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
      scale: '<svg class="w-4 h-4 stroke-[1.75] inline-block text-indigo-700 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 3v18m-7-5l7-13 7 13M5 16h14M3 19h4m10 0h4"/></svg>',
      calendar: '<svg class="w-3.5 h-3.5 stroke-[1.75] inline-block text-slate-600 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
      tag: '<svg class="w-3.5 h-3.5 stroke-[1.75] inline-block text-slate-600 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M20.59 13.41l-7.17 7.17a2 2 0 01-2.83 0L2 12V2h10l8.59 8.59a2 2 0 010 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/></svg>'
    }};

    // HELPER PARA LOGOTIPO OFICIAL DE ATIVOS B3 COM FALLBACK GRACIOSO
    function getStockLogoHtml(ticker, companyName, sizeClass = 'w-7 h-7') {{
      if (!ticker) return '';
      const cleanTicker = ticker.trim().toUpperCase();
      const initials = cleanTicker.slice(0, 2);
      const logoUrl = `https://raw.githubusercontent.com/thefintz/icones-b3/main/icones/${{cleanTicker}}.png`;
      
      return `
        <div class="${{sizeClass}} rounded-lg bg-white border border-slate-200/90 flex-shrink-0 flex items-center justify-center p-0.5 shadow-xs overflow-hidden relative" title="${{cleanTicker}}">
          <img src="${{logoUrl}}" 
               alt="${{cleanTicker}}" 
               loading="lazy"
               class="w-full h-full object-contain"
               onerror="this.style.display='none'; if(this.nextElementSibling) this.nextElementSibling.style.display='flex';" />
          <div style="display:none;" class="w-full h-full bg-slate-100 text-slate-800 font-mono text-[10px] font-bold items-center justify-center select-none">
            ${{initials}}
          </div>
        </div>
      `;
    }}

    function formatMultiple(v) {{
      if (v === null || v === undefined) return 'N/D';
      return formatNumberBR(v, 2, 'x');
    }}

    // HIERARQUIA UNIVERSAL DE CORES SEMÂNTICAS (VERDE, VERMELHO, AMARELO, AZUL)
    function getColorSpread(val) {{
      if (val === null || val === undefined) return 'text-slate-500';
      if (val >= 2.0) return 'text-emerald-700 font-bold';
      if (val >= 0.0) return 'text-amber-800 font-semibold';
      return 'text-rose-700 font-bold';
    }}

    function getColorRoic(val, isFin = false) {{
      if (isFin) return 'text-slate-400 font-normal';
      if (val === null || val === undefined) return 'text-slate-500';
      const num = Math.abs(val) < 2.0 ? val * 100 : val;
      if (num >= 15.0) return 'text-emerald-700 font-bold';
      if (num >= 8.0) return 'text-slate-700 font-medium';
      if (num >= 0.0) return 'text-amber-800 font-medium';
      return 'text-rose-700 font-bold';
    }}

    function getColorRoe(val) {{
      if (val === null || val === undefined) return 'text-slate-500';
      const num = Math.abs(val) < 2.0 ? val * 100 : val;
      if (num >= 15.0) return 'text-emerald-700 font-bold';
      if (num >= 8.0) return 'text-slate-700 font-medium';
      if (num >= 0.0) return 'text-amber-800 font-medium';
      return 'text-rose-700 font-bold';
    }}

    function getColorPl(val) {{
      if (val === null || val === undefined) return 'text-slate-500';
      if (val < 0) return 'text-rose-700 font-bold';
      if (val <= 12.0) return 'text-emerald-800 font-semibold';
      if (val <= 22.0) return 'text-slate-700 font-medium';
      return 'text-amber-800 font-medium';
    }}

    function getColorDy(val) {{
      if (val === null || val === undefined) return 'text-slate-500';
      const num = Math.abs(val) < 2.0 ? val * 100 : val;
      if (num >= 6.0) return 'text-emerald-700 font-bold';
      if (num >= 3.0) return 'text-slate-700 font-medium';
      if (num > 0) return 'text-slate-600 font-normal';
      return 'text-slate-500';
    }}

    function getColorDebt(val, isFin = false) {{
      if (isFin) return 'text-indigo-800 font-medium';
      if (val === null || val === undefined) return 'text-slate-500';
      if (val < 0) return 'text-emerald-800 font-semibold';
      if (val <= 1.5) return 'text-emerald-800 font-semibold';
      if (val <= 2.7) return 'text-amber-800 font-medium';
      return 'text-rose-700 font-bold';
    }}

    function getColorMrgLiq(val) {{
      if (val === null || val === undefined) return 'text-slate-500';
      const num = Math.abs(val) < 2.0 ? val * 100 : val;
      if (num >= 12.0) return 'text-emerald-800 font-semibold';
      if (num >= 4.0) return 'text-slate-700 font-medium';
      if (num >= 0) return 'text-amber-800 font-medium';
      return 'text-rose-700 font-bold';
    }}

    function getColorAcidTest(val) {{
      if (val === null || val === undefined) return 'text-slate-500';
      const num = Math.abs(val) < 2.0 ? val * 100 : val;
      if (num >= 75.0) return 'text-emerald-800 font-semibold';
      if (num >= 60.0) return 'text-amber-800 font-medium';
      return 'text-rose-700 font-bold';
    }}

    // =========================================================================
    // PREDICADOS UNIFICADOS DE FILTRAGEM CFA / MUNGER (100% BLINDADOS CONTRA VALUE TRAPS)
    // =========================================================================
    function isNetCashStock(s) {{
      if (!s || s.ticker === 'RCSL4' || s.ticker === 'IRBR3') return false;
      const qs = Number(s.quality_score || 0);
      if (qs < 53.5) return false;
      if (!s.pl || s.pl <= 0) return false;
      const roeNum = Number(s.roe || 0);
      const roicNum = Number(s.roic || 0);
      if (roeNum < 0.115 && roicNum < 0.12) return false;
      const h5 = s.historical_5y || {{}};
      if (h5.is_all_profitable === false) return false;
      const det = s.details || {{}};
      const dl = (det.divida_liquida !== null && det.divida_liquida !== undefined) ? Number(det.divida_liquida) : null;
      const dle = (s.div_liq_ebitda !== null && s.div_liq_ebitda !== undefined) ? Number(s.div_liq_ebitda) : null;
      if (s.is_financial) {{
        // Seguradoras, Bolsas (B3) e Gestoras que operam com Dívida Zero e Caixa Livre positivo
        return dl !== null && dl <= 0 && qs >= 65.0 && roeNum >= 0.15;
      }}
      if (dl !== null && dl < 0 && (dle === null || dle <= 0.05)) return true;
      // Empresas de alta qualidade cujo único passivo residual é arrendamento IFRS-16 (≤ 0,12x EBITDA)
      if (qs >= 75.0 && dle !== null && dle <= 0.12 && dl !== null && dl >= 0) return true;
      return false;
    }}

    function isConsistentDividendStock(s) {{
      if (!s || s.div_yield === null || s.div_yield <= 0 || s.div_yield > 0.22) return false;
      if ((s.quality_score || 0) < 65.0) return false;
      if (!s.pl || s.pl < 3.0 || s.pl > 16.5) return false;
      if (!s.roe || s.roe < 0.11) return false;
      
      const h5 = s.historical_5y || {{}};
      if (h5.is_all_profitable === false) return false;
      const dy5a = Number(h5.dy_medio_5a || 0);
      const dyAnos = Number(h5.dy_anos_acima_6 || 0);
      
      // Proventos consistentes: DY atual robusto (≥5.8%) com média 5A sólida (≥5.0%), OU média 5A superior (≥5.8%) com yield atual resiliente (≥4.8%)
      const isDyOk = (s.div_yield >= 0.058 && dy5a >= 0.050) || (dy5a >= 0.058 && s.div_yield >= 0.048);
      if (!isDyOk) return false;
      if (dyAnos < 2) return false;

      const isFin = !!s.is_financial;
      const dle = (s.div_liq_ebitda !== null && s.div_liq_ebitda !== undefined) ? Number(s.div_liq_ebitda) : null;
      const secStr = `${{s.setor || ''}} ${{s.subsetor || ''}}`.toLowerCase();
      const isUtil = secStr.includes('energia') || secStr.includes('saneamento') || secStr.includes('água') || secStr.includes('telecom');
      const det = s.details || {{}};
      const dl = (det.divida_liquida !== null && det.divida_liquida !== undefined) ? Number(det.divida_liquida) : null;
      const isNetCash = (dl !== null && dl < 0) && (dle !== null && dle <= 0.05);

      if (!isFin) {{
        const maxDle = (isUtil && (s.quality_score || 0) >= 68.0) ? 5.2 : 2.5;
        if (dle !== null && dle > maxDle) return false;
      }}

      const p = s.payout_implicito;
      if (p !== null && p !== undefined) {{
        const pNum = Number(p);
        if (pNum < 18.0) return false;
        // Empresas com dívida zero/caixa líquido, financeiras ou baixa alavancagem (<1.5x) distribuem reservas com sustentabilidade até 125%
        const maxP = (isFin || isNetCash || (dle !== null && dle <= 1.5) || isUtil) ? 125.0 : 95.0;
        if (pNum > maxP) return false;
      }}

      return true;
    }}

    function matchesFilter(s, f) {{
      if (!f || f === 'ALL') return true;
      if (f === 'IBOV') return !!s.is_ibov;
      if (f === 'TIER1' || f === 'CAT_TIER1') return (s.quality_score || 0) >= 80.0 && (!s.historical_5y || s.historical_5y.is_all_profitable !== false);
      if (f === 'DIVIDENDS' || f === 'CAT_DIVIDENDS') return isConsistentDividendStock(s);
      if (f === 'NET_CASH' || f === 'CAT_NET_CASH') return isNetCashStock(s);
      if (f === 'CAT_DISCOUNT') {{
        const h5 = s.historical_5y || {{}};
        const pl5a = Number(h5.pl_medio_5a || 0);
        const qs = Number(s.quality_score || 0);
        const pl = s.pl !== null && s.pl !== undefined ? Number(s.pl) : 0;
        const roe = Number(s.roe || 0);
        if (qs < 65.0 || pl < 3.0 || pl > 12.0 || roe < 0.11 || h5.is_all_profitable === false) return false;
        if (!s.is_financial && s.div_liq_ebitda !== null && s.div_liq_ebitda !== undefined) {{
          const secStr = `${{s.setor || ''}} ${{s.subsetor || ''}}`.toLowerCase();
          const isUtil = secStr.includes('energia') || secStr.includes('saneamento') || secStr.includes('água') || secStr.includes('telecom');
          const maxDle = (isUtil && qs >= 68.0) ? 5.2 : 2.5;
          if (Number(s.div_liq_ebitda) > maxDle) return false;
        }}
        // Se P/L <= 9,5x já é barganha absoluta; se entre 9,5x e 12x, precisa estar abaixo/próximo da média de 5A
        if (pl > 9.5 && pl5a > 0 && pl > pl5a * 1.10) return false;
        return (s.entry_tag === 'ASSIMETRIA_FAVORAVEL' || s.entry_tag === 'DESCONTO_MOAT' || (pl <= 9.0 && qs >= 70.0));
      }}
      if (f === 'CAT_MOAT_EXPANSION') {{
        const h5 = s.historical_5y || {{}};
        const delta = Number(h5.score_delta_5y || 0);
        const cLucro = Number(h5.cagr_lucro_pct || 0);
        const cRec = Number(h5.cagr_receita_pct || 0);
        const cPl = Number(h5.cagr_patrimonio_pct || 0);
        const roe = Number(s.roe || 0);
        return (s.quality_score || 0) >= 65.0 && roe >= 0.12 && h5.is_all_profitable !== false && delta >= 1.5 && cLucro >= 6.0 && (cPl >= 3.0 || (cRec >= 5.0 && roe >= 0.15));
      }}
      if (f === 'CAT_DESCONTO_MOAT') {{
        const h5 = s.historical_5y || {{}};
        const qs = Number(s.quality_score || 0);
        const pl = s.pl !== null && s.pl !== undefined ? Number(s.pl) : 0;
        const roe = Number(s.roe || 0);
        const roic = Number(s.roic || 0);
        const cLucro = Number(h5.cagr_lucro_pct || 0);
        const cRec = Number(h5.cagr_receita_pct || 0);
        return qs >= 73.5 && pl >= 4.5 && pl <= 17.5 && (s.entry_tag === 'ASSIMETRIA_FAVORAVEL' || s.entry_tag === 'DESCONTO_MOAT' || s.entry_tag === 'PRECO_JUSTO') && (roe >= 0.15 || roic >= 0.15) && h5.is_all_profitable !== false && cLucro >= 6.5 && cRec >= 5.0;
      }}
      if (f === 'CAT_GRAHAM') {{
        const h5 = s.historical_5y || {{}};
        const det = s.details || {{}};
        const lpa = Number(det.lpa || 0);
        const vpa = Number(det.vpa || 0);
        const cot = Number(s.cotacao || 0);
        const qs = Number(s.quality_score || 0);
        if (lpa <= 0 || vpa <= 0 || cot <= 0 || qs < 65.0 || (s.roe || 0) < 0.11 || h5.is_all_profitable === false) return false;
        if (!s.is_financial && s.div_liq_ebitda !== null && s.div_liq_ebitda !== undefined) {{
          const secStr = `${{s.setor || ''}} ${{s.subsetor || ''}}`.toLowerCase();
          const isUtil = secStr.includes('energia') || secStr.includes('saneamento') || secStr.includes('água') || secStr.includes('telecom');
          const maxDle = (isUtil && qs >= 68.0) ? 5.2 : 2.5;
          if (Number(s.div_liq_ebitda) > maxDle) return false;
        }}
        const vi = Math.sqrt(22.5 * lpa * vpa);
        const pl5a = Number(h5.pl_medio_5a || 0);
        const pl = Number(s.pl || 0);
        return vi >= cot * 1.15 && (pl <= 9.5 || pl5a <= 0 || pl <= pl5a * 1.10);
      }}
      if (f === 'CAT_MOAT_EROSION') {{
        const qs = Number(s.quality_score || 0);
        if (qs >= 68.0) return false;
        const h5 = s.historical_5y || {{}};
        const delta = Number(h5.score_delta_5y || 0);
        if (delta > -4.0) return false;
        const cLucro = Number(h5.cagr_lucro_pct || 0);
        const roe = Number(s.roe || 0);
        if (h5.is_all_profitable !== false && cLucro > 2.0) return false;
        return (cLucro <= 0 || roe < 0.12 || h5.is_all_profitable === false);
      }}
      if (f === 'CAT_HIGH_DEBT') {{
        if (s.is_financial || s.div_liq_ebitda === null || s.div_liq_ebitda === undefined) return false;
        const dle = Number(s.div_liq_ebitda);
        const qs = Number(s.quality_score || 0);
        const roe = Number(s.roe || 0);
        const secStr = `${{s.setor || ''}} ${{s.subsetor || ''}}`.toLowerCase();
        const isUtil = secStr.includes('energia') || secStr.includes('saneamento') || secStr.includes('água') || secStr.includes('telecom');
        if (isUtil && qs >= 68.0 && roe >= 0.11 && dle <= 5.2) return false;
        return dle > 2.5;
      }}
      if (f === 'QUAD_Q1') return (s.quality_score || 0) >= 75 && (s.pl !== null && s.pl > 0 && s.pl <= 14.0);
      if (f === 'QUAD_Q2') return (s.quality_score || 0) >= 75 && (s.pl !== null && s.pl > 14.0);
      if (f === 'QUAD_Q3') return (s.quality_score || 0) < 75 && (s.pl !== null && s.pl > 0 && s.pl <= 14.0);
      if (f === 'QUAD_Q4') return (s.quality_score || 0) < 75 && (s.pl !== null && s.pl > 14.0);
      if (f === 'QUAD_ABOVE' || f === 'QUAD_FILE' || f === 'QUAD_BARGAIN') {{
        if (!s.pl || s.pl <= 0) return false;
        return s.pl < calcAdjustedFairPL(s);
      }}
      if (f === 'QUAD_BELOW' || f === 'QUAD_EXPENSIVE' || f === 'QUAD_TRAP') {{
        if (!s.pl || s.pl <= 0) return true;
        return s.pl >= calcAdjustedFairPL(s);
      }}
      if (f.startsWith('CAT_')) {{
        const cats = getStockCategories(s);
        return cats.some(c => c.id === f);
      }}
      return true;
    }}

    function getFilteredStocks() {{
      const requireRecurring = document.getElementById('chkFilterDistortions') ? document.getElementById('chkFilterDistortions').checked : false;
      const requireAcidTest = document.getElementById('chkAcidTest') ? document.getElementById('chkAcidTest').checked : false;

      return APP_DATA.stocks.filter(s => {{
        // Base institucional: apenas universo líquido e com balanço em dia
        if (!s.is_liquid_1m || !s.is_latest_balanco) return false;

        if (requireRecurring && s.is_distorted) return false;
        if (requireAcidTest) {{
          if (s.is_financial) {{
            if (!s.roe || s.roe < 0.15) return false;
          }} else {{
            if (s.capital_intensity === null || s.capital_intensity === undefined || s.capital_intensity < 0.75) return false;
          }}
        }}

        // Filtro Setorial
        if (currentSector !== 'ALL' && s.setor !== currentSector) return false;

        // Busca por texto
        if (searchQuery) {{
          const q = searchQuery.toLowerCase();
          const match = s.ticker.toLowerCase().includes(q) || s.empresa.toLowerCase().includes(q) || s.setor.toLowerCase().includes(q);
          if (!match) return false;
        }}

        // Interseção cumulativa (AND): se houver filtros ativos, precisa atender a TODOS
        if (activeFilters.size > 0) {{
          for (const f of activeFilters) {{
            if (!matchesFilter(s, f)) return false;
          }}
          return true;
        }}

        // Fallback para currentFilter único
        if (currentFilter && currentFilter !== 'ALL' && currentFilter !== 'MULTI') {{
          return matchesFilter(s, currentFilter);
        }}

        return true;
      }});
    }}

    // Rótulos e Categorias Institucionais Munger da Ação (Sem Exclusão Mútua Indevida)
    function getStockCategories(s) {{
      const cats = [];
      if (!s) return cats;

      const det = s.details || {{}};
      const dl = (det.divida_liquida !== null && det.divida_liquida !== undefined) ? Number(det.divida_liquida) : null;
      const dle = (s.div_liq_ebitda !== null && s.div_liq_ebitda !== undefined) ? Number(s.div_liq_ebitda) : null;
      const isNetCash = isNetCashStock(s);
      const rVal = Number(s.roic || 0);
      const eVal = Number(s.roe || 0);

      // 1. GRUPO: QUALIDADE & BALANÇO
      if (s.is_financial) {{
        cats.push({{
          id: 'CAT_FINANCIAL',
          group: 'QUALIDADE',
          label: 'Intermediação Financeira (Bancos & Seguros)',
          shortLabel: 'Bancos / Finanças',
          ledClass: 'bg-indigo-500',
          bgClass: 'bg-indigo-50/90 text-indigo-950 border border-indigo-200/90 font-medium'
        }});
        if (isNetCash) {{
          cats.push({{
            id: 'CAT_NET_CASH',
            group: 'QUALIDADE',
            label: 'Caixa Líquido (Dívida Zero)',
            shortLabel: 'Caixa Líquido',
            ledClass: 'bg-emerald-500',
            bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300/90 font-medium'
          }});
        }}
      }} else {{
        // Regra 2: Alerta Crítico de Alavancagem (Caso VVEO3, ROMI3, etc.)
        const isCriticalDebt = dle !== null && (s.quality_score <= 45.5 || eVal < 0.08 || (s.pl !== null && s.pl < 0)) && (dle >= 3.5 || (dle >= 2.5 && (eVal < 0 || (s.pl !== null && s.pl < 0))));
        if (isCriticalDebt) {{
          cats.push({{
            id: 'CAT_CRITICAL_LEVERAGE',
            group: 'QUALIDADE',
            label: 'Risco de Alavancagem • Pressão no Balanço',
            shortLabel: 'Risco Alavancagem',
            ledClass: 'bg-rose-600',
            bgClass: 'bg-rose-100/90 text-rose-950 border border-rose-300 font-bold'
          }});
        }}

        // Regra 4: Compounder Premium (Caso WEGE3)
        const isSafeDebt = isNetCash || (dle !== null && dle < 0.5);
        const isEliteCompounder = (s.quality_score >= 82.0) && (rVal >= 0.20) && isSafeDebt && (s.pl !== null && s.pl > 20.0);
        if (isEliteCompounder) {{
          cats.push({{
            id: 'CAT_ELITE_COMPOUNDER',
            group: 'QUALIDADE',
            label: 'Compounder Premium • Qualidade Extrema',
            shortLabel: 'Compounder Premium',
            ledClass: 'bg-purple-600',
            bgClass: 'bg-purple-50/90 text-purple-950 border border-purple-300/90 font-medium'
          }});
        }}

        // Diagnóstico de Caixa Líquido Estrutural (ROIC > ROE + 3%) e Caixa Líquido Geral (Não-Excludentes!)
        if (isNetCash && (rVal > eVal + 0.03)) {{
          cats.push({{
            id: 'CAT_NET_CASH_STRUCT',
            group: 'QUALIDADE',
            label: 'Caixa Líquido Estrutural (ROIC > ROE)',
            shortLabel: 'Caixa Líq. Estrutural',
            ledClass: 'bg-emerald-500',
            bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300/90 font-medium'
          }});
        }}
        if (isNetCash) {{
          cats.push({{
            id: 'CAT_NET_CASH',
            group: 'QUALIDADE',
            label: 'Caixa Líquido (Dívida Zero)',
            shortLabel: 'Caixa Líquido',
            ledClass: 'bg-emerald-500',
            bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300/90 font-medium'
          }});
        }} else if (matchesFilter(s, 'CAT_HIGH_DEBT')) {{
          cats.push({{
            id: 'CAT_HIGH_DEBT',
            group: 'QUALIDADE',
            label: 'Alavancagem Alta (> 2,5x EBITDA)',
            shortLabel: 'Alavancagem Alta',
            ledClass: 'bg-rose-500',
            bgClass: 'bg-rose-50/90 text-rose-950 border border-rose-300/90 font-medium'
          }});
        }} else if (dle !== null && dle <= 1.8) {{
          cats.push({{
            id: 'CAT_BALANCED_DEBT',
            group: 'QUALIDADE',
            label: 'Dívida Equilibrada (≤ 1,8x EBITDA)',
            shortLabel: 'Dívida Equilibrada',
            ledClass: 'bg-slate-400',
            bgClass: 'bg-slate-100/90 text-slate-800 border border-slate-300/90 font-medium'
          }});
        }}

        // Operação Positiva • Pressão Financeira (Caso RAPT4 / USIM3)
        const evEbVal = (s.ev_ebitda !== null && s.ev_ebitda !== undefined) ? Number(s.ev_ebitda) : null;
        if (rVal >= 0.08 && evEbVal !== null && evEbVal > 0 && evEbVal <= 10.0 && (eVal < 0 || (s.pl !== null && s.pl < 0)) && !isCriticalDebt) {{
          cats.push({{
            id: 'CAT_OP_POSITIVE_DEBT_PRESSURE',
            group: 'QUALIDADE',
            label: 'Operação Positiva • Pressão Financeira',
            shortLabel: 'Operação Positiva • Pressão Fin.',
            ledClass: 'bg-amber-500',
            bgClass: 'bg-amber-50/90 text-amber-950 border border-amber-300/90 font-medium'
          }});
        }}
      }}

      // Regra 3: Tags Contextuais de Qualidade Setorial (Cíclicas, Incorporadoras)
      const cyclicalSectors = new Set(["Mineração", "Siderurgia e Metalurgia", "Petróleo, Gás e Biocombustíveis", "Material de Transporte", "Máquinas e Equipamentos"]);
      const cyclicalTickers = new Set(["VALE3", "RECV3", "POMO4", "POMO3", "ROMI3", "GOAU4", "GOAU3", "GGBR4", "GGBR3", "CSNA3", "USIM3", "USIM5", "PRIO3", "BRAV3", "PETR3", "PETR4", "TUPY3", "FESA4", "CBAV3", "KEPL3", "RAPT4", "FRAS3"]);
      if (cyclicalSectors.has(s.setor) || cyclicalTickers.has(s.ticker)) {{
        cats.push({{
          id: 'CAT_CYCLICAL_CAPEX',
          group: 'QUALIDADE',
          label: 'Negócio Cíclico / Intensivo em Capex',
          shortLabel: 'Cíclico • Capex',
          ledClass: 'bg-slate-500',
          bgClass: 'bg-slate-100/90 text-slate-800 border border-slate-300/90 font-medium'
        }});
      }}

      const reTickers = new Set(["LAVV3", "CYRE3", "DIRR3", "MRVE3", "EZTC3", "TEND3", "CURY3", "PLPL3", "JHSF3", "EVEN3", "TRIS3", "HBOR3", "MTRE3", "MELK3"]);
      if ((s.setor === "Construção Civil" && (s.subsetor || "").includes("Incorpora")) || reTickers.has(s.ticker)) {{
        cats.push({{
          id: 'CAT_REAL_ESTATE_POC',
          group: 'QUALIDADE',
          label: 'Contabilidade POC • Ciclo Imobiliário',
          shortLabel: 'Contabilidade POC',
          ledClass: 'bg-indigo-500',
          bgClass: 'bg-indigo-50/90 text-indigo-950 border border-indigo-200/90 font-medium'
        }});
      }}

      // Qualidade: Tier 1 & Super ROIC (Exige Score >= 65, P/L > 0 e ROE >= 14% para Super ROIC!)
      if ((s.quality_score || 0) >= 80.0) {{
        cats.push({{
          id: 'CAT_TIER1',
          group: 'QUALIDADE',
          label: 'Wide Moat (Tier 1)',
          shortLabel: 'Tier 1 (Wide Moat)',
          ledClass: 'bg-emerald-500',
          bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300/90 font-medium'
        }});
      }}
      if ((s.quality_score || 0) >= 65.0 && s.pl && s.pl > 0 && (s.roe || 0) >= 0.14 && ((!s.is_financial && s.roic !== null && s.roic >= 0.18) || (s.is_financial && (s.roe || 0) >= 0.18))) {{
        cats.push({{
          id: 'CAT_HIGH_ROIC',
          group: 'QUALIDADE',
          label: 'Super ROIC (≥ 18%)',
          shortLabel: 'Super ROIC ≥ 18%',
          ledClass: 'bg-emerald-500',
          bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300/90 font-medium'
        }});
      }}

      if ((s.quality_score || 0) >= 65.0 && (s.roe || 0) >= 0.12 && !s.is_distorted && s.historical_5y && s.historical_5y.is_all_profitable) {{
        cats.push({{
          id: 'CAT_CLEAN_EARNINGS',
          group: 'QUALIDADE',
          label: 'Lucro Limpo & Recorrente (5 Anos)',
          shortLabel: 'Lucro Limpo 5A',
          ledClass: 'bg-teal-500',
          bgClass: 'bg-teal-50/90 text-teal-950 border border-teal-300/90 font-medium'
        }});
      }}

      // Novas Categorias de Evolução Histórica 5 Anos (Score Moat & Patrimônio Líquido)
      const h5 = s.historical_5y || {{}};
      const scoreDelta5y = (h5.score_delta_5y !== undefined && h5.score_delta_5y !== null) ? Number(h5.score_delta_5y) : 0;
      const cagrPl5y = (h5.cagr_patrimonio_pct !== undefined && h5.cagr_patrimonio_pct !== null) ? Number(h5.cagr_patrimonio_pct) : 0;
      const hasPositiveRecentProfit = !!(h5.lucro_liquido && h5.lucro_liquido.length > 0 && h5.lucro_liquido[h5.lucro_liquido.length - 1] > 0);

      if (matchesFilter(s, 'CAT_MOAT_EXPANSION')) {{
        cats.push({{
          id: 'CAT_MOAT_EXPANSION',
          group: 'QUALIDADE',
          label: 'Fosso & Lucro em Expansão 5A',
          shortLabel: 'Fosso em Expansão 5A',
          ledClass: 'bg-emerald-500',
          bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300/90 font-medium'
        }});
      }}

      if ((s.quality_score || 0) >= 65.0 && cagrPl5y >= 8.0 && h5.is_all_profitable) {{
        cats.push({{
          id: 'CAT_BOOK_COMPOUNDER',
          group: 'QUALIDADE',
          label: 'Acúmulo Patrimonial • Bola de Neve (PL ≥ 8% a.a.)',
          shortLabel: 'Acúmulo Patrimonial 5A',
          ledClass: 'bg-teal-500',
          bgClass: 'bg-teal-50/90 text-teal-950 border border-teal-300/90 font-medium'
        }});
      }}

      if (matchesFilter(s, 'CAT_MOAT_EROSION')) {{
        cats.push({{
          id: 'CAT_MOAT_EROSION',
          group: 'QUALIDADE',
          label: 'Alerta: Fosso em Erosão (Queda 5A)',
          shortLabel: 'Fosso em Erosão 5A',
          ledClass: 'bg-rose-500',
          bgClass: 'bg-rose-50/90 text-rose-950 border border-rose-300/90 font-medium'
        }});
      }}

      if (s.is_distorted) {{
        cats.push({{
          id: 'CAT_DISTORTION',
          group: 'QUALIDADE',
          label: 'Distorção Contábil / One-Off',
          shortLabel: 'Distorção One-off',
          ledClass: 'bg-amber-500',
          bgClass: 'bg-amber-50/90 text-amber-950 border border-amber-300/90 font-medium'
        }});
      }}

      // 2. GRUPO: VALUATION & MOMENTO
      const lpa = (det.lpa) ? Number(det.lpa) : null;
      const vpa = (det.vpa) ? Number(det.vpa) : null;
      const cot = Number(s.cotacao);
      const rValNum = Number(s.roic || 0);
      const eValNum = Number(s.roe || 0);
      const dlValNum = dl;
      const isNetCashVal = isNetCash;
      let mcapNum = det.valor_mercado ? Number(det.valor_mercado) : null;
      if (!mcapNum && cot > 0 && det.nro_acoes) {{
        mcapNum = cot * Number(det.nro_acoes);
      }}
      const dispNum = det.disponibilidades ? Number(det.disponibilidades) : 0;
      const cashRatioVal = (mcapNum && dlValNum !== null && dlValNum < 0) ? (-dlValNum / mcapNum) : 0;
      const dispRatioVal = mcapNum ? (dispNum / mcapNum) : 0;
      const evebValNum = (s.ev_ebitda !== null && s.ev_ebitda !== undefined) ? Number(s.ev_ebitda) : null;

      // Regra 1: Forte Caixa Líquido • Olhar EV/EBITDA (Exige isNetCashVal auditado e Score >= 60)
      const isStrongCashEv = !s.is_financial && isNetCashVal && (
        (cashRatioVal >= 0.10 || dispRatioVal >= 0.15) ||
        (evebValNum !== null && evebValNum > 0 && evebValNum <= 6.0)
      );
      if (isStrongCashEv) {{
        cats.push({{
          id: 'CAT_STRONG_NET_CASH_EV',
          group: 'VALUATION',
          label: 'Forte Caixa Líquido • Olhar EV/EBITDA',
          shortLabel: 'Caixa Forte • EV/EBITDA',
          ledClass: 'bg-emerald-500',
          bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300/90 font-medium'
        }});
      }}

      // Regra 3: Holding • Desconto Estrutural (Casos GOAU4, ITSA4, BRAP4)
      const holdingTickers = new Set(["GOAU4", "GOAU3", "ITSA4", "ITSA3", "BRAP4", "BRAP3", "SIMH3", "CSAN3", "ALUP11"]);
      if (holdingTickers.has(s.ticker)) {{
        cats.push({{
          id: 'CAT_HOLDING_DISCOUNT',
          group: 'VALUATION',
          label: 'Holding • Desconto Estrutural',
          shortLabel: 'Holding • Desconto Estrutural',
          ledClass: 'bg-purple-500',
          bgClass: 'bg-purple-50/90 text-purple-950 border border-purple-200/90 font-medium'
        }});
      }}

      const secStrCat = `${{s.setor || ''}} ${{s.subsetor || ''}}`.toLowerCase();
      const isUtilCat = secStrCat.includes('energia') || secStrCat.includes('saneamento') || secStrCat.includes('água') || secStrCat.includes('telecom');
      const isSafeDebtForVal = s.is_financial || (dle === null) || (dle <= (isUtilCat && (s.quality_score || 0) >= 68.0 ? 3.5 : 2.3));

      if (matchesFilter(s, 'CAT_GRAHAM')) {{
        cats.push({{
          id: 'CAT_GRAHAM',
          group: 'VALUATION',
          label: 'Desconto Graham 5A (Margem > 18%)',
          shortLabel: 'Desconto Graham 5A',
          ledClass: 'bg-cyan-500',
          bgClass: 'bg-cyan-50/90 text-cyan-950 border border-cyan-300 font-bold'
        }});
      }}
      if (s.div_yield && s.div_yield >= 0.06 && s.div_yield <= 0.22 && cot > 0 && (s.quality_score || 0) >= 60.0 && eValNum >= 0.11) {{
        const bazin = (cot * s.div_yield) / 0.06;
        if (bazin > cot * 1.15) {{
          // Regra 4: Trava de Segurança Bazin
          const payoutNum = (s.payout_implicito !== null && s.payout_implicito !== undefined) ? Number(s.payout_implicito) : null;
          const dleNum = dle;
          const isBazinWarning = (payoutNum !== null && payoutNum > 95.0) || (!s.is_financial && dleNum !== null && dleNum > 2.8);
          if (isBazinWarning) {{
            cats.push({{
              id: 'CAT_BAZIN_WARNING',
              group: 'VALUATION',
              label: 'Yield Alto • Atenção ao Payout / Dívida',
              shortLabel: 'Yield Alto • Atenção ao Payout',
              ledClass: 'bg-amber-500',
              bgClass: 'bg-amber-50/90 text-amber-950 border border-amber-300/90 font-medium'
            }});
          }} else {{
            cats.push({{
              id: 'CAT_BAZIN',
              group: 'VALUATION',
              label: 'Referência Décio Bazin (DY 6%)',
              shortLabel: 'Ref. Bazin (DY 6%)',
              ledClass: 'bg-cyan-500',
              bgClass: 'bg-cyan-50/90 text-cyan-950 border border-cyan-300/90 font-medium'
            }});
          }}
        }}
      }}
      if ((s.quality_score || 0) >= 60.0 && eValNum >= 0.105 && isSafeDebtForVal && s.ey_spread !== null && s.ey_spread >= 2.0 && s.pl && s.pl >= 3.0 && s.pl <= 15.0) {{
        cats.push({{
          id: 'CAT_SPREAD_NTNB',
          group: 'VALUATION',
          label: 'Prêmio Real sobre NTN-B (+2% IPCA)',
          shortLabel: 'Prêmio Real NTN-B',
          ledClass: 'bg-cyan-500',
          bgClass: 'bg-cyan-50/90 text-cyan-950 border border-cyan-300/90 font-medium'
        }});
      }}

      // Momento de Resultados (Expansão exige Score >= 60, ROE >= 10,5%, P/L Run-Rate <= 18x e Dívida Saudável)
      if (s.pl && s.pl > 0 && s.pl_run_rate && s.pl_run_rate > 0 && s.run_rate_div_pct !== null && s.run_rate_div_pct !== undefined) {{
        const triLbl = s.tri_balanco ? s.tri_balanco.split(' ')[0] : 'Trimestral';
        if ((s.quality_score || 0) >= 60.0 && eValNum >= 0.105 && isSafeDebtForVal && s.pl_run_rate <= 18.0 && s.run_rate_div_pct >= 15.0 && s.pl_run_rate < s.pl * 0.88) {{
          cats.push({{
            id: 'CAT_EXPANSION',
            group: 'VALUATION',
            label: 'Lucro Acelerando (Expansão ' + triLbl + ')',
            shortLabel: 'Lucro Acelerando',
            ledClass: 'bg-emerald-500',
            bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300/90 font-medium'
          }});
        }} else if (s.run_rate_div_pct <= -20.0 && s.pl_run_rate > s.pl * 1.25) {{
          cats.push({{
            id: 'CAT_DECELERATION',
            group: 'VALUATION',
            label: 'Lucro em Retração (Desaceleração ' + triLbl + ')',
            shortLabel: 'Lucro em Retração',
            ledClass: 'bg-amber-500',
            bgClass: 'bg-amber-50/90 text-amber-950 border border-amber-300/90 font-medium'
          }});
        }}
      }}

      // Proventos & Payout (Bazin Blindado exclusivo p/ Tier 1 e Tier 2: Score >= 65, ROE >= 13,5%, Payout 20-85% e Dívida Segura!)
      const dyVal = Number(s.div_yield || 0);
      const payoutVal = s.payout_implicito !== null && s.payout_implicito !== undefined ? Number(s.payout_implicito) : null;
      const dleVal = dle;
      const isDebtSafe = s.is_financial || isNetCashVal || (dleVal !== null && dleVal <= (isUtilCat && (s.quality_score || 0) >= 70.0 ? 3.3 : 2.0));
      const isPayoutHealthy = payoutVal !== null && payoutVal >= 20.0 && payoutVal <= 85.0;
      const isBazinBlindado = (s.quality_score || 0) >= 65.0 && eValNum >= 0.135 && (dyVal >= 0.07 && dyVal <= 0.20) && isPayoutHealthy && isDebtSafe;

      if (isBazinBlindado) {{
        cats.push({{
          id: 'CAT_BAZIN_ARMORED',
          group: 'VALUATION',
          label: 'Bazin Blindado (DY ≥ 7% • Caixa Seguro)',
          shortLabel: 'Bazin Blindado 🛡️',
          ledClass: 'bg-emerald-600',
          bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300 font-bold'
        }});
      }}
      if (isConsistentDividendStock(s)) {{
        cats.push({{
          id: 'CAT_DIVIDENDS',
          group: 'VALUATION',
          label: 'Vacas Leiteiras 5A (DY ≥ 6% • Consistente)',
          shortLabel: 'Vacas Leiteiras 5A',
          ledClass: 'bg-emerald-500',
          bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300 font-bold'
        }});
      }} else if (s.payout_implicito !== null && s.payout_implicito > 105) {{
        cats.push({{
          id: 'CAT_PAYOUT_RISK',
          group: 'VALUATION',
          label: 'Payout Excessivo (> 100%)',
          shortLabel: 'Payout Elevado',
          ledClass: 'bg-amber-500',
          bgClass: 'bg-amber-50/90 text-amber-950 border border-amber-300/90 font-medium'
        }});
      }}

      if (matchesFilter(s, 'CAT_DISCOUNT')) {{
        cats.push({{
          id: 'CAT_DISCOUNT',
          group: 'VALUATION',
          label: 'Assimetria de Valor 5A (P/L ≤ 11x)',
          shortLabel: 'Assimetria 5A',
          ledClass: 'bg-emerald-500',
          bgClass: 'bg-emerald-50/90 text-emerald-950 border border-emerald-300 font-bold'
        }});
      }}
      if (matchesFilter(s, 'CAT_DESCONTO_MOAT')) {{
        cats.push({{
          id: 'CAT_DESCONTO_MOAT',
          group: 'VALUATION',
          label: 'Compounders a Preço Justo (GARP)',
          shortLabel: 'GARP Compounders',
          ledClass: 'bg-sky-500',
          bgClass: 'bg-sky-50/90 text-sky-950 border border-sky-300 font-bold'
        }});
      }}

      // Risco de Ciclo
      if (s.is_commodity_peak) {{
        cats.push({{
          id: 'CAT_COMMODITY_PEAK',
          group: 'VALUATION',
          label: 'Risco de Ciclo Commodities',
          shortLabel: 'Pico de Ciclo',
          ledClass: 'bg-amber-500',
          bgClass: 'bg-amber-50/90 text-amber-950 border border-amber-300/90 font-medium'
        }});
      }}

      return cats;
    }}

    // Deduplicação visual de pills na linha da tabela para evitar tags redundantes lado a lado
    function getDisplayStockCategories(s) {{
      const all = getStockCategories(s);
      const ids = new Set(all.map(c => c.id));
      return all.filter(c => {{
        if (c.id === 'CAT_NET_CASH' && ids.has('CAT_NET_CASH_STRUCT')) return false;
        if (c.id === 'CAT_DIVIDENDS' && ids.has('CAT_BAZIN_ARMORED')) return false;
        if (c.id === 'CAT_HIGH_DEBT' && ids.has('CAT_CRITICAL_LEVERAGE')) return false;
        if (c.id === 'CAT_HIGH_ROIC' && (ids.has('CAT_TIER1') || ids.has('CAT_ELITE_COMPOUNDER'))) return false;
        return true;
      }});
    }}

    function updateFilterCounts() {{
      const basePool = APP_DATA.stocks.filter(s => {{
        if (!s.is_liquid_1m || !s.is_latest_balanco) return false;
        if (currentSector !== 'ALL' && s.setor !== currentSector) return false;
        return true;
      }});

      const filteredCount = getFilteredStocks().length;
      const elDisp = document.getElementById('displayedCount');
      if (elDisp) elDisp.innerText = filteredCount;
      const elBadge = document.getElementById('tableCountBadge');
      if (elBadge) elBadge.innerText = filteredCount + ' ativos';
      const elCntAll = document.getElementById('cnt-ALL');
      if (elCntAll) elCntAll.innerText = basePool.length;
      const elIbov = document.getElementById('cnt-IBOV'); if (elIbov) elIbov.innerText = basePool.filter(s => s.is_ibov).length;
      const cntUltra = basePool.filter(s => {{
        if ((s.quality_score || 0) < 75 || s.is_distorted || s.is_commodity_peak || s.ey_spread === null || s.ey_spread < 1.5) return false;
        if (s.is_financial) return (s.roe || 0) >= 0.15;
        const dl = s.details ? s.details.divida_liquida : null;
        const dle = s.div_liq_ebitda;
        const isSafeDebt = (dl !== null && dl <= 0) || (dle !== null && dle <= 1.0);
        return s.capital_intensity !== null && s.capital_intensity >= 0.75 && isSafeDebt;
      }}).length;
      const elUltra = document.getElementById('cnt-CAT_ULTRA_CRITIC');
      if (elUltra) elUltra.innerText = cntUltra;
      const sbUltra = document.getElementById('sb-cnt-ultra');
      if (sbUltra) sbUltra.innerText = cntUltra;

      const cntT1 = basePool.filter(s => matchesFilter(s, 'CAT_TIER1')).length;
      const elT1 = document.getElementById('cnt-TIER1');
      if (elT1) elT1.innerText = cntT1;
      const sbT1 = document.getElementById('stat-mat-tier1');
      if (sbT1) sbT1.innerText = cntT1;

      const cntCash = basePool.filter(s => isNetCashStock(s)).length;
      const elCash = document.getElementById('cnt-NET_CASH');
      if (elCash) elCash.innerText = cntCash;
      const sbCash = document.getElementById('stat-mat-cash');
      if (sbCash) sbCash.innerText = cntCash;

      const cntDiv = basePool.filter(s => isConsistentDividendStock(s)).length;
      const elDiv = document.getElementById('cnt-CAT_DIVIDENDS') || document.getElementById('cnt-DIVIDENDS');
      if (elDiv) elDiv.innerText = cntDiv;
      const sbDiv = document.getElementById('sb-cnt-div');
      if (sbDiv) sbDiv.innerText = cntDiv;
      const matDiv = document.getElementById('stat-dividends');
      if (matDiv) matDiv.innerText = cntDiv;

      const cntDiscount = basePool.filter(s => matchesFilter(s, 'CAT_DISCOUNT')).length;
      const elDiscount = document.getElementById('cnt-DISCOUNT');
      if (elDiscount) elDiscount.innerText = cntDiscount;
      const sbDiscount = document.getElementById('stat-mat-discount');
      if (sbDiscount) sbDiscount.innerText = cntDiscount;

      const cntMoatExp = basePool.filter(s => matchesFilter(s, 'CAT_MOAT_EXPANSION')).length;
      const sbExp = document.getElementById('stat-expansion');
      if (sbExp) sbExp.innerText = cntMoatExp;

      const cntDescontoMoat = basePool.filter(s => matchesFilter(s, 'CAT_DESCONTO_MOAT')).length;
      const elDescontoMoat = document.getElementById('stat-mat-desconto-moat');
      if (elDescontoMoat) elDescontoMoat.innerText = cntDescontoMoat;

      const cntGraham = basePool.filter(s => matchesFilter(s, 'CAT_GRAHAM')).length;
      const sbGraham = document.getElementById('sb-cnt-graham');
      if (sbGraham) sbGraham.innerText = cntGraham;

      const sbUniv = document.getElementById('sidebarUniverseCount');
      if (sbUniv) sbUniv.innerText = basePool.length + ' ativos';
      const sbUnivM = document.getElementById('sidebarUniverseCountMobile');
      if (sbUnivM) sbUnivM.innerText = basePool.length;

      const elMatAll = document.getElementById('stat-mat-all');
      if (elMatAll) elMatAll.innerText = basePool.length;

      const elPlotCount = document.getElementById('matrixPlotCount');
      if (elPlotCount) {{
        const plotted = getFilteredStocks().filter(s => s.pl !== null && s.pl > 0 && s.pl <= 35.0).length;
        elPlotCount.innerText = `${{plotted}} / ${{basePool.length}}`;
      }}
      if (typeof updateMatrixFilterButtons === 'function') {{
        updateMatrixFilterButtons();
      }}
    }}

    function updateSectorDropdown() {{
      const select = document.getElementById('sectorSelect');
      if (!select) return;

      const qualified = APP_DATA.stocks.filter(s => {{
        if (!s.is_liquid_1m || !s.is_latest_balanco) return false;
        return true;
      }});

      const counts = {{}};
      qualified.forEach(s => {{
        counts[s.setor] = (counts[s.setor] || 0) + 1;
      }});

      const sortedSectors = Object.keys(counts).sort((a, b) => counts[b] - counts[a]);

      if (currentSector !== 'ALL' && !counts[currentSector]) {{
        currentSector = 'ALL';
      }}

      let html = `<option value="ALL">Todos os Setores (Geral) (${{qualified.length}})</option>`;
      sortedSectors.forEach(sec => {{
        const isSel = (sec === currentSector) ? ' selected' : '';
        html += `<option value="${{sec}}"${{isSel}}>${{sec}} (${{counts[sec]}})</option>`;
      }});
      select.innerHTML = html;
    }}

    function handleSectorChange(val) {{
      currentSector = val;
      render();
    }}

    function toggleGatekeeper() {{
      updateSectorDropdown();
      render();
    }}

    function goToHome() {{
      closeDossierDrawer();
      switchWorkspace('home');
      const ws = document.getElementById('workspaceContainer');
      if (ws) ws.scrollTo({{ top: 0, behavior: 'smooth' }});
      window.scrollTo({{ top: 0, behavior: 'smooth' }});
    }}

    function setFilter(f) {{
      if (!f || f === 'ALL') {{
        activeFilters.clear();
        currentFilter = 'ALL';
      }} else {{
        if (activeFilters.has(f)) {{
          activeFilters.delete(f);
        }} else {{
          activeFilters.add(f);
        }}
        currentFilter = activeFilters.size === 0 ? 'ALL' : (activeFilters.size === 1 ? Array.from(activeFilters)[0] : 'MULTI');
      }}
      updateFilterButtonsVisualState();
      renderActiveFilterChips();
      render();
    }}

    function removeFilter(f) {{
      activeFilters.delete(f);
      currentFilter = activeFilters.size === 0 ? 'ALL' : (activeFilters.size === 1 ? Array.from(activeFilters)[0] : 'MULTI');
      updateFilterButtonsVisualState();
      renderActiveFilterChips();
      render();
    }}

    function clearAllScannerFilters() {{
      activeFilters.clear();
      currentFilter = 'ALL';
      currentSector = 'ALL';
      searchQuery = '';
      const inp = document.getElementById('searchInput');
      if (inp) inp.value = '';
      const sSec = document.getElementById('sectorSelect');
      if (sSec) sSec.value = 'ALL';
      updateFilterButtonsVisualState();
      renderActiveFilterChips();
      render();
    }}

    function updateFilterButtonsVisualState() {{
      const btnAll = document.getElementById('flt-ALL');
      if (btnAll) {{
        if (activeFilters.size === 0) {{
          btnAll.classList.add('active');
        }} else {{
          btnAll.classList.remove('active');
        }}
      }}

      const presetIds = ['IBOV', 'CAT_TIER1', 'CAT_DIVIDENDS', 'CAT_DISCOUNT'];
      presetIds.forEach(id => {{
        const btn = document.getElementById('flt-' + id);
        if (btn) {{
          if (activeFilters.has(id)) {{
            btn.classList.add('active');
          }} else {{
            btn.classList.remove('active');
          }}
        }}
      }});

      const secSel = document.getElementById('secondaryCategorySelect');
      if (secSel) {{
        if (activeFilters.size === 1) {{
          const single = Array.from(activeFilters)[0];
          const hasOpt = Array.from(secSel.options).some(o => o.value === single);
          secSel.value = hasOpt ? single : '';
        }} else {{
          secSel.value = '';
        }}
      }}
    }}

    function handleSearch() {{
      const inp = document.getElementById('searchInput');
      if (inp) handleSearchInput(inp.value);
    }}

    // ==========================================
    // 🔍 BUSCA PREDITIVA COM AUTOCOMPLETE FLUTUANTE
    // ==========================================
    let searchHighlightedIndex = -1;
    let currentSearchResults = [];

    function handleSearchInput(val) {{
      searchQuery = val.trim();
      const dd = document.getElementById('searchDropdown');
      if (!val || val.trim().length === 0) {{
        currentSearchResults = APP_DATA.stocks
          .filter(s => (s.quality_score || 0) >= 75)
          .sort((a, b) => (b.liq_2m || 0) - (a.liq_2m || 0))
          .slice(0, 8);
        searchHighlightedIndex = -1;
        renderSearchDropdown();
        renderActiveFilterChips();
        render();
        return;
      }}

      const q = val.trim().toLowerCase();
      // Classificar e pontuar correspondências
      const scored = APP_DATA.stocks.map(s => {{
        const t = s.ticker.toLowerCase();
        const emp = (s.empresa || '').toLowerCase();
        const set = (s.setor || '').toLowerCase();
        let score = -1;
        if (t === q) score = 1000;
        else if (t.startsWith(q)) score = 500 + (t.length - q.length);
        else if (t.includes(q)) score = 300;
        else if (emp.startsWith(q)) score = 200;
        else if (emp.includes(q)) score = 100;
        else if (set.includes(q)) score = 50;

        if (score > 0) score += (s.quality_score || 0) / 10;
        return {{ stock: s, score }};
      }}).filter(item => item.score > 0)
        .sort((a, b) => b.score - a.score)
        .map(item => item.stock);

      currentSearchResults = scored.slice(0, 8);
      searchHighlightedIndex = currentSearchResults.length > 0 ? 0 : -1;
      renderSearchDropdown();
      renderActiveFilterChips();

      if (currentWorkspace === 'table') {{
        renderTable();
      }}
    }}

    function handleSearchFocus() {{
      const inp = document.getElementById('searchInput');
      if (!inp) return;
      if (inp.value.trim().length > 0) {{
        handleSearchInput(inp.value);
      }} else {{
        currentSearchResults = APP_DATA.stocks
          .filter(s => (s.quality_score || 0) >= 75)
          .sort((a, b) => (b.liq_2m || 0) - (a.liq_2m || 0))
          .slice(0, 8);
        searchHighlightedIndex = -1;
        renderSearchDropdown();
      }}
    }}

    function renderSearchDropdown() {{
      const dd = document.getElementById('searchDropdown');
      if (!dd) return;

      if (currentSearchResults.length === 0) {{
        dd.innerHTML = `
          <div class="p-4 text-center text-xs font-mono text-slate-500">
            <span>🔍</span> Nenhum ativo encontrado para "${{searchQuery}}"
          </div>
        `;
        dd.classList.remove('hidden');
        return;
      }}

      const isDefaultHighlights = !searchQuery || searchQuery.trim().length === 0;

      dd.innerHTML = `
        <div class="p-2 bg-slate-50 border-b border-slate-100 flex items-center justify-between text-[10px] font-mono text-slate-500">
          <span>${{isDefaultHighlights ? '⭐ Destaques em Cobertura' : `${{currentSearchResults.length}} sugestões encontradas`}}</span>
          <span>Navegue com <b>↑</b> <b>↓</b> e <b>Enter</b></span>
        </div>
        ${{currentSearchResults.map((s, idx) => {{
          const isHigh = idx === searchHighlightedIndex;
          const bg = isHigh ? 'bg-emerald-50/90 border-l-4 border-emerald-600' : 'hover:bg-slate-50';
          const tier = s.tier || (s.quality_score >= 80 ? 'Tier 1' : (s.quality_score >= 65 ? 'Tier 2' : (s.quality_score >= 50 ? 'Tier 3' : 'Tier 4')));
          const tierClass = tier === 'Tier 1' 
            ? 'bg-emerald-50 text-emerald-800 border border-emerald-200' 
            : (tier === 'Tier 2' ? 'bg-amber-50 text-amber-800 border border-amber-200' : (tier === 'Tier 3' ? 'bg-slate-100 text-slate-700 border border-slate-200' : 'bg-rose-50 text-rose-700 border border-rose-200'));
          const scoreClass = s.quality_score >= 80 
            ? 'bg-emerald-100 text-emerald-950 border border-emerald-300' 
            : (s.quality_score >= 65 ? 'bg-amber-100 text-amber-950 border border-amber-300' : 'bg-slate-100 text-slate-700 border border-slate-300');
          const plStr = (s.pl && s.pl > 0) ? formatNumberBR(s.pl, 1, 'x') : 'N/D';
          const scoreStr = formatNumberBR(s.quality_score || 0, 1);

          return `
            <div onclick="selectSearchStock('${{s.ticker}}')" class="p-2.5 ${{bg}} transition cursor-pointer flex items-center justify-between select-none">
              <div class="flex items-center gap-2.5 min-w-0">
                ${{getStockLogoHtml(s.ticker, s.empresa, 'w-7 h-7')}}
                <div class="flex flex-col min-w-0">
                  <div class="flex items-center gap-1.5 leading-none">
                    <span class="font-bold text-slate-900 font-mono text-xs">${{s.ticker}}</span>
                    <span class="text-[9px] px-1 py-0.2 rounded font-mono font-bold ${{s.is_latest_balanco ? 'bg-emerald-50 text-emerald-800 border border-emerald-200' : 'bg-slate-100 text-slate-600'}}">${{s.tri_balanco || '2T26'}}</span>
                  </div>
                  <div class="text-[11px] text-slate-700 font-sans font-medium truncate max-w-[150px] mt-0.5">${{s.empresa}}</div>
                  <div class="text-[9px] text-slate-400 font-sans truncate max-w-[150px]">${{s.setor}}</div>
                </div>
              </div>
              <div class="flex flex-col items-end gap-1 flex-shrink-0">
                <div class="flex items-center gap-1.5">
                  <span class="text-[9px] font-mono font-bold px-1.5 py-0.5 rounded ${{tierClass}}">${{tier}}</span>
                  <span class="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded-md ${{scoreClass}} tabular-nums">${{scoreStr}} pts</span>
                </div>
                <div class="text-[10.5px] font-mono text-slate-500 flex items-center gap-2">
                  <span>P/L: <b class="text-slate-900 font-bold tabular-nums">${{plStr}}</b></span>
                  <span class="text-slate-300">•</span>
                  <span class="font-bold text-slate-800 tabular-nums">${{formatCurrency(s.cotacao)}}</span>
                </div>
              </div>
            </div>
          `;
        }}).join('')}}
      `;
      dd.classList.remove('hidden');
    }}

    function handleSearchKeydown(e) {{
      const dd = document.getElementById('searchDropdown');
      if (!dd || dd.classList.contains('hidden') || currentSearchResults.length === 0) {{
        if (e.key === 'Escape') {{
          clearSearchFilter();
          if (dd) dd.classList.add('hidden');
        }}
        return;
      }}

      if (e.key === 'ArrowDown') {{
        e.preventDefault();
        searchHighlightedIndex = (searchHighlightedIndex + 1) % currentSearchResults.length;
        renderSearchDropdown();
      }} else if (e.key === 'ArrowUp') {{
        e.preventDefault();
        searchHighlightedIndex = (searchHighlightedIndex - 1 + currentSearchResults.length) % currentSearchResults.length;
        renderSearchDropdown();
      }} else if (e.key === 'Enter') {{
        e.preventDefault();
        if (searchHighlightedIndex >= 0 && searchHighlightedIndex < currentSearchResults.length) {{
          selectSearchStock(currentSearchResults[searchHighlightedIndex].ticker);
        }}
      }} else if (e.key === 'Escape') {{
        dd.classList.add('hidden');
      }}
    }}

    function selectSearchStock(ticker) {{
      const dd = document.getElementById('searchDropdown');
      if (dd) dd.classList.add('hidden');
      selectTicker(ticker);
      openDossierDrawer(ticker);
    }}

    function clearSearchFilter() {{
      searchQuery = '';
      const inp = document.getElementById('searchInput');
      if (inp) inp.value = '';
      const dd = document.getElementById('searchDropdown');
      if (dd) dd.classList.add('hidden');
      renderActiveFilterChips();
      render();
    }}

    // =========================================================================
    // METADADOS E DESCRIÇÕES DOS FILTROS & CATEGORIAS (BASE COMPLETA)
    // =========================================================================
    const BASE_FILTER_META = {{
      'ALL': {{
        name: 'Universo Geral B3',
        icon: '🌐',
        rationale: 'Todas as empresas da B3 com liquidez diária negociada ≥ R$ 1 Milhão e balanço trimestral mais recente auditado pela CVM.'
      }},
      'IBOV': {{
        name: 'Componentes do Ibovespa',
        icon: '🇧🇷',
        rationale: 'Os ativos de maior liquidez e representatividade no mercado financeiro brasileiro, que compõem a carteira teórica oficial do Ibovespa.'
      }},
      'TIER1': {{
        name: 'Elite Moat (Tier 1)',
        icon: '🏆',
        rationale: 'Empresas de máxima qualidade competitiva: Moat Score ≥ 80, 5/5 anos consecutivos de lucro auditado e rentabilidade sobre capital (ROIC/ROE) de excelência.'
      }},
      'CAT_TIER1': {{
        name: 'Elite Moat (Tier 1)',
        icon: '🏆',
        rationale: 'Empresas de máxima qualidade competitiva: Moat Score ≥ 80, 5/5 anos consecutivos de lucro auditado e rentabilidade sobre capital (ROIC/ROE) de excelência.'
      }},
      'CAT_DISCOUNT': {{
        name: 'Assimetria de Valor 5A',
        icon: '🟢',
        rationale: 'Ações de alta qualidade (Score ≥ 65) negociando com P/L ≤ 11,0x, P/L atual abaixo da média de 5 anos, histórico 5/5 anos lucrativo e spread favorável sobre o custo de oportunidade.'
      }},
      'CAT_DESCONTO_MOAT': {{
        name: 'Compounders a Preço Justo (GARP)',
        icon: '🔵',
        rationale: 'Estratégia GARP (Growth at a Reasonable Price): Score de Qualidade ≥ 74, P/L entre 10x e 17.5x abaixo da curva Munger, ROE ≥ 15% e crescimento consistente de lucro.'
      }},
      'CAT_DIVIDENDS': {{
        name: 'Vacas Leiteiras 5A',
        icon: '💰',
        rationale: 'Dividendos estruturais: DY atual ≥ 5,8% com média 5A ≥ 5,0% (ou média 5A ≥ 5,8% com resiliência atual ≥ 4,8%), pelo menos 2 anos pagando ≥ 5,5%, Score ≥ 65, 5/5 anos de lucros comprovados e balanço saudável.'
      }},
      'DIVIDENDS': {{
        name: 'Vacas Leiteiras 5A',
        icon: '💰',
        rationale: 'Dividendos estruturais: DY atual ≥ 5,8% com média 5A ≥ 5,0% (ou média 5A ≥ 5,8% com resiliência atual ≥ 4,8%), pelo menos 2 anos pagando ≥ 5,5%, Score ≥ 65, 5/5 anos de lucros comprovados e balanço saudável.'
      }},
      'CAT_NET_CASH': {{
        name: 'Fortaleza de Caixa Líquido',
        icon: '🛡️',
        rationale: 'Empresas com Dívida Líquida estritamente negativa (caixa livre supera a dívida total), Score ≥ 65, ROE ≥ 12% e 5/5 anos consecutivos de lucro auditado.'
      }},
      'NET_CASH': {{
        name: 'Fortaleza de Caixa Líquido',
        icon: '🛡️',
        rationale: 'Empresas com Dívida Líquida estritamente negativa (caixa livre supera a dívida total), Score ≥ 65, ROE ≥ 12% e 5/5 anos consecutivos de lucro auditado.'
      }},
      'CAT_MOAT_EXPANSION': {{
        name: 'Fosso & Lucro em Expansão 5A',
        icon: '📈',
        rationale: 'Negócios em aceleração plurianual: Moat Score subindo nos últimos 5 anos (+2,0 pts), CAGR de Lucro Líquido ≥ 8% a.a., CAGR de Patrimônio Líquido ≥ 6% a.a. e 5/5 anos de lucro.'
      }},
      'CAT_3T26': {{
        name: 'Safra 3T26 (Recém-Divulgados CVM)',
        icon: '⚡',
        rationale: 'Companhias que já divulgaram seus demonstrativos financeiros oficiais do 3T26 perante a CVM na temporada atual de resultados.'
      }},
      'CAT_2T26': {{
        name: 'Base 2T26 (Aguardando 3T26)',
        icon: '📄',
        rationale: 'Companhias com balanço vigente do 2T26, dentro do prazo regulatório legal da CVM aguardando a publicação do 3T26.'
      }},
      'CAT_EXPANSION': {{
        name: 'Lucro Acelerando (Expansão Trimestral)',
        icon: '⚡',
        rationale: 'Empresas cujo lucro run-rate anualizado do trimestre mais recente supera em mais de 15% o lucro histórico dos últimos 12 meses (LTM).'
      }},
      'CAT_DECELERATION': {{
        name: 'Lucro em Retração (Desaceleração Trimestral)',
        icon: '⚠️',
        rationale: 'Empresas cujo lucro run-rate anualizado do trimestre mais recente recuou mais de 20% frente à média dos últimos 12 meses.'
      }},
      'CAT_HIGH_DEBT': {{
        name: 'Alerta: Alavancagem Crítica (> 2,5x)',
        icon: '🚨',
        rationale: 'Empresas não-financeiras com relação Dívida Líquida / EBITDA superior a 2,5x sob ambiente de Selic elevada.'
      }},
      'CAT_MOAT_EROSION': {{
        name: 'Alerta: Fosso em Erosão 5A',
        icon: '⚠️',
        rationale: 'Empresas cujo Moat Score encolheu 4,0 pontos ou mais nos últimos 5 anos, sinalizando perda de rentabilidade, compressão de margens ou deterioração de balanço.'
      }},
      'CAT_CLEAN_EARNINGS': {{
        name: 'Lucro Limpo & Recorrente',
        icon: '💎',
        rationale: 'Histórico auditado de 5 anos consecutivos sem prejuízos ou distorções contábeis extraordinárias nos últimos períodos.'
      }},
      'CAT_HIGH_ROIC': {{
        name: 'Super ROIC (≥ 18%)',
        icon: '🏰',
        rationale: 'Retorno sobre o Capital Investido superior a 18%, sinalizando fossos econômicos profundos e capacidade de reinvestimento acelerado.'
      }},
      'CAT_FINANCIAL': {{
        name: 'Intermediação Financeira (Bancos)',
        icon: '🏛️',
        rationale: 'Grandes instituições financeiras com sólida rentabilidade sobre o patrimônio líquido (ROE) e conformidade com o Índice de Basileia.'
      }},
      'CAT_GRAHAM': {{
        name: 'Desconto Graham 5A (Margem > 18%)',
        icon: '📐',
        rationale: 'Ações sendo negociadas com margem de segurança > 18% frente à fórmula clássica de Graham, P/L abaixo da média de 5 anos, Score ≥ 65 e 5/5 anos de lucro.'
      }},
      'CAT_GRAHAM_ALERT': {{
        name: 'Graham c/ Alerta (Possível Não-Recorrente)',
        icon: '⚠️',
        rationale: 'Ativos que atendem à fórmula teórica de Graham, mas possuem ROE muito superior ao ROIC com ROIC modesto ou P/L muito deprimido sob baixo Score de Qualidade.'
      }},
      'CAT_BAZIN_ARMORED': {{
        name: 'Bazin Blindado (DY ≥ 7% • Caixa Seguro)',
        icon: '🛡️',
        rationale: 'Ações com Dividend Yield ≥ 7,0% garantido por Payout saudável (< 85%) e endividamento sob controle (Dívida Líq./EBITDA ≤ 2,2x ou Caixa Líquido). Proventos respaldados por geração real de caixa livre.'
      }},
      'CAT_BAZIN': {{
        name: 'Referência Décio Bazin (DY 6%)',
        icon: '🎯',
        rationale: 'Ações com Dividend Yield sustentável ≥ 6,0% negociando abaixo do preço teto histórico de Bazin.'
      }},
      'CAT_BAZIN_WARNING': {{
        name: 'Yield Alto • Atenção ao Payout',
        icon: '⚠️',
        rationale: 'Dividend Yield elevado (≥ 6%), porém com Payout superior a 95% ou alavancagem financeira acima de 3,0x EBITDA.'
      }},
      'CAT_OP_POSITIVE_DEBT_PRESSURE': {{
        name: 'Operação Positiva • Pressão Financeira',
        icon: '🏭',
        rationale: 'Companhias com operação rentável (ROIC ≥ 8% e EV/EBITDA ≤ 10x), mas com prejuízo contábil recente decorrente de despesas financeiras ou juros da dívida.'
      }},
      'CAT_NET_CASH_STRUCT': {{
        name: 'Caixa Líquido Estrutural',
        icon: '🛡️',
        rationale: 'Companhias com balanço desavancado e dívida líquida negativa, onde o ROIC supera amplamente o ROE contábil sem risco de crédito.'
      }},
      'CAT_SPREAD_NTNB': {{
        name: 'Prêmio Real sobre NTN-B',
        icon: '📈',
        rationale: 'Empresas cujo Earnings Yield (Inverso do P/L) oferece um prêmio real atrativo (spread positivo) acima da taxa real do Tesouro IPCA+.'
      }},
      'CAT_ULTRA_CRITIC': {{
        name: 'Máxima Solvência & Resiliência',
        icon: '🛡️',
        rationale: 'Régua máxima inspirada em Charlie Munger: Moat Score ≥ 75, sem distorções contábeis, ROIC/ROE alto, caixa sólido e spread favorável.'
      }},
      'QUAD_ABOVE': {{
        name: 'Acima da Curva (Desconto Valuation)',
        icon: '✨',
        rationale: 'Ativos cujo múltiplo P/L atual situa-se abaixo da curva teórica de valuation para o seu respectivo Moat Score.'
      }},
      'QUAD_BELOW': {{
        name: 'Abaixo da Curva (Prêmio Valuation)',
        icon: '⚠️',
        rationale: 'Ativos cujo múltiplo P/L atual situa-se acima da curva teórica de referência, negociando com prêmio de múltiplos.'
      }},
      'CAT_CRITICAL_LEVERAGE': {{
        name: 'Risco de Alavancagem • Pressão no Balanço',
        icon: '🚨',
        rationale: 'Empresas não-financeiras com Dívida Líquida / EBITDA ≥ 3,5x ou relação ≥ 2,5x sob prejuízo contábil recente. O Moat Score é limitado preventivamente a 45 pontos (Tier 4).'
      }},
      'CAT_ELITE_COMPOUNDER': {{
        name: 'Compounder Premium • Qualidade Extrema',
        icon: '👑',
        rationale: 'Empresas de altíssima rentabilidade estrutural (Score ≥ 82, ROIC ≥ 20% e balanço desavancado ou com caixa líquido) negociando com prêmio de múltiplos (P/L > 20x). Devem ser avaliadas por reinvestimento e crescimento composto (GARP).'
      }},
      'CAT_STRONG_NET_CASH_EV': {{
        name: 'Forte Caixa Líquido • Olhar EV/EBITDA',
        icon: '💎',
        rationale: 'Empresas cujo caixa líquido ou disponibilidades representam parcela expressiva do valor de mercado (ou EV/EBITDA ≤ 4,5x com dívida líquida negativa). O P/L tradicional distorce a barateza real do ativo.'
      }},
      'CAT_CYCLICAL_CAPEX': {{
        name: 'Negócio Cíclico / Intensivo em Capex',
        icon: '🏭',
        rationale: 'Ativos em setores de commodities, mineração, siderurgia, petróleo ou bens de capital pesados sujeitos a ciclos acentuados de preços e demanda; métricas de P/L e ROIC devem ser avaliadas normalizadas pelo ciclo.'
      }},
      'CAT_REAL_ESTATE_POC': {{
        name: 'Contabilidade POC • Ciclo Imobiliário',
        icon: '🏗️',
        rationale: 'Incorporadoras imobiliárias cujo reconhecimento de receita e lucro segue o método de percentual de conclusão de obra (POC), gerando descasamento natural entre lucro contábil e fluxo de caixa de lançamentos.'
      }},
      'CAT_HOLDING_DISCOUNT': {{
        name: 'Holding • Desconto Estrutural',
        icon: '🏛️',
        rationale: 'Empresas controladoras e holdings puras cujas cotas negociam historicamente com desconto estrutural sobre a soma das partes (SOTP / Net Asset Value).'
      }},
      'CAT_MOAT_EXPANSION': {{
        name: 'Fosso em Expansão (Score Subindo 5A)',
        icon: '📈',
        rationale: 'Empresas de qualidade (Score ≥ 65 e lucro positivo) cujo Moat Quality Score avançou +3,0 pontos ou mais nos últimos 5 anos (2022–2026), refletindo ganho estrutural de ROIC/ROE, margens e solidez.'
      }},
      'CAT_BOOK_COMPOUNDER': {{
        name: 'Acúmulo Patrimonial • Bola de Neve (PL ≥ 8% a.a.)',
        icon: '🏛️',
        rationale: 'Empresas de qualidade (Score ≥ 65) com 5 de 5 anos de lucro positivo e crescimento composto do Patrimônio Líquido (CAGR PL 5A) ≥ 8,0% ao ano via retenção orgânica de lucros.'
      }},
      'CAT_MOAT_EROSION': {{
        name: 'Fosso em Erosão (Queda de Score 5A)',
        icon: '⚠️',
        rationale: 'Alerta preventivo: companhias cujo Moat Quality Score recuou 4,0 pontos ou mais em 5 anos devido à compressão de ROIC/ROE, deterioração de margens ou aumento da alavancagem.'
      }}
    }};

    // ==========================================
    // 🏷️ CHIPS DE FILTRO ATIVO COM LIMPEZA [✕]
    // ==========================================
    function renderActiveFilterChips() {{
      const container = document.getElementById('activeFilterChipsContainer');
      if (!container) return;
      
      const chips = [];

      // Filtros de Categoria (Multi-Filtro Ativo)
      if (activeFilters.size > 0) {{
        activeFilters.forEach(f => {{
          const meta = BASE_FILTER_META[f] || (typeof PORTFOLIO_CATEGORIES !== 'undefined' && PORTFOLIO_CATEGORIES.find(c => c.id === f) ? {{ icon: PORTFOLIO_CATEGORIES.find(c => c.id === f).icon, name: PORTFOLIO_CATEGORIES.find(c => c.id === f).name }} : {{ icon: '🏷️', name: f }});
          chips.push(`
            <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-100 text-emerald-950 font-bold border border-emerald-300 shadow-2xs text-xs">
              <span>${{meta.icon || '🏷️'}}</span>
              <span>${{meta.name || f}}</span>
              <button onclick="removeFilter('${{f}}')" class="hover:bg-emerald-200 text-emerald-800 rounded-full w-4 h-4 inline-flex items-center justify-center text-xs ml-0.5 cursor-pointer" title="Remover este filtro">✕</button>
            </span>
          `);
        }});
      }} else if (currentFilter && currentFilter !== 'ALL' && currentFilter !== 'MULTI') {{
        const meta = BASE_FILTER_META[currentFilter] || {{ icon: '🏷️', name: currentFilter }};
        chips.push(`
          <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-100 text-emerald-950 font-bold border border-emerald-300 shadow-2xs text-xs">
            <span>${{meta.icon || '🏷️'}}</span>
            <span>${{meta.name || currentFilter}}</span>
            <button onclick="setFilter('ALL')" class="hover:bg-emerald-200 text-emerald-800 rounded-full w-4 h-4 inline-flex items-center justify-center text-xs ml-0.5 cursor-pointer" title="Remover filtro">✕</button>
          </span>
        `);
      }}

      // Filtro de Setor
      if (currentSector !== 'ALL') {{
        chips.push(`
          <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-indigo-50 text-indigo-950 font-bold border border-indigo-200 shadow-2xs text-xs">
            <span>🏢</span>
            <span>Setor: ${{currentSector}}</span>
            <button onclick="handleSectorChange('ALL')" class="hover:bg-indigo-100 text-indigo-800 rounded-full w-4 h-4 inline-flex items-center justify-center text-xs ml-0.5 cursor-pointer" title="Remover filtro de setor">✕</button>
          </span>
        `);
      }}

      // Filtro de Busca por Texto
      if (searchQuery) {{
        chips.push(`
          <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-50 text-amber-950 font-bold border border-amber-300 shadow-2xs text-xs">
            <span>🔍</span>
            <span>Busca: "${{searchQuery}}"</span>
            <button onclick="clearSearchFilter()" class="hover:bg-amber-100 text-amber-800 rounded-full w-4 h-4 inline-flex items-center justify-center text-xs ml-0.5 cursor-pointer" title="Limpar busca">✕</button>
          </span>
        `);
      }}

      if (chips.length > 0) {{
        chips.push(`
          <button onclick="clearAllScannerFilters()" class="text-xs font-semibold text-rose-700 hover:text-rose-900 hover:underline px-2 py-1 cursor-pointer flex items-center gap-1">
            <span>✕ Limpar Todos</span>
          </button>
        `);
        container.innerHTML = chips.join('');
        container.classList.remove('hidden');
      }} else {{
        container.innerHTML = '';
        container.classList.add('hidden');
      }}
    }}

    let currentWorkspace = 'home';

    function switchWorkspace(ws) {{
      currentWorkspace = ws;
      const vHome = document.getElementById('view-home');
      const vPortfolios = document.getElementById('view-portfolios');
      const vMatrix = document.getElementById('view-matrix');
      const vTable = document.getElementById('view-table');
      const btnHome = document.getElementById('nav-home');
      const btnPortfolios = document.getElementById('nav-portfolios');
      const btnMatrix = document.getElementById('nav-matrix');
      const btnTable = document.getElementById('nav-table');
      const btnHomeM = document.getElementById('nav-home-m');
      const btnMatrixM = document.getElementById('nav-matrix-m');
      const btnTableM = document.getElementById('nav-table-m');

      // Reset de todas as visões e abas
      if (vHome) vHome.classList.add('hidden');
      if (vPortfolios) vPortfolios.classList.add('hidden');
      if (vMatrix) vMatrix.classList.add('hidden');
      if (vTable) vTable.classList.add('hidden');
      if (btnHome) btnHome.classList.remove('active');
      if (btnPortfolios) btnPortfolios.classList.remove('active');
      if (btnMatrix) btnMatrix.classList.remove('active');
      if (btnTable) btnTable.classList.remove('active');
      if (btnHomeM) btnHomeM.classList.remove('active');
      if (btnMatrixM) btnMatrixM.classList.remove('active');
      if (btnTableM) btnTableM.classList.remove('active');

      const wsContainer = document.getElementById('workspaceContainer');
      if (wsContainer) wsContainer.scrollTop = 0;

      const topTitle = document.getElementById('topbarTitle');
      const topSub = document.getElementById('topbarSubtitle');

      if (ws === 'home') {{
        if (vHome) vHome.classList.remove('hidden');
        if (btnHome) btnHome.classList.add('active');
        if (btnHomeM) btnHomeM.classList.add('active');
        if (topTitle) topTitle.innerHTML = '<span><svg class="w-4 h-4 stroke-[1.75] inline-block" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/></svg></span> <span>PANORAMA GERAL</span>';
        if (topSub) topSub.innerText = 'Cockpit executivo e inteligência fundamentalista B3';
        renderHomePage();
      }} else if (ws === 'portfolios') {{
        if (vPortfolios) vPortfolios.classList.remove('hidden');
        if (btnPortfolios) btnPortfolios.classList.add('active');
        if (topTitle) topTitle.innerHTML = '<span class="text-indigo-600"><svg class="w-4 h-4 stroke-[2] inline-block" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"/></svg></span> <span>HUB DE CATEGORIAS QUANTITATIVAS</span>';
        if (topSub) topSub.innerText = 'Segmentação matemática, enquadramento de balanço e rastreador de fatores B3';
        renderPortfolios();
      }} else if (ws === 'matrix') {{
        if (vMatrix) vMatrix.classList.remove('hidden');
        if (btnMatrix) btnMatrix.classList.add('active');
        if (btnMatrixM) btnMatrixM.classList.add('active');
        if (topTitle) topTitle.innerHTML = '<span class="text-slate-700">' + APP_ICONS.matrix + '</span> <span>MATRIZ ESTRATÉGICA 2X2</span>';
        if (topSub) topSub.innerText = 'Score de Qualidade Fundamentalista vs. Valuation e dispersão do mercado';
        renderMatrix();
      }} else {{
        if (vTable) vTable.classList.remove('hidden');
        if (btnTable) btnTable.classList.add('active');
        if (btnTableM) btnTableM.classList.add('active');
        if (topTitle) topTitle.innerHTML = '<span class="text-slate-700">' + APP_ICONS.search + '</span> <span>SCANNER B3 &amp; ATIVOS</span>';
        if (topSub) topSub.innerText = 'Triagem fundamentalista, múltiplos, solvência e dossiê 360°';
        renderTable();
        renderDiagnosis();
      }}
    }}

    // ==========================================
    // APRESENTAÇÃO & BOAS-VINDAS DO TERMINAL
    // ==========================================
    function toggleWelcomeBanner() {{
      const body = document.getElementById('welcomeGuideBody');
      const txt = document.getElementById('txtToggleWelcome');
      const icon = document.getElementById('iconToggleWelcome');
      if (!body) return;
      const isHidden = body.classList.contains('hidden');
      if (isHidden) {{
        body.classList.remove('hidden');
        if (txt) txt.innerText = 'Minimizar';
        if (icon) icon.style.transform = 'rotate(0deg)';
        localStorage.setItem('moat_welcome_collapsed', 'false');
      }} else {{
        body.classList.add('hidden');
        if (txt) txt.innerText = 'Expandir';
        if (icon) icon.style.transform = 'rotate(180deg)';
        localStorage.setItem('moat_welcome_collapsed', 'true');
      }}
    }}

    function openWelcomeGuide() {{
      switchWorkspace('home');
      const body = document.getElementById('welcomeGuideBody');
      const txt = document.getElementById('txtToggleWelcome');
      const icon = document.getElementById('iconToggleWelcome');
      if (body && body.classList.contains('hidden')) {{
        body.classList.remove('hidden');
        if (txt) txt.innerText = 'Minimizar';
        if (icon) icon.style.transform = 'rotate(0deg)';
        localStorage.setItem('moat_welcome_collapsed', 'false');
      }}
      const banner = document.getElementById('welcomeGuideBanner');
      if (banner) {{
        banner.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
        banner.classList.add('ring-2', 'ring-emerald-400');
        setTimeout(() => {{
          banner.classList.remove('ring-2', 'ring-emerald-400');
        }}, 1800);
      }}
    }}

    function initWelcomeGuide() {{
      const isCollapsed = localStorage.getItem('moat_welcome_collapsed') === 'true';
      if (isCollapsed) {{
        const body = document.getElementById('welcomeGuideBody');
        const txt = document.getElementById('txtToggleWelcome');
        const icon = document.getElementById('iconToggleWelcome');
        if (body) body.classList.add('hidden');
        if (txt) txt.innerText = 'Expandir';
        if (icon) icon.style.transform = 'rotate(180deg)';
      }}
    }}

    function setFilterAndGoTable(f) {{
      closeDossierDrawer();
      activeFilters.clear();
      if (f && f !== 'ALL') {{
        activeFilters.add(f);
      }}
      currentFilter = (f && f !== 'ALL') ? f : 'ALL';
      updateFilterButtonsVisualState();
      switchWorkspace('table');
      renderActiveFilterChips();
      render();
      const tb = document.getElementById('global-filters-toolbar');
      if (tb) tb.scrollIntoView({{ behavior: 'smooth' }});
    }}

    let currentDiagTab = 'radar';

    function switchDiagTab(tab) {{
      currentDiagTab = tab;
      const tabs = ['radar', 'history', 'balance', 'sintese'];
      tabs.forEach(t => {{
        const btn = document.getElementById('dtab-' + t);
        const view = document.getElementById('dview-' + t);
        const isActive = (t === tab);
        if (btn) {{
          btn.classList.toggle('active', isActive);
          if (isActive) {{
            btn.className = 'tab-btn active flex-1 py-1.5 rounded-lg text-center text-slate-900 bg-white font-bold shadow-xs border border-slate-200/90 transition cursor-pointer';
          }} else {{
            btn.className = 'tab-btn flex-1 py-1.5 rounded-lg text-center text-slate-600 hover:text-slate-900 hover:bg-white/60 font-medium transition cursor-pointer';
          }}
        }}
        if (view) {{
          view.classList.toggle('hidden', !isActive);
        }}
      }});
    }}

    function openDossierDrawer(t) {{
      if (t) selectTicker(t);
      switchDiagTab(currentDiagTab || 'radar');
      const drawer = document.getElementById('dossierDrawer');
      const backdrop = document.getElementById('dossierDrawerBackdrop');
      if (drawer) drawer.classList.remove('translate-x-full');
      if (backdrop) backdrop.classList.remove('hidden');
    }}

    function closeDossierDrawer() {{
      const drawer = document.getElementById('dossierDrawer');
      const backdrop = document.getElementById('dossierDrawerBackdrop');
      if (drawer) drawer.classList.add('translate-x-full');
      if (backdrop) backdrop.classList.add('hidden');
    }}

    document.addEventListener('keydown', (e) => {{
      if (e.key === 'Escape') closeDossierDrawer();
    }});

    function selectTickerAndNavigate(t) {{
      // Reseta filtros prévios para garantir que a ação selecionada esteja sempre visível na tabela
      currentFilter = 'ALL';
      currentSector = 'ALL';
      searchQuery = '';
      const sInput = document.getElementById('searchInput');
      if (sInput) sInput.value = '';
      const sSelect = document.getElementById('sectorSelect');
      if (sSelect) sSelect.value = 'ALL';
      document.querySelectorAll('.filter-btn').forEach(btn => btn.classList.remove('active'));
      const btnAll = document.getElementById('flt-ALL');
      if (btnAll) btnAll.classList.add('active');

      // 1. Muda workspace para a Tabela & Dossiê
      switchWorkspace('table');

      // 2. Seleciona o ativo no Dossiê e na Tabela
      selectTicker(t);

      // 3. Abre o slide-over drawer
      openDossierDrawer(t);

      // 4. Scroll suave e centralização visual garantida na linha da ação
      const doScroll = () => {{
        const selectedRow = document.querySelector('#stocksTableBody tr.border-amber-400');
        if (selectedRow) {{
          selectedRow.scrollIntoView({{ behavior: 'auto', block: 'center' }});
          selectedRow.classList.add('ring-2', 'ring-amber-400');
          setTimeout(() => selectedRow.classList.remove('ring-2', 'ring-amber-400'), 1800);
        }}
      }};
      setTimeout(doScroll, 60);
      setTimeout(doScroll, 200);
    }}

    function setMatrixFilter(f) {{
      if (currentFilter === f) {{
        currentFilter = 'ALL';
      }} else {{
        currentFilter = f;
      }}
      renderMatrix();
      updateMatrixFilterButtons();
      updateFilterCounts();
    }}

    function updateMatrixFilterButtons() {{
      const btnKeys = ['ALL', 'CAT_TIER1', 'CAT_DISCOUNT', 'CAT_DIVIDENDS', 'CAT_MOAT_EXPANSION', 'CAT_DESCONTO_MOAT', 'CAT_NET_CASH'];
      btnKeys.forEach(k => {{
        const btn = document.getElementById('btn-mat-' + k);
        if (btn) {{
          const isActive = (currentFilter === k || (k === 'ALL' && currentFilter === 'ALL'));
          if (isActive) {{
            btn.classList.add('ring-2', 'ring-emerald-600', 'bg-emerald-50', 'font-bold', 'border-emerald-400');
            btn.classList.remove('bg-white');
          }} else {{
            btn.classList.remove('ring-2', 'ring-emerald-600', 'bg-emerald-50', 'font-bold', 'border-emerald-400');
            btn.classList.add('bg-white');
          }}
        }}
      }});
    }}

    function filterByQuadrant(q) {{
      let target = 'ALL';
      if (q === 'ABOVE' || q === 'FILE' || q === 'BARGAIN') {{
        target = 'QUAD_ABOVE';
      }} else if (q === 'BELOW' || q === 'EXPENSIVE' || q === 'TRAP') {{
        target = 'QUAD_BELOW';
      }}
      if (currentWorkspace === 'matrix') {{
        setMatrixFilter(target);
      }} else {{
        setFilter(target);
        switchWorkspace('table');
      }}
    }}

    function filterByCategory(cat) {{
      if (currentWorkspace === 'matrix') {{
        setMatrixFilter(cat);
      }} else {{
        closeDossierDrawer();
        setFilter(cat);
        switchWorkspace('table');
        const tb = document.getElementById('global-filters-toolbar');
        if (tb) tb.scrollIntoView({{ behavior: 'smooth' }});
      }}
    }}

    // RENDERIZAR HOME PAGE (COCKPIT EXECUTIVO B3)
    function renderHomePage() {{
      const stocks = APP_DATA.stocks;
      const liquidStocks = stocks.filter(s => s.is_liquid_1m);

      // 1. Estatísticas Macro do Mercado
      const pls = liquidStocks.filter(s => s.pl !== null && s.pl > 0 && s.pl <= 50).map(s => s.pl).sort((a, b) => a - b);
      const medianPl = pls.length ? pls[Math.floor(pls.length / 2)] : 9.1;

      const roics = liquidStocks.map(s => s.roic || s.roe).filter(v => v !== null && v !== undefined && v > 0).sort((a, b) => a - b);
      const medianRoic = roics.length ? roics[Math.floor(roics.length / 2)] : 0.102;

      const spreads = liquidStocks.map(s => s.ey_spread).filter(v => v !== null && v !== undefined).sort((a, b) => a - b);
      const medianSpread = spreads.length ? spreads[Math.floor(spreads.length / 2)] : 4.1;

      const elPl = document.getElementById('home-stat-pl');
      if (elPl) {{
        elPl.innerText = medianPl.toFixed(1).replace('.', ',') + 'x P/L';
        elPl.className = 'text-4xl font-mono font-bold text-slate-900 tracking-tight';
      }}
      const elRoic = document.getElementById('home-stat-roic');
      if (elRoic) {{
        elRoic.innerText = (medianRoic * 100).toFixed(1).replace('.', ',') + '% ROIC';
        elRoic.className = 'text-4xl font-mono font-bold text-[#00A887] tracking-tight';
      }}
      const elSpread = document.getElementById('home-stat-spread');
      if (elSpread) {{
        elSpread.innerText = (medianSpread > 0 ? '+' : '') + medianSpread.toFixed(1).replace('.', ',') + '%';
        elSpread.className = 'font-bold font-mono';
      }}

      // Universo Limpo: Excluir Recuperação Judicial e Distressed Assets
      const DISTRESSED = new Set(['LIGT3', 'AMER3', 'OIBR3', 'AZUL4', 'GOLL4', 'CVCB3', 'BHIA3']);
      const validStocks = liquidStocks.filter(s => !DISTRESSED.has(s.ticker));

      // Função Auxiliar de Deduplicação Institucional por Empresa (Prioriza Classe Mais Líquida)
      function dedupPreferLiquid(stockList, sortFn) {{
        const companies = {{}};
        for (const s of stockList) {{
          const base = s.ticker.substring(0, 4);
          if (!companies[base]) companies[base] = [];
          companies[base].push(s);
        }}
        const result = [];
        for (const base in companies) {{
          companies[base].sort((a, b) => (b.liq_2m || 0) - (a.liq_2m || 0));
          result.push(companies[base][0]);
        }}
        if (sortFn) result.sort(sortFn);
        return result;
      }}

      // 1.5 Seleção Ultra-Crítica (Régua Fundamentalista / Munger: 100% Fundamentus)
      const allUltraCritic = validStocks.filter(s => {{
        if ((s.quality_score || 0) < 75 || s.is_distorted || s.is_commodity_peak || s.ey_spread === null || s.ey_spread < 1.5) return false;
        if (s.is_financial) return (s.roe || 0) >= 0.15;
        const dl = s.details ? s.details.divida_liquida : null;
        const dle = s.div_liq_ebitda;
        const isSafeDebt = (dl !== null && dl <= 0) || (dle !== null && dle <= 1.0);
        return s.capital_intensity !== null && s.capital_intensity >= 0.75 && isSafeDebt;
      }});
      const topUltraCritic = dedupPreferLiquid(
        allUltraCritic,
        (a, b) => {{
          if (b.quality_score !== a.quality_score) return b.quality_score - a.quality_score;
          return b.ey_spread - a.ey_spread;
        }}
      ).slice(0, 6);

      const cntCatUltra = document.getElementById('cnt-cat-ultracritic');
      if (cntCatUltra) cntCatUltra.innerText = '(' + allUltraCritic.length + ')';

      const listUltra = document.getElementById('home-list-ultracritic');
      if (listUltra) {{
        listUltra.innerHTML = topUltraCritic.map((s, i) => {{
          const capStr = s.capital_intensity !== null ? formatNumberBR(s.capital_intensity * 100, 0, '%') : 'Banco';
          const dl = s.details ? s.details.divida_liquida : null;
          const dlBadge = dl !== null && dl <= 0 ? '<span class="text-emerald-800 font-semibold">Caixa Líq</span>' : (s.div_liq_ebitda !== null ? `<span class="${{getColorDebt(s.div_liq_ebitda, s.is_financial)}}">${{formatNumberBR(s.div_liq_ebitda, 1, 'x')}}</span>` : 'N/D');
          return `
            <div onclick="selectTickerAndNavigate('${{s.ticker}}')" class="p-2.5 rounded-xl glass-card hover:border-yellow-500/50 hover:bg-yellow-500/5 border border-yellow-500/20 transition duration-200 cursor-pointer flex flex-col justify-between shadow-sm">
              <div class="flex items-center justify-between">
                <span class="font-bold text-amber-800 font-mono text-xs">${{s.ticker}}</span>
                <span class="px-1.5 py-0.2 rounded-full text-[10px] font-bold bg-yellow-500/20 text-amber-800 border border-yellow-500/40">${{formatNumberBR(s.quality_score, 0)}}</span>
              </div>
              <div class="text-[11px] text-slate-600 font-sans truncate mt-1" title="${{s.empresa}}">${{s.empresa}}</div>
              <div class="mt-2 pt-1.5 border-t border-slate-200 flex items-center justify-between text-[10px] text-slate-400 font-mono">
                <span title="Munger Acid Test (EBIT/EBITDA)">Acid: <b class="${{s.is_financial ? 'text-indigo-800' : getColorAcidTest(s.capital_intensity)}}">${{capStr}}</b></span>
                <span title="Dívida Líquida / Solvência">${{dlBadge}}</span>
              </div>
            </div>
          `;
        }}).join('');
      }}

      // 2. Top 5 Munger Score (Empresas Wide Moat Tier 1: Score >= 80, alinhado 100% com CAT_TIER1)
      const allMunger = validStocks.filter(s => (s.quality_score || 0) >= 80.0);
      const topMunger = dedupPreferLiquid(
        allMunger.filter(s => s.ey_spread !== null && s.ey_spread >= 1.5 && (s.is_financial || (s.div_liq_ebitda !== null && s.div_liq_ebitda <= 2.5))),
        (a, b) => {{
          if (b.quality_score !== a.quality_score) return b.quality_score - a.quality_score;
          return (b.ey_spread || 0) - (a.ey_spread || 0);
        }}
      ).slice(0, 5);

      const cntCatMunger = document.getElementById('cnt-cat-munger');
      if (cntCatMunger) cntCatMunger.innerText = '(' + allMunger.length + ')';

      const listMunger = document.getElementById('home-list-munger');
      if (listMunger) {{
        listMunger.innerHTML = topMunger.map((s, i) => `
          <div onclick="selectTickerAndNavigate('${{s.ticker}}')" class="flex items-center justify-between p-3.5 rounded-2xl glass-card hover:border-[#00A887] hover:bg-[#FBFBF9] border border-[#E7E7E2] transition-all duration-200 cursor-pointer shadow-3xs group">
            <div class="flex items-center gap-3 min-w-0">
              <span class="text-xs font-mono font-bold text-slate-400 group-hover:text-[#00A887]">0${{i+1}}</span>
              ${{getStockLogoHtml(s.ticker, s.empresa, 'w-8 h-8')}}
              <div class="flex flex-col min-w-0">
                <div class="flex items-center gap-2">
                  <span class="text-sm font-bold text-slate-900 font-mono leading-none group-hover:text-[#003836]">${{s.ticker}}</span>
                  <span class="text-[11px] text-slate-500 font-sans truncate max-w-[150px] hidden sm:inline">${{s.empresa}}</span>
                </div>
                <span class="text-[10px] text-slate-400 font-mono mt-0.5">ROIC ${{formatPercent(s.roic || s.roe)}} • P/L ${{formatMultiple(s.pl)}}</span>
              </div>
            </div>
            <div class="flex items-center gap-2.5 text-right font-mono flex-shrink-0">
              <span class="px-2.5 py-1 rounded-full text-xs font-bold bg-[#E6F4F1] text-[#004B49] border border-[#BCE5DC]">Score ${{formatNumberBR(s.quality_score, 1)}}</span>
              <span class="text-slate-400 text-xs group-hover:text-[#00A887] transition-transform group-hover:translate-x-0.5">➜</span>
            </div>
          </div>
        `).join('');
      }}

      // 3. Top 5 Múltiplos Atrativos (Alinhado com CAT_DISCOUNT, ordenando no card pelas melhores de qualidade/spread)
      const allSpread = validStocks.filter(s => s.entry_tag === 'ASSIMETRIA_FAVORAVEL');
      const topSpread = dedupPreferLiquid(
        allSpread.filter(s => s.quality_score >= 70 && s.pl !== null && s.pl >= 3.0 && s.pl <= 15.0 && (s.is_financial || (s.div_liq_ebitda !== null && s.div_liq_ebitda <= 3.0)) && !s.is_distorted),
        (a, b) => (b.ey_spread || 0) - (a.ey_spread || 0)
      ).slice(0, 5);

      const cntCatAsymm = document.getElementById('cnt-cat-asymm');
      if (cntCatAsymm) cntCatAsymm.innerText = '(' + allSpread.length + ')';

      const listSpread = document.getElementById('home-list-spread');
      if (listSpread) {{
        listSpread.innerHTML = topSpread.map((s, i) => `
          <div onclick="selectTickerAndNavigate('${{s.ticker}}')" class="flex items-center justify-between p-3.5 rounded-2xl glass-card hover:border-[#00A887] hover:bg-[#FBFBF9] border border-[#E7E7E2] transition-all duration-200 cursor-pointer shadow-3xs group">
            <div class="flex items-center gap-3 min-w-0">
              <span class="text-xs font-mono font-bold text-slate-400 group-hover:text-[#00A887]">0${{i+1}}</span>
              ${{getStockLogoHtml(s.ticker, s.empresa, 'w-8 h-8')}}
              <div class="flex flex-col min-w-0">
                <div class="flex items-center gap-2">
                  <span class="text-sm font-bold text-slate-900 font-mono leading-none group-hover:text-[#003836]">${{s.ticker}}</span>
                  <span class="text-[11px] text-slate-500 font-sans truncate max-w-[150px] hidden sm:inline">${{s.empresa}}</span>
                </div>
                <span class="text-[10px] text-slate-400 font-mono mt-0.5">P/L ${{formatMultiple(s.pl)}} • Spread +${{formatNumberBR(s.ey_spread, 1, '%')}}</span>
              </div>
            </div>
            <div class="flex items-center gap-2.5 text-right font-mono flex-shrink-0">
              <span class="px-2.5 py-1 rounded-full text-xs font-bold bg-amber-50 text-amber-900 border border-amber-200">+${{formatNumberBR(s.ey_spread, 1, '%')}}</span>
              <span class="text-slate-400 text-xs group-hover:text-[#00A887] transition-transform group-hover:translate-x-0.5">➜</span>
            </div>
          </div>
        `).join('');
      }}

      // 4. Top 5 Proventos Sustentáveis (Alinhado 100% com isConsistentDividendStock / CAT_DIVIDENDS)
      const allDiv = validStocks.filter(s => isConsistentDividendStock(s));
      const topDiv = dedupPreferLiquid(
        allDiv.filter(s => s.div_yield <= 0.14 && s.payout_implicito !== null && s.payout_implicito >= 35 && s.payout_implicito <= 85 && (s.roic || s.roe || 0) >= 0.12 && s.quality_score >= 70),
        (a, b) => b.div_yield - a.div_yield
      ).slice(0, 5);

      const cntCatDiv = document.getElementById('cnt-cat-div');
      if (cntCatDiv) cntCatDiv.innerText = '(' + allDiv.length + ')';

      const listDiv = document.getElementById('home-list-dividends');
      if (listDiv) {{
        listDiv.innerHTML = topDiv.map((s, i) => `
          <div onclick="selectTickerAndNavigate('${{s.ticker}}')" class="flex items-center justify-between p-3.5 rounded-2xl glass-card hover:border-[#00A887] hover:bg-[#FBFBF9] border border-[#E7E7E2] transition-all duration-200 cursor-pointer shadow-3xs group">
            <div class="flex items-center gap-3 min-w-0">
              <span class="text-xs font-mono font-bold text-slate-400 group-hover:text-[#00A887]">0${{i+1}}</span>
              ${{getStockLogoHtml(s.ticker, s.empresa, 'w-8 h-8')}}
              <div class="flex flex-col min-w-0">
                <div class="flex items-center gap-2">
                  <span class="text-sm font-bold text-slate-900 font-mono leading-none group-hover:text-[#003836]">${{s.ticker}}</span>
                  <span class="text-[11px] text-slate-500 font-sans truncate max-w-[150px] hidden sm:inline">${{s.empresa}}</span>
                </div>
                <span class="text-[10px] text-slate-400 font-mono mt-0.5">DY ${{formatPercent(s.div_yield)}} • Payout ${{s.payout_implicito ? formatNumberBR(s.payout_implicito, 0, '%') : 'N/D'}}</span>
              </div>
            </div>
            <div class="flex items-center gap-2.5 text-right font-mono flex-shrink-0">
              <span class="px-2.5 py-1 rounded-full text-xs font-bold bg-[#E6F4F1] text-[#004B49] border border-[#BCE5DC]">DY ${{formatPercent(s.div_yield)}}</span>
              <span class="text-slate-400 text-xs group-hover:text-[#00A887] transition-transform group-hover:translate-x-0.5">➜</span>
            </div>
          </div>
        `).join('');
      }}

      // 5. Radar de Virada de Ciclo (Run-Rate 2T26 Anualizado vs LTM - alinhado 100% com CAT_EXPANSION e CAT_DECELERATION)
      const allAccel = validStocks.filter(s => getStockCategories(s).some(c => c.id === 'CAT_EXPANSION'));
      const accelerating = dedupPreferLiquid(
        allAccel.filter(s => s.pl >= 3.0 && s.pl <= 45.0 && s.pl_run_rate >= 2.0 && s.pl_run_rate <= 80.0 && ((s.details && s.details.lucro_liq_12m) || 0) >= 30000000),
        (a, b) => b.run_rate_div_pct - a.run_rate_div_pct
      ).slice(0, 4);

      const cntCatAccel = document.getElementById('cnt-cat-accel');
      if (cntCatAccel) cntCatAccel.innerText = '(' + allAccel.length + ')';

      const listAccel = document.getElementById('home-list-accelerating');
      if (listAccel) {{
        listAccel.innerHTML = accelerating.map(s => `
          <div onclick="selectTickerAndNavigate('${{s.ticker}}')" class="flex items-center justify-between p-2.5 rounded-xl glass-card hover:border-teal-400/80 hover:bg-teal-50/50 border border-slate-200 transition duration-200 cursor-pointer shadow-xs">
            <div class="flex items-center gap-2 min-w-0">
              ${{getStockLogoHtml(s.ticker, s.empresa, 'w-6 h-6')}}
              <div class="flex flex-col min-w-0">
                <div class="flex items-center gap-1.5">
                  <span class="font-bold text-slate-900 text-xs font-mono leading-none">${{s.ticker}}</span>
                  <span class="text-[10px] text-slate-600 font-sans truncate max-w-[85px]" title="${{s.empresa}}">${{s.empresa}}</span>
                </div>
                <div class="text-[10px] text-slate-700 font-mono mt-0.5 font-medium">
                  P/L: ${{formatNumberBR(s.pl, 1, 'x')}} ➜ <b class="text-emerald-800 font-bold">${{formatNumberBR(s.pl_run_rate, 1, 'x')}}</b>
                </div>
              </div>
            </div>
            <span class="px-2 py-0.5 rounded-full text-[11px] font-bold font-mono bg-teal-100 text-teal-900 border border-teal-300 shadow-xs">+${{formatNumberBR(s.run_rate_div_pct, 0, '%')}}</span>
          </div>
        `).join('');
      }}

      const allDecel = validStocks.filter(s => getStockCategories(s).some(c => c.id === 'CAT_DECELERATION'));
      const decelerating = dedupPreferLiquid(
        allDecel.filter(s => s.pl >= 3.0 && s.pl <= 45.0 && s.pl_run_rate >= 2.0 && s.pl_run_rate <= 80.0 && ((s.details && s.details.lucro_liq_12m) || 0) >= 30000000),
        (a, b) => (a.run_rate_div_pct || 0) - (b.run_rate_div_pct || 0)
      ).slice(0, 4);

      const cntCatDecel = document.getElementById('cnt-cat-decel');
      if (cntCatDecel) cntCatDecel.innerText = '(' + allDecel.length + ')';

      const listDecel = document.getElementById('home-list-decelerating');
      if (listDecel) {{
        listDecel.innerHTML = decelerating.map(s => `
          <div onclick="selectTickerAndNavigate('${{s.ticker}}')" class="flex items-center justify-between p-2.5 rounded-xl glass-card hover:border-amber-400/80 hover:bg-amber-50/50 border border-slate-200 transition duration-200 cursor-pointer shadow-xs">
            <div class="flex items-center gap-2 min-w-0">
              ${{getStockLogoHtml(s.ticker, s.empresa, 'w-6 h-6')}}
              <div class="flex flex-col min-w-0">
                <div class="flex items-center gap-1.5">
                  <span class="font-bold text-slate-900 text-xs font-mono leading-none">${{s.ticker}}</span>
                  <span class="text-[10px] text-slate-600 font-sans truncate max-w-[85px]" title="${{s.empresa}}">${{s.empresa}}</span>
                </div>
                <div class="text-[10px] text-slate-700 font-mono mt-0.5 font-medium">
                  P/L: ${{formatNumberBR(s.pl, 1, 'x')}} ➜ <b class="text-amber-800 font-bold">${{formatNumberBR(s.pl_run_rate, 1, 'x')}}</b>
                </div>
              </div>
            </div>
            <span class="px-2 py-0.5 rounded-full text-[11px] font-bold font-mono bg-amber-100 text-amber-900 border border-amber-300 shadow-xs">${{formatNumberBR(s.run_rate_div_pct, 0, '%')}}</span>
          </div>
        `).join('');
      }}

      // 6. Solvência e Anti-Fragilidade (Alinhado 100% com isNetCashStock / CAT_NET_CASH e CAT_HIGH_DEBT)
      const allNetCash = validStocks.filter(s => isNetCashStock(s));
      const netCash = dedupPreferLiquid(
        allNetCash,
        (a, b) => (b.quality_score || 0) - (a.quality_score || 0)
      ).slice(0, 4);

      const cntCatNetCash = document.getElementById('cnt-cat-netcash');
      if (cntCatNetCash) cntCatNetCash.innerText = '(' + allNetCash.length + ')';

      const listNetCash = document.getElementById('home-list-netcash');
      if (listNetCash) {{
        listNetCash.innerHTML = netCash.map(s => `
          <div onclick="selectTickerAndNavigate('${{s.ticker}}')" class="flex items-center justify-between p-2.5 rounded-xl glass-card hover:border-emerald-400/80 hover:bg-emerald-50/50 border border-slate-200 transition duration-200 cursor-pointer shadow-xs">
            <div class="flex items-center gap-2 min-w-0">
              ${{getStockLogoHtml(s.ticker, s.empresa, 'w-6 h-6')}}
              <div class="flex flex-col min-w-0">
                <div class="flex items-center gap-1.5">
                  <span class="font-bold text-slate-900 text-xs font-mono leading-none">${{s.ticker}}</span>
                  <span class="text-[10px] text-slate-600 font-sans truncate max-w-[85px]" title="${{s.empresa}}">${{s.empresa}}</span>
                </div>
                <div class="text-[10px] text-slate-700 font-mono mt-0.5 font-medium">
                  ${{s.is_financial ? 'ROE' : 'ROIC'}}: <b class="text-slate-900 font-bold">${{formatPercent(s.roic || s.roe)}}</b>
                </div>
              </div>
            </div>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-bold font-mono bg-emerald-100 text-emerald-900 border border-emerald-300 shadow-xs">Caixa Líq.</span>
          </div>
        `).join('');
      }}

      const allHighDebt = validStocks.filter(s => s.div_liq_ebitda !== null && s.div_liq_ebitda > 2.5 && !s.is_financial);
      const highDebt = dedupPreferLiquid(
        allHighDebt,
        (a, b) => b.div_liq_ebitda - a.div_liq_ebitda
      ).slice(0, 4);

      const cntCatHighDebt = document.getElementById('cnt-cat-highdebt');
      if (cntCatHighDebt) cntCatHighDebt.innerText = '(' + allHighDebt.length + ')';

      const listHighDebt = document.getElementById('home-list-highdebt');
      if (listHighDebt) {{
        listHighDebt.innerHTML = highDebt.map(s => `
          <div onclick="selectTickerAndNavigate('${{s.ticker}}')" class="flex items-center justify-between p-2.5 rounded-xl glass-card hover:border-rose-400/80 hover:bg-rose-50/50 border border-slate-200 transition duration-200 cursor-pointer shadow-xs">
            <div class="flex items-center gap-2 min-w-0">
              ${{getStockLogoHtml(s.ticker, s.empresa, 'w-6 h-6')}}
              <div class="flex flex-col min-w-0">
                <div class="flex items-center gap-1.5">
                  <span class="font-bold text-slate-900 text-xs font-mono leading-none">${{s.ticker}}</span>
                  <span class="text-[10px] text-slate-600 font-sans truncate max-w-[85px]" title="${{s.empresa}}">${{s.empresa}}</span>
                </div>
                <div class="text-[10px] text-slate-700 font-mono mt-0.5 font-medium">
                  Score: <b class="text-rose-700 font-bold">${{formatNumberBR(s.quality_score, 1)}}</b>
                </div>
              </div>
            </div>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-bold font-mono bg-rose-100 text-rose-900 border border-rose-300 shadow-xs">${{formatNumberBR(s.div_liq_ebitda, 1, 'x')}} Dívida</span>
          </div>
        `).join('');
      }}

      // 7. Atualização e Renderização da Carteira Teórica do Ibovespa
      renderHomeIbovSection();
    }}

    // ==========================================
    // 🏛️ CONTROLE & FILTROS DA CARTEIRA IBOVESPA
    // ==========================================
    let currentHomeIbovFilter = 'ALL';
    let homeIbovSearchQuery = '';

    function setHomeIbovFilter(subFilter) {{
      currentHomeIbovFilter = subFilter;
      document.querySelectorAll('.hibov-btn').forEach(btn => {{
        btn.classList.remove('active', 'bg-slate-900', 'text-white', 'border-slate-900');
        btn.classList.add('bg-white', 'text-slate-700', 'border-slate-200');
      }});
      const activeBtn = document.getElementById('hibov-flt-' + subFilter);
      if (activeBtn) {{
        activeBtn.classList.remove('bg-white', 'text-slate-700', 'border-slate-200');
        activeBtn.classList.add('active', 'bg-slate-900', 'text-white', 'border-slate-900');
      }}
      renderHomeIbovGrid();
    }}

    function handleHomeIbovSearch() {{
      const input = document.getElementById('homeIbovSearchInput');
      homeIbovSearchQuery = input ? input.value.trim().toLowerCase() : '';
      renderHomeIbovGrid();
    }}

    function renderHomeIbovSection() {{
      const ibovStocks = (APP_DATA.stocks || []).filter(s => s.is_ibov);
      
      // Estatísticas gerais
      const elCount = document.getElementById('home-ibov-count');
      if (elCount) elCount.innerText = ibovStocks.length + ' papéis';

      const pls = ibovStocks.filter(s => s.pl && s.pl > 0 && s.pl <= 50).map(s => s.pl).sort((a, b) => a - b);
      const medianPl = pls.length ? pls[Math.floor(pls.length / 2)] : 12.1;
      const elPl = document.getElementById('home-ibov-median-pl');
      if (elPl) elPl.innerText = formatNumberBR(medianPl, 1, 'x');

      let totalWeight = 0;
      let weightedDySum = 0;
      ibovStocks.forEach(s => {{
        const w = s.ibov_weight || 0;
        totalWeight += w;
        weightedDySum += w * (s.div_yield || 0);
      }});
      const weightedDy = totalWeight > 0 ? (weightedDySum / totalWeight) : 0.055;
      const elDy = document.getElementById('home-ibov-dy-ponderado');
      if (elDy) elDy.innerText = (weightedDy * 100).toFixed(1).replace('.', ',') + '%';

      // Atualiza contadores dos botões de filtro
      const nAssimetria = ibovStocks.filter(s => s.entry_tag === 'ASSIMETRIA_FAVORAVEL').length;
      const nDescontoMoat = ibovStocks.filter(s => s.entry_tag === 'DESCONTO_MOAT').length;
      const nPrecoJusto = ibovStocks.filter(s => s.entry_tag === 'PRECO_JUSTO').length;
      const nEsticada = ibovStocks.filter(s => s.entry_tag === 'ESTICADA').length;

      const elAss = document.getElementById('hibov-cnt-assimetria');
      if (elAss) elAss.innerText = nAssimetria;
      const elDesc = document.getElementById('hibov-cnt-desconto');
      if (elDesc) elDesc.innerText = nDescontoMoat;
      const elPj = document.getElementById('hibov-cnt-precojusto');
      if (elPj) elPj.innerText = nPrecoJusto;
      const elEst = document.getElementById('hibov-cnt-esticada');
      if (elEst) elEst.innerText = nEsticada;

      renderHomeIbovGrid();
    }}

    function renderHomeIbovGrid() {{
      const container = document.getElementById('home-ibov-grid');
      if (!container) return;

      const ibovStocks = (APP_DATA.stocks || [])
        .filter(s => s.is_ibov)
        .sort((a, b) => (b.ibov_weight || 0) - (a.ibov_weight || 0));

      let filtered = ibovStocks;
      if (currentHomeIbovFilter === 'TOP15') {{
        filtered = ibovStocks.slice(0, 15);
      }} else if (currentHomeIbovFilter === 'ASSIMETRIA') {{
        filtered = ibovStocks.filter(s => s.entry_tag === 'ASSIMETRIA_FAVORAVEL');
      }} else if (currentHomeIbovFilter === 'DESCONTO_MOAT') {{
        filtered = ibovStocks.filter(s => s.entry_tag === 'DESCONTO_MOAT');
      }} else if (currentHomeIbovFilter === 'PRECO_JUSTO') {{
        filtered = ibovStocks.filter(s => s.entry_tag === 'PRECO_JUSTO');
      }} else if (currentHomeIbovFilter === 'ESTICADA') {{
        filtered = ibovStocks.filter(s => s.entry_tag === 'ESTICADA');
      }}

      if (homeIbovSearchQuery) {{
        filtered = filtered.filter(s =>
          s.ticker.toLowerCase().includes(homeIbovSearchQuery) ||
          (s.empresa && s.empresa.toLowerCase().includes(homeIbovSearchQuery)) ||
          (s.setor && s.setor.toLowerCase().includes(homeIbovSearchQuery))
        );
      }}

      if (filtered.length === 0) {{
        container.innerHTML = `
          <div class="col-span-full py-8 text-center text-xs font-mono text-slate-400">
            Nenhum ativo do Ibovespa encontrado para o critério selecionado.
          </div>
        `;
        return;
      }}

      container.innerHTML = filtered.map(s => {{
        let entryBg = 'bg-white hover:bg-slate-50 border-slate-200';
        let dotColor = 'bg-slate-400';
        let entryLabel = 'Valuation em Linha';
        if (s.entry_tag === 'ASSIMETRIA_FAVORAVEL') {{
          entryBg = 'bg-emerald-50/60 hover:bg-emerald-50 border-emerald-200/80';
          dotColor = 'bg-emerald-500';
          entryLabel = 'Múltiplos Atrativos';
        }} else if (s.entry_tag === 'DESCONTO_MOAT') {{
          entryBg = 'bg-sky-50/60 hover:bg-sky-50 border-sky-200/80';
          dotColor = 'bg-sky-600';
          entryLabel = 'Desconto Relativo ao Moat';
        }} else if (s.entry_tag === 'ESTICADA') {{
          entryBg = 'bg-rose-50/40 hover:bg-rose-50 border-rose-200/80';
          dotColor = 'bg-rose-500';
          entryLabel = 'Múltiplos Exigentes';
        }} else if (s.entry_tag === 'PRECO_JUSTO') {{
          entryBg = 'bg-amber-50/40 hover:bg-amber-50 border-amber-200/80';
          dotColor = 'bg-amber-500';
          entryLabel = 'Prêmio sobre a Curva';
        }}

        const dyVal = s.div_yield ? (s.div_yield * 100).toFixed(1).replace('.', ',') + '%' : '0,0%';
        const plVal = s.pl && s.pl > 0 ? formatNumberBR(s.pl, 1, 'x') : 'N/D';
        const weightVal = s.ibov_weight ? (s.ibov_weight * 100).toFixed(2).replace('.', ',') + '%' : '--';

        return `
          <div onclick="selectTickerAndNavigate('${{s.ticker}}')" class="${{entryBg}} border rounded-xl p-2.5 transition duration-150 cursor-pointer shadow-2xs group flex flex-col justify-between" title="${{s.empresa}} (${{entryLabel}}) - Clique para abrir o Dossiê 360°">
            <div class="flex items-start justify-between gap-1 mb-1.5">
              <div>
                <div class="flex items-center gap-1.5">
                  <span class="font-mono font-bold text-xs text-slate-900 group-hover:text-indigo-600 transition">${{s.ticker}}</span>
                  <span class="w-1.5 h-1.5 rounded-full ${{dotColor}}"></span>
                </div>
                <div class="text-[10px] text-slate-500 truncate max-w-[95px]">${{s.empresa}}</div>
              </div>
              <span class="text-[9px] font-mono font-bold px-1.5 py-0.2 rounded bg-indigo-50 text-indigo-700 border border-indigo-200" title="Peso na Carteira Oficial">${{weightVal}}</span>
            </div>
            
            <div class="grid grid-cols-2 gap-1 pt-1.5 border-t border-slate-100 text-[10px] font-mono">
              <div>
                <span class="text-slate-400 block text-[8.5px]">P/L</span>
                <span class="font-semibold text-slate-700">${{plVal}}</span>
              </div>
              <div class="text-right">
                <span class="text-slate-400 block text-[8.5px]">DY</span>
                <span class="font-semibold text-teal-700">${{dyVal}}</span>
              </div>
            </div>
          </div>
        `;
      }}).join('');
    }}

    // ==========================================
    // 💼 ESTRUTURA DE CARTEIRAS RECOMENDADAS
    // ==========================================
    const INVESTMENT_THESES = {{
      'WEGE3': 'Liderança global em motores elétricos e equipamentos industriais; reinveste lucros com ROIC > 25% e governança de classe mundial.',
      'CURY3': 'Líder em incorporação residencial com ROE superior a 40%, modelo asset-light e balanço com caixa líquido.',
      'TOTS3': 'Fosso competitivo (Moat) gigantesco em software ERP corporativo no Brasil, gerando receita recorrente e alta retenção de clientes.',
      'ITUB4': 'Maior instituição bancária privada da América Latina, referência em gestão de risco de crédito, eficiência de custos e ROE sustentável.',
      'ITUB3': 'Maior instituição bancária privada da América Latina com alta governança ON (Tag Along 100%) e retorno sobre patrimônio de excelência.',
      'PSSA3': 'Líder histórica em seguros automotivos e residenciais; float financeiro rentabilizado a taxas atrativas e solvência irretocável.',
      'BBSE3': 'Braço de seguridade e previdência do Banco do Brasil; operação asset-light, ausência de dívida e payout regular superior a 80%.',
      'CXSE3': 'Acesso exclusivo de balcão ao canal habitacional da Caixa Econômica Federal; geração de caixa sólida e dividend yield atrativo.',
      'VULC3': 'Excelência operacional na produção de calçados esportivos (Mizuno e Olympikus), margens saudáveis e geração contínua de caixa livre.',
      'B3SA3': 'Infraestrutura financeira indispensável do mercado de capitais brasileiro; margem líquida elevada e monopólio natural de negociação.',
      'BPAC11': 'Maior banco de investimentos independente da América Latina; escala formidável em gestão de patrimônio e assessoria corporativa.',
      'MILS3': 'Líder em locação de plataformas elevatórias e equipamentos industriais; desalavancagem rápida e expansão do retorno sobre capital.',
      'WIZC3': 'Canal de corretagem e bancassurance com alta capilaridade em grandes redes, custos fixos enxutos e geração de dividendos.',
      'PLPL3': 'Incorporadora habitacional focada em média e baixa renda com excelente velocidade de vendas e valuation deprimido em relação ao lucro.',
      'TEND3': 'Turnaround de rentabilidade bem-sucedido no segmento habitacional, redução substancial de custos e reprecificação expressiva de múltiplos.',
      'CPFE3': 'Portfólio de concessões de distribuição e geração de energia elétrica de alta qualidade regulatória, com fluxo de caixa previsível.',
      'EGIE3': 'Referência em transição energética e geração renovável; contratos de longo prazo e histórico consistente de remuneração aos acionistas.',
      'TAEE11': 'Concessões puras de transmissão de energia blindadas por inflação (IPCA/IGP-M); alta previsibilidade de receitas e distribuição de proventos.',
      'VIVT3': 'Liderança consolidada em telecomunicações móveis e fibra ótica; negócios maduros com forte geração de caixa livre e baixo risco regulatório.',
      'LEVE3': 'Fornecedora automotiva global com forte presença no mercado de reposição (aftermarket), gerando caixa resiliente e altos proventos.',
      'BMEB4': 'Banco focado em crédito consignado para aposentados e pensionistas do INSS com margem financeira expressiva e inadimplência mínima.',
      'PINE4': 'Banco focado em crédito corporativo de médio porte e câmbio, com aceleração expressiva do lucro operacional recente e valuation baixo.',
      'JHSF3': 'Líder no mercado imobiliário e shopping centers de altíssima renda, negociando com desconto substancial sobre o valor patrimonial.',
      'MDNE3': 'Incorporadora com atuação geográfica estratégica, baixo endividamento líquido e expansão da margem líquida operacional.',
      'POMO4': 'Líder absoluta na fabricação de carrocerias de ônibus com forte demanda por renovação de frotas e exportações para a América Latina.',
      'LAVV3': 'Incorporadora residencial com sólida estrutura financeira, caixa positivo e forte presença no mercado de média-alta renda.',
      'VLID3': 'Líder em identificação digital, emissão de documentos e pagamentos com expansão internacional e fluxo de caixa estável.',
      'INTB3': 'Empresa pioneira em segurança eletrônica, telecomunicações e energia solar no Brasil, com ampla rede capilar de distribuidores.',
      'PETR4': 'Maior geradora de caixa livre da B3 com ativos pré-sal de baixo custo de extração (lifting cost) e forte remuneração em dividendos.',
      'BRSR6': 'Banco regional com penetração consolidada no Sul, negociando com profundo desconto patrimonial (P/VP < 0,5x) e dividend yield atrativo de dois dígitos.',
      'VIVA3': 'Líder dominante no varejo de joias no Brasil (Vivara e Life), margens brutas superiores a 65%, forte geração de caixa livre e poder de precificação.'
    }};

    function getThesisForStock(s) {{
      if (INVESTMENT_THESES[s.ticker]) return INVESTMENT_THESES[s.ticker];
      const roicStr = (s.roic || s.roe) ? formatNumberBR((s.roic || s.roe) * 100, 0, '%') : '';
      const dyStr = s.div_yield ? formatNumberBR(s.div_yield * 100, 1, '%') : '';
      const scoreStr = formatNumberBR(s.quality_score, 0);
      return `Ativo com Score Fundamentalista de ${{scoreStr}} pts, ROIC/ROE de ${{roicStr}} e distribuição de dividendos estimada em ${{dyStr}}.`;
    }}

    // DEFINIÇÕES METODOLÓGICAS DAS CATEGORIAS QUANTITATIVAS PRINCIPAIS (CORE INSTITUCIONAL)
    const CATEGORY_DEFINITIONS = [
      {{
        id: 'CAT_TIER1',
        name: 'Elite Moat (Tier 1)',
        shortName: 'Tier 1 (Elite)',
        icon: '🏆',
        color: 'emerald',
        badgeClass: 'bg-emerald-50 text-emerald-950 border border-emerald-300 font-bold',
        description: 'Empresas excepcionais com Score Fundamentalista ≥ 80 pts, 5/5 anos de lucros positivos auditados e retorno sobre capital (ROIC/ROE) de primeira linha.',
        rationale: 'Filtro quantitativo que isola o topo competitivo da bolsa: barreiras de entrada estruturais, histórico de lucratividade ininterrupto e solidez patrimonial de longo prazo.'
      }},
      {{
        id: 'CAT_BOOK_COMPOUNDER',
        name: 'Acúmulo Patrimonial • Bola de Neve (PL ≥ 8% a.a.)',
        shortName: 'Acúmulo Patrimonial 5A',
        icon: '🏛️',
        color: 'teal',
        badgeClass: 'bg-teal-50 text-teal-950 border border-teal-300',
        description: 'Empresas com Score ≥ 65, 5 de 5 anos de lucro líquido positivo e expansão do Patrimônio Líquido (CAGR 5A) ≥ 8,0% ao ano.',
        rationale: 'Efeito Bola de Neve (Book Value Compounders): retenção disciplinada de lucros reinvestidos em projetos de alto retorno que expandem o valor intrínseco patrimonial ano após ano.'
      }},
      {{
        id: 'CAT_MOAT_EXPANSION',
        name: 'Fosso & Lucro em Expansão 5A',
        shortName: 'Fosso em Expansão 5A',
        icon: '📈',
        color: 'teal',
        badgeClass: 'bg-teal-50 text-teal-950 border border-teal-300 font-bold',
        description: 'Empresas cujo Score de Qualidade cresceu +2,0 pts nos últimos 5 anos, com CAGR de Lucro ≥ 8% a.a., CAGR de Patrimônio ≥ 6% a.a. e 5/5 anos de lucro.',
        rationale: 'Identifica negócios onde o poder de precificação e as vantagens competitivas estão se alargando ano após ano.'
      }},
      {{
        id: 'CAT_HIGH_ROIC',
        name: 'Super ROIC / ROE (≥ 18%)',
        shortName: 'Super ROIC',
        icon: '🏰',
        color: 'emerald',
        badgeClass: 'bg-emerald-50 text-emerald-950 border border-emerald-300',
        description: 'Retorno sobre o Capital Investido (ou ROE para financeiras) ≥ 18%, sinalizando fossos econômicos profundos e capacidade de reinvestimento.',
        rationale: 'Medida direta de eficiência de alocação de capital e barreira de entrada intransponível contra concorrentes.'
      }},
      {{
        id: 'CAT_CLEAN_EARNINGS',
        name: 'Lucro Limpo & Recorrente (5/5 Anos)',
        shortName: 'Lucro Limpo',
        icon: '💎',
        color: 'teal',
        badgeClass: 'bg-teal-50 text-teal-950 border border-teal-300',
        description: 'Histórico auditado de 5 anos consecutivos sem qualquer exercício de prejuízo líquido e sem distorções contábeis não-recorrentes.',
        rationale: 'Filtro de resiliência e perenidade: empresas que atravessam oscilações do PIB e ciclos de juros preservando ininterruptamente o capital dos acionistas.'
      }},
      {{
        id: 'CAT_NET_CASH',
        name: 'Fortaleza de Caixa Líquido',
        shortName: 'Fortaleza Caixa Líq.',
        icon: '🛡️',
        color: 'emerald',
        badgeClass: 'bg-emerald-50 text-emerald-950 border border-emerald-300 font-bold',
        description: 'Empresas não-financeiras com Dívida Líquida estritamente negativa (caixa financeiro superior à dívida bancária total), Score ≥ 65, ROE ≥ 12% e 5/5 anos lucrativos.',
        rationale: 'Blindagem máxima de solvência: negócios imunes ao custo do crédito e juros altos, com balanço de fortaleza.'
      }},
      {{
        id: 'CAT_DISCOUNT',
        name: 'Assimetria de Valor 5A',
        shortName: 'Assimetria 5A',
        icon: '🟢',
        color: 'emerald',
        badgeClass: 'bg-emerald-50 text-emerald-950 border border-emerald-300 font-bold',
        description: 'Empresas com Score ≥ 65, 5/5 anos de lucro, negociando com P/L ≤ 11,0x e P/L abaixo da sua média histórica de 5 anos.',
        rationale: 'Qualidade comprada a preço de barganha: empresas com lucros recorrentes negociando na faixa inferior de seus múltiplos históricos.'
      }},
      {{
        id: 'CAT_DESCONTO_MOAT',
        name: 'Compounders a Preço Justo (GARP)',
        shortName: 'GARP Compounders',
        icon: '🔵',
        color: 'sky',
        badgeClass: 'bg-sky-50 text-sky-950 border border-sky-300 font-bold',
        description: 'Empresas de alta qualidade (Score ≥ 74, ROE ≥ 15%, 5/5 anos de lucro) negociando com P/L entre 10x e 17,5x abaixo do seu teto justo Munger.',
        rationale: 'A filosofia central de Warren Buffett e Charlie Munger: é muito melhor comprar uma empresa maravilhosa a um preço justo do que uma empresa medíocre a um preço maravilhoso.'
      }},
      {{
        id: 'CAT_GRAHAM',
        name: 'Desconto Graham 5A',
        shortName: 'Desconto Graham 5A',
        icon: '📐',
        color: 'cyan',
        badgeClass: 'bg-cyan-50 text-cyan-950 border border-cyan-300 font-bold',
        description: 'Desconto superior a 18% em relação ao Valor Intrínseco clássico de Benjamin Graham √(22,5 × LPA × VPA), com P/L abaixo da média de 5 anos e 5/5 anos de lucro.',
        rationale: 'Margem de segurança profunda da escola clássica de Value Investing aplicada exclusivamente sobre companhias comprovadamente lucrativas.'
      }},
      {{
        id: 'CAT_SPREAD_NTNB',
        name: 'Prêmio Real sobre NTN-B',
        shortName: 'Prêmio Real',
        icon: '📈',
        color: 'sky',
        badgeClass: 'bg-sky-50 text-sky-950 border border-sky-300',
        description: 'Earning Yield real (1 / P/L) superando o rendimento do Tesouro IPCA+ (NTN-B 2035) em mais de 2,0 pontos percentuais.',
        rationale: 'Régua de custo de oportunidade de Charlie Munger: o rendimento operacional dos lucros da empresa supera com folga a taxa real do título soberano livre de risco.'
      }},
      {{
        id: 'CAT_STRONG_NET_CASH_EV',
        name: 'Forte Caixa Líquido • Olhar EV/EBITDA',
        shortName: 'Caixa Forte • EV/EBITDA',
        icon: '💎',
        color: 'emerald',
        badgeClass: 'bg-emerald-50 text-emerald-950 border border-emerald-300',
        description: 'Caixa Líquido ou Disponibilidades representam fatia relevante do Market Cap (> 15%) ou EV/EBITDA ≤ 6,0x com dívida líquida negativa.',
        rationale: 'O P/L tradicional sobretaxa o valor do ativo ao desconsiderar a montanha de caixa desocupada. EV/EBITDA e EV/EBIT revelam a real barganha operacional.'
      }},
      {{
        id: 'CAT_DIVIDENDS',
        name: 'Vacas Leiteiras 5A',
        shortName: 'Vacas Leiteiras 5A',
        icon: '💰',
        color: 'cyan',
        badgeClass: 'bg-cyan-50 text-cyan-950 border border-cyan-300 font-bold',
        description: 'DY atual ≥ 5,8% com média 5A ≥ 5,0% (ou média 5A ≥ 5,8% com resiliência atual ≥ 4,8%), pelo menos 2 anos pagando ≥ 5,5%, Score ≥ 65, 5/5 anos de lucros comprovados e endividamento sob controle.',
        rationale: 'Renda passiva genuína e sustentável: elimina falsos picos de dividendos e seleciona pagadoras perenes que geram caixa real.'
      }},
      {{
        id: 'CAT_BAZIN_ARMORED',
        name: 'Bazin Blindado (DY ≥ 7% • Caixa Seguro)',
        shortName: 'Bazin Blindado',
        icon: '🛡️',
        color: 'emerald',
        badgeClass: 'bg-emerald-50 text-emerald-950 border border-emerald-300 font-bold',
        description: 'Dividend Yield ≥ 7,0% aliado a Payout ≤ 85% e estrutura financeira confortável (Caixa Líquido ou Dívida Líq./EBITDA ≤ 2,2x).',
        rationale: 'Filtragem máxima de renda passiva: proventos elevados respaldados por lucros recorrentes e balanço conservador, sem risco iminente de corte nos proventos.'
      }},
      {{
        id: 'CAT_EXPANSION',
        name: 'Lucro Acelerando (Expansão Trimestral)',
        shortName: 'Lucro Acelerando',
        icon: '⚡',
        color: 'emerald',
        badgeClass: 'bg-emerald-50 text-emerald-950 border border-emerald-300',
        description: 'Empresas cujo lucro líquido anualizado do trimestre mais recente (Run-Rate) supera em mais de 15% a média dos últimos 12 meses acumulados.',
        rationale: 'Rastreador de aceleração operacional recente: identifica momento contábil positivo, expansão de margens e alavancagem operacional antes da reprecificação total pelo consenso.'
      }},
      {{
        id: 'CAT_MOAT_EROSION',
        name: 'Alerta: Fosso em Erosão 5A',
        shortName: 'Fosso em Erosão 5A',
        icon: '⚠️',
        color: 'rose',
        badgeClass: 'bg-rose-50 text-rose-950 border border-rose-300 font-bold',
        description: 'Companhias cujo Moat Quality Score sofreu retração de 4,0 pontos ou mais nos últimos 5 anos (2022–2026).',
        rationale: 'Filtro de controle de risco (Value Trap Prevention): alerta quando uma empresa historicamente rentável sofre perda gradual de retorno sobre capital ou aumento de pressão financeira.'
      }},
      {{
        id: 'CAT_HIGH_DEBT',
        name: 'Alerta: Alavancagem Crítica (> 2,5x)',
        shortName: 'Alavancagem Crítica',
        icon: '🚨',
        color: 'rose',
        badgeClass: 'bg-rose-50 text-rose-950 border border-rose-300 font-bold',
        description: 'Empresas não-financeiras com Dívida Líquida / EBITDA superior a 2,5x em ambiente de taxas de juros elevadas.',
        rationale: 'Marcador de risco de solvência: despesas financeiras absorvem fatia relevante do resultado operacional, comprimindo o lucro líquido.'
      }},
      {{
        id: 'CAT_DECELERATION',
        name: 'Lucro em Retração (Desaceleração Trimestral)',
        shortName: 'Lucro em Retração',
        icon: '⚠️',
        color: 'amber',
        badgeClass: 'bg-amber-50 text-amber-950 border border-amber-300',
        description: 'Empresas cujo lucro trimestral recente anualizado está 20% ou mais abaixo do lucro acumulado nos últimos 12 meses.',
        rationale: 'Sinalizador preventivo de arrefecimento operacional ou pressão em margens que pode demandar cautela adicional.'
      }}
    ];

    function selectPortfolio(key) {{
      setFilter(key);
    }}

    function getPortfolioStocks(key) {{
      const DISTRESSED = new Set(['LIGT3', 'AMER3', 'OIBR3', 'AZUL4', 'GOLL4', 'CVCB3', 'BHIA3']);
      const valid = APP_DATA.stocks.filter(s => s.is_liquid_1m && !DISTRESSED.has(s.ticker));

      // Filtra ativos que possuem esta categoria atribuída nas até 5 etiquetas
      return valid.filter(s => {{
        const cats = getStockCategories(s);
        return cats.some(c => c.id === key);
      }}).sort((a, b) => (b.quality_score || 0) - (a.quality_score || 0));
    }}

    function renderPortfolios() {{
      // O Scanner B3 & Ativos unifica a visualização e KPIs das categorias via renderTable()
    }}

    let isTableFullWidth = true;

    function toggleTableFullWidth() {{
      openDossierDrawer(selectedTicker);
    }}

    function openSelectedInDossier() {{
      openDossierDrawer(selectedTicker);
    }}

    function openSelectedInMatrix() {{
      closeDossierDrawer();
      switchWorkspace('matrix');
    }}

    function openDedicatedCompanyPage(ticker) {{
      const t = ticker || selectedTicker || 'WEGE3';
      window.open('acoes/' + encodeURIComponent(t.toLowerCase()) + '/', '_blank');
    }}

    function switchMatrixX(metric) {{
      currentXMetric = metric;
      const btnPl = document.getElementById('btn-x-pl');
      const btnEy = document.getElementById('btn-x-ey');
      const lblAxis = document.getElementById('lbl-matrix-axis-x');
      
      if (metric === 'pl') {{
        if (btnPl) btnPl.className = 'px-2.5 py-0.5 rounded-md bg-amber-100 text-amber-900 font-bold border border-amber-300';
        if (btnEy) btnEy.className = 'px-2.5 py-0.5 rounded-md text-slate-600 hover:text-slate-900 font-medium';
        if (lblAxis) lblAxis.innerText = 'P/L (0-35x)';
      }} else {{
        if (btnPl) btnPl.className = 'px-2.5 py-0.5 rounded-md text-slate-600 hover:text-slate-900 font-medium';
        if (btnEy) btnEy.className = 'px-2.5 py-0.5 rounded-md bg-amber-100 text-amber-900 font-bold border border-amber-300';
        if (lblAxis) lblAxis.innerText = 'EY% (0-25%)';
      }}
      resetMatrixZoom();
    }}

    function switchBubbleColor(color) {{
      matrixColorMode = color;
      const sel = document.getElementById('sel-bubble-color');
      if (sel) sel.value = color;
      updateMatrixLegend();
      renderMatrix();
    }}

    function switchBubbleMetric(metric) {{
      matrixBubbleMetric = metric;
      const sel = document.getElementById('sel-bubble-metric');
      if (sel) sel.value = metric;
      renderMatrix();
    }}

    let matrixQuickQuadrant = 'ALL';
    let matrixQuickSector = 'ALL';

    function setMatrixQuickFilter(q) {{
      matrixQuickQuadrant = q;
      document.querySelectorAll('.matrix-qbtn').forEach(btn => {{
        btn.className = 'matrix-qbtn px-2.5 py-1 rounded-lg border text-xs font-semibold transition cursor-pointer bg-white text-slate-800 border-slate-300 hover:bg-slate-100 shadow-2xs';
      }});
      const activeBtn = document.getElementById('mqf-' + q);
      if (activeBtn) {{
        activeBtn.className = 'matrix-qbtn active px-2.5 py-1 rounded-lg border text-xs font-semibold transition cursor-pointer bg-emerald-700 text-white border-emerald-800 shadow-2xs';
      }}
      renderMatrix();
    }}

    function setMatrixSectorFilter(sec) {{
      matrixQuickSector = sec;
      renderMatrix();
    }}

    function toggleMatrixEdges() {{
      showMatrixEdges = !showMatrixEdges;
      const btn = document.getElementById('btnToggleMatrixEdges');
      const label = document.getElementById('toggleMatrixEdgesLabel');
      const icon = document.getElementById('toggleMatrixEdgesIcon');
      if (btn && label) {{
        if (showMatrixEdges) {{
          btn.className = 'px-2.5 py-0.5 rounded-md border border-emerald-600 bg-emerald-50 text-emerald-900 text-[11px] font-bold transition cursor-pointer flex items-center gap-1.5 shadow-3xs';
          label.innerText = 'Ocultar da borda';
          if (icon) icon.innerText = '✕';
        }} else {{
          btn.className = 'px-2.5 py-0.5 rounded-md border border-slate-300 bg-white hover:bg-slate-50 text-slate-700 text-[11px] font-semibold transition cursor-pointer flex items-center gap-1.5 shadow-3xs';
          label.innerText = 'Mostrar na borda';
          if (icon) icon.innerText = '📌';
        }}
      }}
      renderMatrix();
    }}

    function populateMatrixSectorSelect() {{
      const sel = document.getElementById('matrixSectorQuickSelect');
      if (!sel || sel.options.length > 1) return;
      const sectors = Array.from(new Set(APP_DATA.stocks.map(s => s.setor).filter(Boolean))).sort();
      sectors.forEach(sec => {{
        const opt = document.createElement('option');
        opt.value = sec;
        opt.textContent = sec;
        sel.appendChild(opt);
      }});
    }}

    function getMatrixBaseConfig() {{
      const isPl = currentXMetric === 'pl';
      const baseXMin = 0;
      const baseXMax = isPl ? 35.0 : 25.0;
      const baseYMin = 20.0;
      const baseYMax = 100.0;
      const baseSpanX = baseXMax - baseXMin;
      const baseSpanY = baseYMax - baseYMin;
      const baseCenterX = (baseXMax + baseXMin) / 2;
      const baseCenterY = (baseYMax + baseYMin) / 2;
      return {{ isPl, baseXMin, baseXMax, baseYMin, baseYMax, baseSpanX, baseSpanY, baseCenterX, baseCenterY }};
    }}

    function calcMatrixZoomTarget(targetZoom, clientX, clientY) {{
      const cfg = getMatrixBaseConfig();
      const padL = 70, padR = 30, padT = 35, padB = 55;
      const w = 1200, h = 700;
      const innerW = w - padL - padR;
      const innerH = h - padT - padB;

      const finalZoom = Math.min(8.0, Math.max(1.0, targetZoom));

      if (finalZoom <= 1.01) {{
        return {{
          zoom: 1.0,
          centerX: cfg.baseCenterX,
          centerY: cfg.baseCenterY
        }};
      }}

      const svg = document.getElementById('matrixSvg');
      let focalSvgX = padL + innerW / 2;
      let focalSvgY = padT + innerH / 2;

      if (svg && clientX !== undefined && clientY !== undefined) {{
        try {{
          const pt = svg.createSVGPoint();
          pt.x = clientX;
          pt.y = clientY;
          const ctm = svg.getScreenCTM();
          if (ctm) {{
            const svgP = pt.matrixTransform(ctm.inverse());
            focalSvgX = Math.max(padL, Math.min(padL + innerW, svgP.x));
            focalSvgY = Math.max(padT, Math.min(padT + innerH, svgP.y));
          }} else {{
            const rect = svg.getBoundingClientRect();
            if (rect.width > 0 && rect.height > 0) {{
              focalSvgX = Math.max(padL, Math.min(padL + innerW, ((clientX - rect.left) / rect.width) * w));
              focalSvgY = Math.max(padT, Math.min(padT + innerH, ((clientY - rect.top) / rect.height) * h));
            }}
          }}
        }} catch (err) {{
          const rect = svg.getBoundingClientRect();
          if (rect.width > 0 && rect.height > 0) {{
            focalSvgX = Math.max(padL, Math.min(padL + innerW, ((clientX - rect.left) / rect.width) * w));
            focalSvgY = Math.max(padT, Math.min(padT + innerH, ((clientY - rect.top) / rect.height) * h));
          }}
        }}
      }}

      const curSpanX = cfg.baseSpanX / matrixZoom;
      const curSpanY = cfg.baseSpanY / matrixZoom;
      const curXMin = matrixCenterX - curSpanX / 2;
      const curYMin = matrixCenterY - curSpanY / 2;

      const normX = (focalSvgX - padL) / innerW;
      const normY = 1.0 - (focalSvgY - padT) / innerH;

      const dataX = curXMin + normX * curSpanX;
      const dataY = curYMin + normY * curSpanY;

      const newSpanX = cfg.baseSpanX / finalZoom;
      const newSpanY = cfg.baseSpanY / finalZoom;

      let targetCenterX = dataX + (0.5 - normX) * newSpanX;
      let targetCenterY = dataY + (0.5 - normY) * newSpanY;

      // Protecao de borda contra afastamento excessivo da area de dados
      const marginX = newSpanX * 0.45;
      const marginY = newSpanY * 0.45;
      targetCenterX = Math.max(cfg.baseXMin - marginX, Math.min(cfg.baseXMax + marginX, targetCenterX));
      targetCenterY = Math.max(cfg.baseYMin - marginY, Math.min(cfg.baseYMax + marginY, targetCenterY));

      return {{
        zoom: finalZoom,
        centerX: targetCenterX,
        centerY: targetCenterY
      }};
    }}

    let matrixAnimFrame = null;

    function smoothAnimateZoom(targetZoom, clientX, clientY, durationMs = 180) {{
      if (matrixAnimFrame) {{
        cancelAnimationFrame(matrixAnimFrame);
        matrixAnimFrame = null;
      }}

      // Limpar eventuais transformacoes de GPU ativas
      const bgLayer = document.getElementById('matrixBackgroundLayer');
      if (bgLayer) bgLayer.removeAttribute('transform');
      const bubbles = document.getElementById('matrixBubblesGroup');
      if (bubbles) {{
        bubbles.removeAttribute('transform');
        const kids = bubbles.children;
        for (let i = 0; i < kids.length; i++) kids[i].removeAttribute('transform');
      }}

      const target = calcMatrixZoomTarget(targetZoom, clientX, clientY);
      const startZoom = matrixZoom;
      const finalZoom = target.zoom;
      const startCenterX = matrixCenterX;
      const startCenterY = matrixCenterY;
      const targetCenterX = target.centerX;
      const targetCenterY = target.centerY;

      if (Math.abs(finalZoom - startZoom) < 0.005 &&
          Math.abs(targetCenterX - startCenterX) < 0.005 &&
          Math.abs(targetCenterY - startCenterY) < 0.005) {{
        return;
      }}

      const startTime = performance.now();
      const easeOut = (t) => 1 - Math.pow(1 - t, 3);

      function step(now) {{
        const elapsed = now - startTime;
        const progress = Math.min(1, elapsed / durationMs);
        const ease = easeOut(progress);

        matrixZoom = startZoom + (finalZoom - startZoom) * ease;
        matrixCenterX = startCenterX + (targetCenterX - startCenterX) * ease;
        matrixCenterY = startCenterY + (targetCenterY - startCenterY) * ease;

        updateZoomLabel();
        renderMatrix();

        if (progress < 1) {{
          matrixAnimFrame = requestAnimationFrame(step);
        }} else {{
          matrixAnimFrame = null;
          matrixZoom = finalZoom;
          matrixCenterX = targetCenterX;
          matrixCenterY = targetCenterY;
          updateZoomLabel();
          renderMatrix();
        }}
      }}

      matrixAnimFrame = requestAnimationFrame(step);
    }}

    function zoomMatrix(factor) {{
      smoothAnimateZoom(matrixZoom * factor);
    }}

    function resetMatrixZoom() {{
      smoothAnimateZoom(1.0);
    }}

    function updateZoomLabel() {{
      const isZoomed = matrixZoom > 1.05;
      const pct = Math.round(matrixZoom * 100) + '%';
      const lbl = document.getElementById('matrixZoomLabel');
      if (lbl) lbl.innerText = matrixZoom.toFixed(1) + 'x';
      const mobLbl = document.getElementById('matrixMobileZoomPercent');
      if (mobLbl) {{
        mobLbl.innerHTML = isZoomed ? `↺ ${{pct}}` : pct;
      }}
      const mobResetBtn = document.getElementById('matrixMobileResetBtn');
      if (mobResetBtn) {{
        if (isZoomed) {{
          mobResetBtn.classList.add('bg-emerald-50', 'text-emerald-800', 'border-emerald-300');
          mobResetBtn.classList.remove('text-slate-700');
        }} else {{
          mobResetBtn.classList.remove('bg-emerald-50', 'text-emerald-800', 'border-emerald-300');
          mobResetBtn.classList.add('text-slate-700');
        }}
      }}
    }}

    function hideMatrixTouchHint() {{
      const hint = document.getElementById('matrixTouchHint');
      if (hint && !hint.classList.contains('hidden')) {{
        hint.style.opacity = '0';
        setTimeout(() => {{
          if (hint) hint.classList.add('hidden');
        }}, 350);
      }}
    }}

    function showMobileMatrixSelectedCard(s) {{
      if (!s) return;
      const card = document.getElementById('matrixMobileSelectedCard');
      if (!card) return;
      const logoEl = document.getElementById('mobCardLogo');
      const tickerEl = document.getElementById('mobCardTicker');
      const scoreEl = document.getElementById('mobCardScore');
      const empresaEl = document.getElementById('mobCardEmpresa');
      const plEl = document.getElementById('mobCardPl');
      const tagEl = document.getElementById('mobCardTag');

      if (logoEl) logoEl.innerHTML = getStockLogoHtml(s.ticker, s.empresa, 'w-6 h-6');
      if (tickerEl) tickerEl.innerText = s.ticker;
      if (scoreEl) {{
        scoreEl.innerText = `Moat ${{formatNumberBR(s.quality_score, 0)}}/100`;
        scoreEl.className = (s.quality_score >= 80)
          ? 'text-[10px] px-1.5 py-0.2 rounded font-bold bg-emerald-100 text-emerald-900 border border-emerald-300'
          : ((s.quality_score >= 65)
              ? 'text-[10px] px-1.5 py-0.2 rounded font-bold bg-blue-100 text-blue-900 border border-blue-300'
              : 'text-[10px] px-1.5 py-0.2 rounded font-bold bg-slate-100 text-slate-800 border border-slate-300');
      }}
      if (empresaEl) empresaEl.innerText = s.empresa || '';
      if (plEl) {{
        plEl.innerText = (s.pl !== null && s.pl > 0) ? `${{formatNumberBR(s.pl, 1)}}x` : 'Prejuízo (N/D)';
      }}
      if (tagEl) {{
        tagEl.innerText = s.entry_status ? s.entry_status.replace(/^[🔴🟢🔵🟡⚠️🛑\s]+/, '') : 'Análise Munger';
        tagEl.style.color = s.entry_color || '#004B49';
      }}

      card.classList.remove('hidden');
      hideMatrixTouchHint();
    }}

    function closeMobileSelectedCard() {{
      const card = document.getElementById('matrixMobileSelectedCard');
      if (card) card.classList.add('hidden');
    }}

    function zoomMatrixTo(targetZoom, clientX, clientY) {{
      smoothAnimateZoom(targetZoom, clientX, clientY, 200);
    }}

    function zoomMatrixAt(factor, clientX, clientY) {{
      smoothAnimateZoom(matrixZoom * factor, clientX, clientY, 200);
    }}

    function selectTicker(t) {{
      selectedTicker = t;
      const topBadge = document.getElementById('topSelectedTickerBadge');
      if (topBadge) topBadge.innerText = t;
      const s = (typeof APP_DATA !== 'undefined' && APP_DATA && APP_DATA.stocks) 
        ? APP_DATA.stocks.find(item => item.ticker === t) 
        : null;
      if (s) showMobileMatrixSelectedCard(s);
      renderDiagnosis();
      renderMatrix();
      renderTable();
    }}

    function sortTable(col) {{
      if (currentSortCol === col) {{
        currentSortAsc = !currentSortAsc;
      }} else {{
        currentSortCol = col;
        currentSortAsc = false;
      }}
      renderTable();
    }}

    // RENDERIZAR TABELA COMPLETA COM MULTIPLOS E INDICADORES (10 COLUNAS DE ALTA DECISAO)
    function renderTable() {{
      const stocks = getFilteredStocks();
      stocks.sort((a, b) => {{
        let vA, vB;
        if (currentSortCol === 'roic') {{
          const aValid = !a.is_financial && a.roic !== null && a.roic !== undefined;
          const bValid = !b.is_financial && b.roic !== null && b.roic !== undefined;
          if (!aValid && !bValid) return 0;
          if (!aValid) return 1;
          if (!bValid) return -1;
          return currentSortAsc ? (a.roic - b.roic) : (b.roic - a.roic);
        }} else if (currentSortCol === 'roe') {{
          const aValid = a.roe !== null && a.roe !== undefined;
          const bValid = b.roe !== null && b.roe !== undefined;
          if (!aValid && !bValid) return 0;
          if (!aValid) return 1;
          if (!bValid) return -1;
          return currentSortAsc ? (a.roe - b.roe) : (b.roe - a.roe);
        }} else if (currentSortCol === 'pl') {{
          const aValid = a.pl !== null && a.pl !== undefined && a.pl > 0;
          const bValid = b.pl !== null && b.pl !== undefined && b.pl > 0;
          if (!aValid && !bValid) return 0;
          if (!aValid) return 1;
          if (!bValid) return -1;
          return currentSortAsc ? (a.pl - b.pl) : (b.pl - a.pl);
        }} else if (currentSortCol === 'div_liq_ebitda') {{
          const aValid = !a.is_financial && a.div_liq_ebitda !== null && a.div_liq_ebitda !== undefined;
          const bValid = !b.is_financial && b.div_liq_ebitda !== null && b.div_liq_ebitda !== undefined;
          if (!aValid && !bValid) return 0;
          if (!aValid) return 1;
          if (!bValid) return -1;
          return currentSortAsc ? (a.div_liq_ebitda - b.div_liq_ebitda) : (b.div_liq_ebitda - a.div_liq_ebitda);
        }} else if (currentSortCol === 'ev_ebitda') {{
          const aValid = !a.is_financial && a.ev_ebitda !== null && a.ev_ebitda !== undefined && a.ev_ebitda > 0;
          const bValid = !b.is_financial && b.ev_ebitda !== null && b.ev_ebitda !== undefined && b.ev_ebitda > 0;
          if (!aValid && !bValid) return 0;
          if (!aValid) return 1;
          if (!bValid) return -1;
          return currentSortAsc ? (a.ev_ebitda - b.ev_ebitda) : (b.ev_ebitda - a.ev_ebitda);
        }} else if (currentSortCol === 'ey_spread') {{
          const aValid = a.ey_spread !== null && a.ey_spread !== undefined;
          const bValid = b.ey_spread !== null && b.ey_spread !== undefined;
          if (!aValid && !bValid) return 0;
          if (!aValid) return 1;
          if (!bValid) return -1;
          return currentSortAsc ? (a.ey_spread - b.ey_spread) : (b.ey_spread - a.ey_spread);
        }} else {{
          vA = a[currentSortCol];
          vB = b[currentSortCol];
        }}
        if (vA === null || vA === undefined) return 1;
        if (vB === null || vB === undefined) return -1;
        if (typeof vA === 'string') return currentSortAsc ? vA.localeCompare(vB) : vB.localeCompare(vA);
        return currentSortAsc ? vA - vB : vB - vA;
      }});

      // 1. Metadados e Títulos da Categoria/Filtro
      const baseMeta = BASE_FILTER_META;

      const foundCat = (typeof CATEGORY_DEFINITIONS !== 'undefined') ? CATEGORY_DEFINITIONS.find(c => c.id === currentFilter) : null;
      const meta = baseMeta[currentFilter] || (foundCat ? {{ name: foundCat.name, icon: foundCat.icon, rationale: foundCat.rationale }} : {{ name: 'Filtro Ativo: ' + currentFilter, icon: '📋', rationale: 'Critério quantitativo fundamentalista auditado pela plataforma.' }});

      const activeTitleEl = document.getElementById('catActiveTitle');
      if (activeTitleEl) activeTitleEl.innerHTML = `<span>${{meta.icon}}</span> ${{meta.name.toUpperCase()}}`;

      const activeCountEl = document.getElementById('catActiveCount');
      if (activeCountEl) activeCountEl.innerText = `${{stocks.length}} ativos qualificados`;

      const activeRationaleEl = document.getElementById('catActiveRationale');
      if (activeRationaleEl) activeRationaleEl.innerText = meta.rationale;

      const tableTitleEl = document.getElementById('catTableTitle');
      if (tableTitleEl) tableTitleEl.innerHTML = `<span>${{meta.icon}}</span> ATIVOS ENQUADRADOS: ${{meta.name.toUpperCase()}}`;

      const tableSubtitleEl = document.getElementById('catTableSubtitle');
      if (tableSubtitleEl) tableSubtitleEl.innerText = `(${{stocks.length}} ativos na B3)`;

      // 2. Cálculo dos Indicadores Médios da Categoria
      let sumPl = 0, countPl = 0;
      let sumRoic = 0, countRoic = 0;
      let sumDy = 0, countDy = 0;
      let sumSpread = 0, countSpread = 0;
      let sumScore = 0;

      stocks.forEach(s => {{
        sumScore += (s.quality_score || 0);
        if (s.pl !== null && s.pl > 0 && s.pl < 60) {{
          sumPl += s.pl;
          countPl++;
        }}
        const roicVal = s.is_financial ? s.roe : (s.roic || s.roe);
        if (roicVal !== null && roicVal !== undefined && roicVal > 0) {{
          sumRoic += roicVal;
          countRoic++;
        }}
        if (s.div_yield !== null && s.div_yield > 0) {{
          sumDy += s.div_yield;
          countDy++;
        }}
        if (s.ey_spread !== null && s.ey_spread !== undefined) {{
          sumSpread += s.ey_spread;
          countSpread++;
        }}
      }});

      const avgPl = countPl > 0 ? (sumPl / countPl) : 0;
      const avgRoic = countRoic > 0 ? (sumRoic / countRoic) : 0;
      const avgDy = countDy > 0 ? (sumDy / countDy) : 0;
      const avgSpread = countSpread > 0 ? (sumSpread / countSpread) : 0;
      const avgScore = stocks.length > 0 ? (sumScore / stocks.length) : 0;

      const elTotal = document.getElementById('kp-cat-total');
      if (elTotal) elTotal.innerText = stocks.length + ' ativos';

      const elPl = document.getElementById('kp-cat-pl');
      if (elPl) {{
        elPl.innerText = avgPl > 0 ? formatNumberBR(avgPl, 1, 'x') : 'N/D';
        elPl.className = 'text-base font-bold font-mono ' + getColorPl(avgPl);
      }}

      const elRoic = document.getElementById('kp-cat-roic');
      if (elRoic) {{
        elRoic.innerText = avgRoic > 0 ? formatNumberBR(avgRoic * 100, 1, '%') : 'N/D';
        elRoic.className = 'text-base font-bold font-mono ' + getColorRoe(avgRoic);
      }}

      const elDy = document.getElementById('kp-cat-dy');
      if (elDy) {{
        elDy.innerText = avgDy > 0 ? formatNumberBR(avgDy * 100, 1, '%') : 'N/D';
        elDy.className = 'text-base font-bold font-mono ' + getColorDy(avgDy);
      }}

      const elSpread = document.getElementById('kp-cat-spread');
      if (elSpread) {{
        elSpread.innerText = countSpread > 0 ? (avgSpread > 0 ? '+' : '') + formatNumberBR(avgSpread, 1, '%') : 'N/D';
        elSpread.className = 'text-base font-bold font-mono ' + getColorSpread(avgSpread);
      }}

      const elScore = document.getElementById('kp-cat-score');
      if (elScore) {{
        elScore.innerText = avgScore > 0 ? formatNumberBR(avgScore, 1, ' pts') : 'N/D';
        elScore.className = 'text-base font-bold font-mono ' + (avgScore >= 80 ? 'text-emerald-700' : (avgScore >= 65 ? 'text-indigo-800' : 'text-slate-800'));
      }}

      const cntBadge = document.getElementById('tableCountBadge');
      if (cntBadge) cntBadge.innerText = stocks.length + ' ativos';

      // 3. Renderizar Linhas na Tabela de Ativos
      const tbody = document.getElementById('stocksTableBody');
      if (!tbody) return;
      tbody.innerHTML = '';

      if (stocks.length === 0) {{
        tbody.innerHTML = `
          <tr>
            <td colspan="11" class="py-12 text-center text-slate-500 font-mono text-xs">
              <div class="flex flex-col items-center justify-center gap-2">
                <span class="text-2xl">🔍</span>
                <span class="font-bold text-slate-700">Nenhum ativo encontrado para os filtros selecionados.</span>
                <span class="text-slate-400 text-[11px]">Tente desmarcar algum critério de liquidez ou selecionar "Todos os Setores".</span>
                <button onclick="setFilter('ALL')" class="mt-2 px-3 py-1 bg-emerald-50 hover:bg-emerald-100 text-emerald-800 font-bold rounded-lg text-xs border border-emerald-300 transition cursor-pointer">
                  Mostrar Todos os Ativos
                </button>
              </div>
            </td>
          </tr>
        `;
        return;
      }}

      stocks.forEach((s, idx) => {{
        const isSelected = s.ticker === selectedTicker;
        const tr = document.createElement('tr');
        const rowBg = isSelected ? 'bg-[#E6F4F1] border-l-4 border-[#00A887] font-bold' : (idx % 2 === 0 ? 'bg-white' : 'bg-[#FAFAF7]');
        tr.className = `cursor-pointer transition duration-150 hover:bg-[#F4F9F8] ${{rowBg}}`;
        tr.onclick = (e) => {{
          if (e.target.closest('button')) return;
          selectTicker(s.ticker);
          openDossierDrawer(s.ticker);
        }};

        // P/L e Run-Rate
        let rrStr = '';
        let rrColor = 'text-slate-500';
        if (s.pl_run_rate !== null && s.pl_run_rate !== undefined) {{
          rrStr = 'RR: ' + formatNumberBR(s.pl_run_rate, 1, 'x');
          if (s.pl !== null && s.pl > 0) {{
            if (s.pl_run_rate < s.pl * 0.85) rrColor = 'text-[#004B49] font-bold';
            else if (s.pl_run_rate > s.pl * 1.25) rrColor = 'text-amber-700 font-bold';
          }}
        }}

        // ROIC e ROE
        const roicDisplay = s.is_financial ? '<span class="text-[10px] text-slate-400 font-sans font-normal">N/A (Bancos)</span>' : formatPercent(s.roic);
        const roicColor = s.is_financial ? 'text-slate-400' : getColorRoic(s.roic);
        const roeDisplay = formatPercent(s.roe);
        const roeColor = getColorRoe(s.roe);

        // Dívida Líquida
        let debtDisplay = 'N/D';
        let debtClass = getColorDebt(s.div_liq_ebitda, s.is_financial);
        if (s.is_financial && !isNetCashStock(s)) {{
          debtDisplay = '<span class="text-[10px] text-[#004B49] font-semibold">Banco (Basileia)</span>';
        }} else if (isNetCashStock(s)) {{
          debtDisplay = '<span class="px-2 py-0.5 rounded-full text-[9px] font-bold bg-[#E6F4F1] text-[#004B49] border border-[#BCE5DC]">Caixa Líq.</span>';
        }} else if (s.div_liq_ebitda !== null) {{
          debtDisplay = formatNumberBR(s.div_liq_ebitda, 1, 'x');
        }}

        // Score Badge
        const scoreBadgeClass = s.quality_score >= 80 
          ? 'bg-[#E6F4F1] text-[#004B49] border border-[#BCE5DC] font-bold' 
          : (s.quality_score >= 65 ? 'bg-amber-50 text-amber-900 border border-amber-300 font-bold' : 'bg-slate-50 text-slate-700 border border-slate-200');

        // Categorias atribuídas (Status Pills Minimalistas deduplicadas para exibição limpa)
        const categories = getDisplayStockCategories(s);
        const tagsHtml = categories.slice(0, 4).map(c => `
          <button onclick="event.stopPropagation(); setFilter('${{c.id}}')" class="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[9.5px] font-mono font-medium ${{c.bgClass}} hover:brightness-95 transition cursor-pointer" title="Filtrar por ${{c.label}}">
            <span class="w-1.5 h-1.5 rounded-full ${{c.ledClass}} inline-block"></span>
            <span>${{c.shortLabel || c.label}}</span>
          </button>
        `).join('');

        const evDisplay = s.is_financial 
          ? '<span class="text-[10px] text-slate-400 font-sans font-normal">N/A (Bancos)</span>' 
          : ((s.ev_ebitda !== null && s.ev_ebitda !== undefined && s.ev_ebitda > 0) ? formatMultiple(s.ev_ebitda) : 'N/D');

        const spreadStr = (s.ey_spread !== null && s.ey_spread !== undefined) 
          ? (s.ey_spread > 0 ? '+' : '') + formatNumberBR(s.ey_spread, 1, '%') 
          : 'N/D';
        const spreadClass = getColorSpread(s.ey_spread);

        // Destaque de Quadrante Q1 (Score >= 75 e P/L <= 14x e P/L > 0)
        const isQ1 = (s.quality_score >= 75 && s.pl !== null && s.pl > 0 && s.pl <= 14.0);
        const q1BadgeHtml = isQ1 
          ? '<span class="text-[8.5px] px-1.5 py-0.2 rounded font-mono font-bold bg-[#E6F4F1] text-[#004B49] border border-[#BCE5DC] flex items-center gap-1 shadow-3xs" title="Quadrante 1: Score ≥ 75 e P/L ≤ 14x (Valor &amp; Qualidade)"><span class="w-1.5 h-1.5 rounded-full bg-[#00A887]"></span>Q1 • Valor &amp; Qualidade</span>' 
          : '';

        tr.innerHTML = `
          <td class="py-3.5 px-3 border-b border-[#E7E7E2]">
            <div class="flex items-center gap-2.5">
              ${{getStockLogoHtml(s.ticker, s.empresa, 'w-7 h-7')}}
              <div class="flex flex-col min-w-0">
                <div class="flex items-center gap-1.5 leading-none flex-wrap">
                  <span class="text-xs font-bold text-slate-900 tracking-wide font-mono">${{s.ticker}}</span>
                  ${{q1BadgeHtml}}
                  <span class="text-[9px] px-1.5 py-0.2 rounded-full font-mono font-bold ${{s.is_latest_balanco ? 'bg-[#E6F4F1] text-[#004B49] border border-[#BCE5DC]' : 'bg-slate-100 text-slate-600 border border-slate-200'}}">${{s.tri_balanco || '2T26'}}</span>
                  ${{s.is_distorted ? '<span class="text-[8px] px-1 py-0.2 rounded bg-amber-100 text-amber-900 font-semibold" title="' + (s.distortion_label || 'Distorção Contábil') + '">Dist.</span>' : ''}}
                  <a href="acoes/${{s.ticker.toLowerCase()}}/" onclick="event.stopPropagation();" class="text-slate-400 hover:text-[#00A887] transition p-0.5" title="Abrir análise de ${{s.ticker}}">
                    <svg class="w-3.5 h-3.5 stroke-[2] inline-block" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
                  </a>
                </div>
                <div class="text-[11.5px] text-slate-600 font-sans font-medium truncate max-w-[150px] leading-tight mt-0.5" title="${{s.empresa}} - ${{s.setor || ''}}">${{s.empresa}}</div>
              </div>
            </div>
          </td>
          <td class="py-3.5 px-2 text-xs text-right font-mono font-bold text-slate-900 border-b border-[#E7E7E2] tabular-nums">${{formatCurrency(s.cotacao)}}</td>
          <td class="py-3.5 px-2 text-center border-b border-[#E7E7E2]">
            <span class="px-2.5 py-0.5 rounded-full font-bold text-[11px] tabular-nums ${{scoreBadgeClass}}" title="Moat Score: ${{formatNumberBR(s.quality_score, 1)}} / 100">
              ${{formatNumberBR(s.quality_score, 1)}}
            </span>
          </td>
          <td class="py-3.5 px-2.5 text-right font-mono border-b border-[#E7E7E2] tabular-nums">
            <div class="text-xs font-semibold ${{getColorPl(s.pl)}} leading-tight">${{formatMultiple(s.pl)}}</div>
            ${{rrStr ? '<div class="text-[9px] ' + rrColor + ' leading-none mt-0.5" title="P/L Run-Rate">' + rrStr + '</div>' : ''}}
          </td>
          <td class="py-3.5 px-2 text-xs text-right font-mono border-b border-[#E7E7E2] text-slate-800 font-medium tabular-nums">
            ${{evDisplay}}
          </td>
          <td class="py-3.5 px-2 text-xs text-right font-mono font-semibold border-b border-[#E7E7E2] tabular-nums ${{roicColor}}">${{roicDisplay}}</td>
          <td class="py-3.5 px-2 text-xs text-right font-mono font-semibold border-b border-[#E7E7E2] tabular-nums ${{roeColor}}">${{roeDisplay}}</td>
          <td class="py-3.5 px-2 text-xs text-right font-mono font-bold border-b border-[#E7E7E2] tabular-nums ${{getColorDy(s.div_yield)}}">${{formatPercent(s.div_yield)}}</td>
          <td class="py-3.5 px-2 text-xs text-right font-mono border-b border-[#E7E7E2] tabular-nums ${{debtClass}}">${{debtDisplay}}</td>
          <td class="py-3.5 px-2.5 text-xs text-right font-mono font-bold border-b border-[#E7E7E2] tabular-nums ${{spreadClass}}">
            ${{spreadStr}}
          </td>
          <td class="py-3.5 px-3 border-b border-[#E7E7E2]">
            <div class="flex flex-wrap items-center gap-1.5 max-w-[280px]">
              ${{tagsHtml}}
            </div>
          </td>
        `;
        tbody.appendChild(tr);
      }});
    }}

    // RENDERIZAR MATRIZ MUNGER 2X2 EM SVG COM ZOOM, PAN E 3ª DIMENSÃO
    function renderMatrix() {{
      const svg = document.getElementById('matrixSvg');
      if (!svg) return;
      svg.innerHTML = '';

      populateMatrixSectorSelect();

      const isPl = currentXMetric === 'pl';
      const limiarQuality = 80.0;
      const limiarValuation = isPl ? 15.38 : 6.5;

      let baseStocks = getFilteredStocks();

      if (matrixQuickSector && matrixQuickSector !== 'ALL') {{
        baseStocks = baseStocks.filter(s => (s.setor || '').trim().toLowerCase() === matrixQuickSector.trim().toLowerCase());
      }}

      if (matrixQuickQuadrant === 'COMPOUNDERS') {{
        baseStocks = baseStocks.filter(s => (s.quality_score || 0) >= 80.0 && (isPl ? (s.pl !== null && s.pl > 0 && s.pl <= limiarValuation) : (s.earnings_yield_pct >= 6.5)));
      }} else if (matrixQuickQuadrant === 'TIER1') {{
        baseStocks = baseStocks.filter(s => (s.quality_score || 0) >= 80.0);
      }} else if (matrixQuickQuadrant === 'TIER1_2') {{
        baseStocks = baseStocks.filter(s => (s.quality_score || 0) >= 65.0);
      }} else if (matrixQuickQuadrant === 'BELOW_NTNB') {{
        baseStocks = baseStocks.filter(s => (isPl ? (s.pl !== null && s.pl > 0 && s.pl <= limiarValuation) : (s.earnings_yield_pct >= 6.5)));
      }}

      // Segmentação dos ativos: todos os ativos com lucro na matriz original, apenas prejuízos fora
      const inRangeStocks = baseStocks.filter(s => s.pl !== null && s.pl > 0);
      const lossStocks = baseStocks.filter(s => s.pl === null || s.pl <= 0);

      const cntIn = inRangeStocks.length;
      const cntLoss = lossStocks.length;

      // Atualizar o contador discreto abaixo dos controles da Matriz
      const edgeStatusEl = document.getElementById('matrixEdgeStatusText');
      if (edgeStatusEl) {{
        if (showMatrixEdges) {{
          edgeStatusEl.innerHTML = `Exibindo <b class="text-emerald-700 font-bold">${{cntIn + cntLoss}}</b> ativos no gráfico (${{cntIn}} na matriz + <b class="text-rose-700 font-bold">${{cntLoss}}</b> com prejuízo fixados na borda esquerda)`;
        }} else {{
          edgeStatusEl.innerHTML = `Exibindo <b class="text-slate-900 font-bold">${{cntIn}}</b> ativos com lucro na matriz (fora da matriz: <b class="text-rose-700 font-bold">${{cntLoss}}</b> com prejuízo LTM)`;
        }}
      }}

      let stocks = [];
      if (!showMatrixEdges) {{
        stocks = inRangeStocks.map(s => Object.assign({{}}, s, {{ edgePlacement: 'none' }}));
      }} else {{
        stocks = [
          ...inRangeStocks.map(s => Object.assign({{}}, s, {{ edgePlacement: 'none' }})),
          ...lossStocks.map(s => Object.assign({{}}, s, {{ edgePlacement: 'left_loss' }}))
        ];
      }}

      const padL = 70, padR = 30, padT = 35, padB = 55;
      const w = 1200, h = 700;
      const innerW = w - padL - padR;
      const innerH = h - padT - padB;

      const cfg = getMatrixBaseConfig();
      const baseXMin = cfg.baseXMin;
      const baseXMax = cfg.baseXMax;
      const baseYMin = cfg.baseYMin;
      const baseYMax = cfg.baseYMax;

      const spanX = cfg.baseSpanX / matrixZoom;
      const spanY = cfg.baseSpanY / matrixZoom;
      const curXMin = matrixCenterX - spanX / 2;
      const curXMax = matrixCenterX + spanX / 2;
      const curYMin = matrixCenterY - spanY / 2;
      const curYMax = matrixCenterY + spanY / 2;

      const scaleX = (x) => padL + ((x - curXMin) / (curXMax - curXMin)) * innerW;
      const scaleY = (y) => padT + innerH - ((y - curYMin) / (curYMax - curYMin)) * innerH;

      // Normalização para 3ª dimensão das bolhas
      let maxBubbleVal = 1;
      if (matrixBubbleMetric === 'mcap') {{
        maxBubbleVal = Math.max(...stocks.map(s => (s.details && s.details.valor_mercado) || 0), 1);
      }} else if (matrixBubbleMetric === 'volume') {{
        maxBubbleVal = Math.max(...stocks.map(s => s.liq_2m || 0), 1);
      }}

      function calcRadius(s) {{
        if (matrixBubbleMetric === 'fixed') return 7.5;
        if (matrixBubbleMetric === 'mcap') {{
          const v = (s.details && s.details.valor_mercado) || 0;
          return 6.5 + Math.sqrt(Math.max(0, v) / maxBubbleVal) * 7.0;
        }}
        if (matrixBubbleMetric === 'volume') {{
          const v = s.liq_2m || 0;
          return 6.5 + Math.sqrt(Math.max(0, v) / maxBubbleVal) * 7.0;
        }}
        return 7.5;
      }}

      // Limiares dos 4 Quadrantes Estratégicos 2x2 e dos 4 Tiers de Qualidade (80 / 65 / 50 pts | NTN-B: 6,5% a.a. / 15,38x)
      const yCross = scaleY(limiarQuality);
      const yTier2 = scaleY(65.0);
      const yTier3 = scaleY(50.0);
      const yTopBand = scaleY(105.0);
      const yBotBand = scaleY(0.0);
      const xCross = scaleX(limiarValuation);

      // Estrutura SVG com ClipPath para que o Zoom & Pan nunca transborde os eixos
      let svgHtml = `
        <defs>
          <clipPath id="matrixPlotArea">
            <rect x="${{padL}}" y="${{padT}}" width="${{innerW}}" height="${{innerH}}" rx="4" />
          </clipPath>
        </defs>

        <!-- ÁREA DO GRÁFICO RESTRITA PELO CLIPPATH -->
        <g clip-path="url(#matrixPlotArea)">
          <!-- Camada de Fundo, Faixas dos 4 Tiers, Cortes e Watermarks -->
          <g id="matrixBackgroundLayer">
            <!-- Fundo Branco Base Clean -->
            <rect x="${{padL - 3000}}" y="${{padT - 3000}}" width="6000" height="6000" fill="#FFFFFF" />

            <!-- Faixas Horizontais Sutis dos 4 Tiers de Qualidade -->
            <rect x="${{padL}}" y="${{Math.min(yTopBand, yCross)}}" width="${{innerW}}" height="${{Math.max(0, Math.abs(yCross - yTopBand))}}" fill="#ECFDF5" opacity="0.42" />
            <rect x="${{padL}}" y="${{Math.min(yCross, yTier2)}}" width="${{innerW}}" height="${{Math.max(0, Math.abs(yTier2 - yCross))}}" fill="#F0FDFA" opacity="0.45" />
            <rect x="${{padL}}" y="${{Math.min(yTier2, yTier3)}}" width="${{innerW}}" height="${{Math.max(0, Math.abs(yTier3 - yTier2))}}" fill="#FFFBEB" opacity="0.32" />
            <rect x="${{padL}}" y="${{Math.min(yTier3, yBotBand)}}" width="${{innerW}}" height="${{Math.max(0, Math.abs(yBotBand - yTier3))}}" fill="#FFF1F2" opacity="0.38" />

            <!-- Linhas Divisórias dos 4 Tiers (80, 65 e 50 pts) & Corte Vertical NTN-B -->
            <line x1="${{padL}}" y1="${{yCross}}" x2="${{padL + innerW}}" y2="${{yCross}}" stroke="#059669" stroke-width="2" stroke-dasharray="6,4" opacity="0.85" />
            <line x1="${{padL}}" y1="${{yTier2}}" x2="${{padL + innerW}}" y2="${{yTier2}}" stroke="#0D9488" stroke-width="1.6" stroke-dasharray="5,4" opacity="0.75" />
            <line x1="${{padL}}" y1="${{yTier3}}" x2="${{padL + innerW}}" y2="${{yTier3}}" stroke="#D97706" stroke-width="1.5" stroke-dasharray="4,4" opacity="0.75" />
            <line x1="${{xCross}}" y1="${{padT}}" x2="${{xCross}}" y2="${{padT + innerH}}" stroke="#0284C7" stroke-width="2" stroke-dasharray="6,4" opacity="0.75" />

            <!-- Badges Visuais nos Cortes Tier 1 (80), Tier 2 (65), Tier 3 (50), Tier 4 (<50) e NTN-B -->
            <g class="pointer-events-none select-none">
              ${{yCross >= padT + 10 && yCross <= padT + innerH - 10 ? `
                <rect x="${{padL + 12}}" y="${{yCross - 11}}" width="218" height="21" rx="4" fill="#ECFDF5" stroke="#6EE7B7" stroke-width="1" />
                <text x="${{padL + 18}}" y="${{yCross + 3.5}}" fill="#065F46" font-size="10.5" font-family="JetBrains Mono" font-weight="800">🏆 Corte Tier 1: Wide Moat (≥ 80 pts)</text>
              ` : ''}}

              ${{yTier2 >= padT + 10 && yTier2 <= padT + innerH - 10 ? `
                <rect x="${{padL + 12}}" y="${{yTier2 - 11}}" width="246" height="21" rx="4" fill="#F0FDFA" stroke="#99F6E4" stroke-width="1" />
                <text x="${{padL + 18}}" y="${{yTier2 + 3.5}}" fill="#0F766E" font-size="10.5" font-family="JetBrains Mono" font-weight="800">🛡️ Corte Tier 2: Empresa Sólida (≥ 65 pts)</text>
              ` : ''}}

              ${{yTier3 >= padT + 10 && yTier3 <= padT + innerH - 10 ? `
                <rect x="${{padL + 12}}" y="${{yTier3 - 22}}" width="252" height="20" rx="4" fill="#FFFBEB" stroke="#FDE68A" stroke-width="1" />
                <text x="${{padL + 18}}" y="${{yTier3 - 8.5}}" fill="#B45309" font-size="10" font-family="JetBrains Mono" font-weight="800">⚖️ Tier 3: Sensível ao Ciclo (50 a 64,9 pts)</text>
                <rect x="${{padL + 12}}" y="${{yTier3 + 2}}" width="252" height="20" rx="4" fill="#FFF1F2" stroke="#FECDD3" stroke-width="1" />
                <text x="${{padL + 18}}" y="${{yTier3 + 15.5}}" fill="#BE123C" font-size="10" font-family="JetBrains Mono" font-weight="800">🚨 Tier 4: Risco / Fragilidade (&lt; 50 pts)</text>
              ` : ''}}

              <rect x="${{Math.max(padL + 4, Math.min(padL + innerW - 195, xCross - 97))}}" y="${{padT + innerH - 26}}" width="195" height="22" rx="4" fill="#F0F9FF" stroke="#BAE6FD" stroke-width="1" />
              <text x="${{Math.max(padL + 4, Math.min(padL + innerW - 195, xCross - 97)) + 97}}" y="${{padT + innerH - 11}}" text-anchor="middle" fill="#0369A1" font-size="10.5" font-family="JetBrains Mono" font-weight="800">Corte NTN-B: 6,5% | P/L 15,4x</text>
            </g>

            <!-- Rótulos dos Quadrantes 2x2 (Watermarks Institucionais) -->
            <g class="pointer-events-none select-none">
              <!-- Q1: Superior Esquerdo -->
              <text x="${{padL + 18}}" y="${{padT + 24}}" fill="#059669" font-size="13" font-family="JetBrains Mono" font-weight="800" opacity="0.85">Q1: COMPOUNDERS DESCONTADAS</text>
              <text x="${{padL + 18}}" y="${{padT + 40}}" fill="#475569" font-size="11" font-family="Inter" font-weight="600" opacity="0.8">Score ≥ 80 pts | ${{isPl ? 'P/L ≤ 15,4x (Acima da NTN-B)' : 'EY ≥ 6,5% (Acima da NTN-B)'}}</text>

              <!-- Q2: Superior Direito -->
              <text x="${{padL + innerW - 18}}" y="${{padT + 24}}" text-anchor="end" fill="#0284C7" font-size="13" font-family="JetBrains Mono" font-weight="800" opacity="0.85">Q2: QUALIDADE COM PRÊMIO</text>
              <text x="${{padL + innerW - 18}}" y="${{padT + 40}}" text-anchor="end" fill="#475569" font-size="11" font-family="Inter" font-weight="600" opacity="0.8">Score ≥ 80 pts | ${{isPl ? 'P/L > 15,4x (Abaixo da NTN-B)' : 'EY < 6,5%'}}</text>

              <!-- Q3: Inferior Esquerdo -->
              <text x="${{padL + 18}}" y="${{padT + innerH - 34}}" fill="#D97706" font-size="13" font-family="JetBrains Mono" font-weight="800" opacity="0.85">Q3: MÚLTIPLOS ATRATIVOS / RETORNO CÍCLICO</text>
              <text x="${{padL + 18}}" y="${{padT + innerH - 18}}" fill="#475569" font-size="11" font-family="Inter" font-weight="600" opacity="0.8">Score < 80 pts | ${{isPl ? 'P/L ≤ 15,4x (Atenção a Value Trap)' : 'EY ≥ 6,5%'}}</text>

              <!-- Q4: Inferior Direito -->
              <text x="${{padL + innerW - 18}}" y="${{padT + innerH - 34}}" text-anchor="end" fill="#E11D48" font-size="13" font-family="JetBrains Mono" font-weight="800" opacity="0.85">Q4: VALUATION ELEVADO / BAIXA PROTEÇÃO</text>
              <text x="${{padL + innerW - 18}}" y="${{padT + innerH - 18}}" text-anchor="end" fill="#475569" font-size="11" font-family="Inter" font-weight="600" opacity="0.8">Score < 80 pts | ${{isPl ? 'P/L > 15,4x' : 'EY < 6,5%'}}</text>
            </g>

            ${{showMatrixEdges ? `
            <!-- Faixa Indicadora de Borda Esquerda (Prejuízo LTM) -->
            <rect x="${{padL}}" y="${{padT}}" width="26" height="${{innerH}}" fill="#FEE2E2" opacity="0.38" />
            <line x1="${{padL + 26}}" y1="${{padT}}" x2="${{padL + 26}}" y2="${{padT + innerH}}" stroke="#F87171" stroke-width="1.5" stroke-dasharray="3,3" />
            <text x="${{padL + 17}}" y="${{padT + innerH / 2}}" text-anchor="middle" fill="#991B1B" font-size="10" font-family="JetBrains Mono" font-weight="800" transform="rotate(-90 ${{padL + 17}} ${{padT + innerH / 2}})">BORDA: PREJUÍZO LTM</text>
            ` : ''}}
          </g>

          <!-- Grupo das Bolhas e Rótulos (mantém raio constante sem inflar) -->
          <g id="matrixBubblesGroup"></g>
        </g>
      `;

      // Eixos e Ticks
      svgHtml += `
        <!-- Eixos Principais -->
        <line x1="${{padL}}" y1="${{padT + innerH}}" x2="${{padL + innerW}}" y2="${{padT + innerH}}" stroke="#94A3B8" stroke-width="2" />
        <line x1="${{padL}}" y1="${{padT}}" x2="${{padL}}" y2="${{padT + innerH}}" stroke="#94A3B8" stroke-width="2" />

        <!-- Legenda dos Eixos com Fonte Ampliada -->
        <text x="${{padL + innerW/2}}" y="${{h - 14}}" text-anchor="middle" fill="#0F172A" font-size="16" font-family="JetBrains Mono" font-weight="800">
          ${{isPl ? 'Preço sobre Lucro (P/L) [← Mais Barato | Mais Caro →]' : 'Earnings Yield (% a.a.) [← Mais Caro | Maior Retorno/Barato →]'}}
        </text>
        <text x="24" y="${{padT + innerH/2}}" text-anchor="middle" fill="#0F172A" font-size="16" font-family="JetBrains Mono" font-weight="800" transform="rotate(-90 24 ${{padT + innerH/2}})">
          Quality Score (0 a 100) [↑ Maior Excelência]
        </text>
      `;

      // Gerar Grid Ticks dinâmicos
      // Y Ticks (Quality Score: 20 a 100, incluindo corte 65 do Tier 2)
      const yTickVals = [20, 30, 40, 50, 60, 65, 70, 80, 90, 100].filter(v => v >= curYMin - 2 && v <= curYMax + 2);
      yTickVals.forEach(v => {{
        const ty = scaleY(v);
        if (ty >= padT && ty <= padT + innerH) {{
          const isTier1 = (v === 80);
          const isTier2 = (v === 65);
          const isTier3 = (v === 50);
          const isTierCut = isTier1 || isTier2 || isTier3;
          const tickColor = isTier1 ? '#059669' : (isTier2 ? '#0F766E' : (isTier3 ? '#B45309' : '#475569'));
          svgHtml += `
            ${{!isTierCut ? `<line x1="${{padL}}" y1="${{ty}}" x2="${{padL + innerW}}" y2="${{ty}}" stroke="#E2E8F0" stroke-width="1" stroke-dasharray="2,2" />` : ''}}
            <text x="${{padL - 10}}" y="${{ty + 5}}" text-anchor="end" fill="${{tickColor}}" font-size="${{isTierCut ? '13.5' : '13'}}" font-family="JetBrains Mono" font-weight="${{isTierCut ? '900' : '700'}}">${{v}}</text>
          `;
        }}
      }});

      // X Ticks
      const xSpan = curXMax - curXMin;
      let xStep = 5;
      if (xSpan <= 8) xStep = 1;
      else if (xSpan <= 15) xStep = 2;
      else if (xSpan <= 40) xStep = 5;
      else xStep = 10;

      const firstTick = Math.ceil(curXMin / xStep) * xStep;
      for (let v = firstTick; v <= curXMax; v += xStep) {{
        const tx = scaleX(v);
        if (tx >= padL && tx <= padL + innerW) {{
          svgHtml += `
            <line x1="${{tx}}" y1="${{padT}}" x2="${{tx}}" y2="${{padT + innerH}}" stroke="#E2E8F0" stroke-width="1" stroke-dasharray="2,2" />
            <text x="${{tx}}" y="${{padT + innerH + 24}}" text-anchor="middle" fill="#475569" font-size="14" font-family="JetBrains Mono" font-weight="700">${{v}}${{isPl ? 'x' : '%'}}</text>
          `;
        }}
      }}

      svg.innerHTML = svgHtml;

      // Group para as bolhas contidas dentro da área de plot
      const bubblesGroup = document.getElementById('matrixBubblesGroup');

      let nAbove = 0, nBelow = 0, nExp = 0, nDiv = 0;
      let visibleCount = 0;

      // Função de Cor da Bolha baseada na 3ª Dimensão Selecionada
      function getBubbleColor(s) {{
        if (s.entry_tag === 'PASSIVO_DESCOBERTO' || s.entry_tag === 'ND_PREJUIZO') {{
          return {{ fill: '#991B1B', stroke: '#EF4444' }};
        }}

        // Modo 0: Valuation & Múltiplos
        if (matrixColorMode === 'asymmetry') {{
          if (s.entry_tag === 'ASSIMETRIA_FAVORAVEL') {{
            return {{ fill: '#10B981', stroke: '#6EE7B7' }}; // 🟢 Verde Esmeralda: Múltiplos Atrativos (P/L <= 11x)
          }}
          if (s.entry_tag === 'DESCONTO_MOAT') {{
            return {{ fill: '#0284C7', stroke: '#7DD3FC' }}; // 🔵 Azul: Desconto Relativo ao Moat (P/L > 11x)
          }}
          if (s.entry_tag === 'ESTICADA') {{
            return {{ fill: '#EF4444', stroke: '#FCA5A5' }}; // 🔴 Vermelho: Múltiplos Exigentes
          }}
          return {{ fill: '#F59E0B', stroke: '#FDE68A' }};   // 🟡 Âmbar: Prêmio sobre a Curva
        }}

        // Modo 1: Momento 2T26 (Run-Rate vs 12m)
        if (matrixColorMode === 'momentum') {{
          if (s.distortion_tag === 'PREJUIZO_RECENTE' || (s.details && s.details.lucro_liq_3m < 0)) {{
            return {{ fill: '#F43F5E', stroke: '#FDA4AF' }}; // Prejuízo recente
          }}
          const rrDiv = s.run_rate_div_pct;
          if (rrDiv !== null && rrDiv !== undefined) {{
            if (rrDiv >= 15.0) return {{ fill: '#10B981', stroke: '#6EE7B7' }}; // Acelerando (+15%)
            if (rrDiv <= -20.0) return {{ fill: '#F97316', stroke: '#FDBA74' }}; // Comprimindo (-20%)
          }}
          return {{ fill: '#64748B', stroke: '#94A3B8' }}; // Estável
        }}

        // Modo 2: Dividend Yield
        if (matrixColorMode === 'dividend') {{
          const dy = (s.div_yield || 0) * 100;
          if (dy >= 10.0) return {{ fill: '#F59E0B', stroke: '#FDE68A' }}; // Super Yield >= 10%
          if (dy >= 6.0) return {{ fill: '#10B981', stroke: '#A7F3D0' }};  // 6% a 10%
          if (dy >= 3.0) return {{ fill: '#38BDF8', stroke: '#BAE6FD' }};  // 3% a 6%
          return {{ fill: '#475569', stroke: '#64748B' }};                 // < 3%
        }}

        // Modo 3: Setores B3
        if (matrixColorMode === 'sector') {{
          const sec = s.setor || '';
          if (sec.includes('Financ') || sec.includes('Bancos') || sec.includes('Segur')) return {{ fill: '#38BDF8', stroke: '#BAE6FD' }};
          if (sec.includes('Util') || sec.includes('Elét') || sec.includes('Saneam')) return {{ fill: '#10B981', stroke: '#A7F3D0' }};
          if (sec.includes('Petr') || sec.includes('Mater') || sec.includes('Miner')) return {{ fill: '#F59E0B', stroke: '#FDE68A' }};
          if (sec.includes('Cons') || sec.includes('Comér') || sec.includes('Varej')) return {{ fill: '#EC4899', stroke: '#FBCFE8' }};
          if (sec.includes('Bens') || sec.includes('Indús') || sec.includes('Máq')) return {{ fill: '#8B5CF6', stroke: '#DDD6FE' }};
          if (sec.includes('Saúd')) return {{ fill: '#14B8A6', stroke: '#99F6E4' }};
          if (sec.includes('Tecno') || sec.includes('Tele')) return {{ fill: '#06B6D4', stroke: '#A5F3FC' }};
          return {{ fill: '#64748B', stroke: '#94A3B8' }};
        }}

        // Modo 4: Quadrantes Estratégicos 2x2 (quadrant)
        if (matrixColorMode === 'quadrant') {{
          const isHighQuality = (s.quality_score || 0) >= 80.0;
          const isLowPl = isPl ? (s.pl <= 15.38) : (s.earnings_yield_pct >= 6.5);
          if (isHighQuality && isLowPl) return {{ fill: '#10B981', stroke: '#6EE7B7' }}; // Q1 Verde Esmeralda (Compounders Descontadas)
          if (isHighQuality && !isLowPl) return {{ fill: '#0284C7', stroke: '#7DD3FC' }}; // Q2 Azul Celeste (Qualidade com Prêmio)
          if (!isHighQuality && isLowPl) return {{ fill: '#F59E0B', stroke: '#FDE68A' }}; // Q3 Âmbar (Múltiplos Baixos / Value Trap)
          return {{ fill: '#EF4444', stroke: '#FCA5A5' }}; // Q4 Vermelho (Baixo Moat + Múltiplos Altos)
        }}
      }}

      // Classificar empresas por relevância e liquidez para rotulação inteligente anti-colisão
      const sortedByRelevance = [...stocks].sort((a, b) => {{
        const valA = ((a.details && a.details.valor_mercado) || a.liq_2m || 0);
        const valB = ((b.details && b.details.valor_mercado) || b.liq_2m || 0);
        return valB - valA;
      }});

      // Quantidade de Tickers visíveis conforme o nível de zoom
      let tickerMax = 28;
      if (matrixZoom >= 3.0) tickerMax = 999;
      else if (matrixZoom >= 2.0) tickerMax = 120;
      else if (matrixZoom >= 1.5) tickerMax = 65;
      else if (matrixZoom >= 1.2) tickerMax = 42;

      // Nome da empresa é exibido para o topo do mercado (evita sobreposição em clusters densos)
      let nameMax = 14;
      if (matrixZoom >= 3.5) nameMax = 42;
      else if (matrixZoom >= 2.2) nameMax = 24;
      else if (matrixZoom >= 1.5) nameMax = 18;

      const seenBaseTicker = new Set();
      const topTickerSet = new Set();
      for (const s of sortedByRelevance) {{
        const base = s.ticker.substring(0, 4);
        if (!seenBaseTicker.has(base)) {{
          seenBaseTicker.add(base);
          topTickerSet.add(s.ticker);
          if (topTickerSet.size >= tickerMax) break;
        }}
      }}

      const seenBaseName = new Set();
      const topNameSet = new Set();
      for (const s of sortedByRelevance) {{
        const base = s.ticker.substring(0, 4);
        if (!seenBaseName.has(base)) {{
          seenBaseName.add(base);
          topNameSet.add(s.ticker);
          if (topNameSet.size >= nameMax) break;
        }}
      }}

      let selectedGroup = null;

      // Tipografia Adaptativa Equilibrada (confortável, nítida e proporcional)
      const zoomFactor = Math.max(1.0, matrixZoom);
      const tickerFontSize = Math.round(14.5 + Math.min(zoomFactor - 1, 3.0) * 3.5);
      const nameFontSize = Math.round(11.0 + Math.min(zoomFactor - 1, 3.0) * 2.2);
      const strokeTicker = (tickerFontSize * 0.22).toFixed(1);
      const strokeName = (nameFontSize * 0.20).toFixed(1);

      const selBadgeW = Math.round(126 + Math.min(zoomFactor - 1, 3.0) * 30);
      const selBadgeH = Math.round(34 + Math.min(zoomFactor - 1, 3.0) * 10);
      const selTickerSize = Math.round(14.5 + Math.min(zoomFactor - 1, 3.0) * 4);
      const selNameSize = Math.round(11.5 + Math.min(zoomFactor - 1, 3.0) * 3);

      stocks.forEach(s => {{
        const isLeftLoss = (s.edgePlacement === 'left_loss');
        const isEdge = isLeftLoss;

        const xVal = isPl ? s.pl : s.earnings_yield_pct;
        const yVal = s.quality_score;
        if (!isEdge && (xVal === null || xVal === undefined)) return;

        // Métricas de contagem na curva ajustada
        const expPL = calcAdjustedFairPL(s);
        if (s.pl && s.pl > 0 && s.pl < expPL) nAbove++;
        else nBelow++;

        if (s.run_rate_div_pct && s.run_rate_div_pct >= 15.0) nExp++;
        if (s.div_yield && s.div_yield > 0.06) nDiv++;

        const r = calcRadius(s);

        let cx, cy;
        if (isLeftLoss) {{
          cx = padL + 13;
          cy = scaleY(Math.max(20, Math.min(100, s.quality_score || 50)));
          visibleCount++;
        }} else {{
          cx = Math.min(scaleX(xVal), padL + innerW - r - 3);
          cy = scaleY(yVal);
          // Contador de ativos no campo visual atual
          if (xVal >= curXMin - 2 && xVal <= curXMax + 2 && yVal >= curYMin - 5 && yVal <= curYMax + 5) {{
            visibleCount++;
          }}
        }}

        let fillColor, strokeColor;
        if (isLeftLoss) {{
          fillColor = '#E11D48';
          strokeColor = '#9F1239';
        }} else {{
          const colConfig = getBubbleColor(s);
          fillColor = colConfig.fill;
          strokeColor = colConfig.stroke;
        }}

        const isSelected = s.ticker === selectedTicker;
        const showTicker = isSelected || topTickerSet.has(s.ticker);
        const showFullName = isSelected || (topNameSet.has(s.ticker) && matrixZoom < 4.0);

        const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
        g.style.cursor = 'pointer';
        g.setAttribute('data-ticker', s.ticker);
        g.dataset.cx = cx;
        g.dataset.cy = cy;
        g.dataset.r = r;

        g.onclick = () => {{
          if (hasMovedDuringPan) return;
          selectTicker(s.ticker);
          showMobileMatrixSelectedCard(s);
        }};
        g.ondblclick = () => {{
          selectTicker(s.ticker);
          openSelectedInDossier();
        }};
        g.onmouseenter = (e) => {{
          showMatrixTooltip(e, s);
          const circle = g.querySelector('.main-bubble');
          if (circle) {{
            circle.setAttribute('stroke', '#FFFFFF');
            circle.setAttribute('stroke-width', '3');
          }}
        }};
        g.onmouseleave = () => {{
          hideMatrixTooltip();
          const circle = g.querySelector('.main-bubble');
          if (circle) {{
            circle.setAttribute('stroke', isSelected ? '#FFFFFF' : strokeColor);
            circle.setAttribute('stroke-width', isSelected ? '3' : '1.3');
          }}
        }};

        // Anel de Alerta Visual para Distorções Trimestrais (One-Off / Prejuízo / Run-Rate)
        let warningRingHtml = '';
        if (s.is_distorted) {{
          let ringColor = '#C084FC';
          if (s.distortion_tag === 'PREJUIZO_RECENTE') ringColor = '#F43F5E';
          else if (s.distortion_tag === 'DETERIORACAO_LUCRO') ringColor = '#FB923C';

          warningRingHtml = `
            <circle cx="${{cx}}" cy="${{cy}}" r="${{r + 5}}" fill="none" stroke="${{ringColor}}" stroke-width="2" stroke-dasharray="3,2" opacity="0.95" class="pointer-events-none" />
          `;
        }}

        // Anel indicador para ativos fixados na borda esquerda (Prejuízo)
        let edgeRingHtml = '';
        if (isLeftLoss) {{
          edgeRingHtml = `
            <circle cx="${{cx}}" cy="${{cy}}" r="${{r + 4}}" fill="none" stroke="#F43F5E" stroke-width="1.8" stroke-dasharray="2,2" opacity="0.9" class="pointer-events-none" />
          `;
        }}

        // Nome encurtado para leitura imediata
        const rawName = s.empresa || '';
        let shortName = rawName.replace(/\\s*(ON|PN|UNT|S\\/A|S\\.A\\.|NM|N1|N2).*$/i, '').trim();
        if (shortName.length > 13) shortName = shortName.substring(0, 12) + '…';

        if (isSelected) {{
          const isNearTop = (cy - r - selBadgeH - 8 < padT);
          const rectY = isNearTop ? (cy + r + 10) : (cy - r - selBadgeH - 6);
          const text1Y = rectY + selBadgeH * 0.44;
          const text2Y = rectY + selBadgeH * 0.82;

          g.innerHTML = `
            ${{warningRingHtml}}
            ${{edgeRingHtml}}
            <circle cx="${{cx}}" cy="${{cy}}" r="${{Math.max(r + 12, 22)}}" fill="transparent" stroke="none" class="hitbox-bubble" />
            <circle cx="${{cx}}" cy="${{cy}}" r="${{r + 8}}" fill="none" stroke="#F59E0B" stroke-width="3" class="animate-pulse pointer-events-none" />
            <circle cx="${{cx}}" cy="${{cy}}" r="${{r}}" fill="${{fillColor}}" stroke="#FFFFFF" stroke-width="3" class="main-bubble" />
            <g class="pointer-events-none select-none">
              <rect x="${{cx - selBadgeW / 2}}" y="${{rectY}}" width="${{selBadgeW}}" height="${{selBadgeH}}" rx="6" fill="#080A0F" fill-opacity="0.95" stroke="#F59E0B" stroke-width="2" />
              <text x="${{cx}}" y="${{text1Y}}" text-anchor="middle" fill="#FBBF24" font-size="${{selTickerSize}}" font-family="JetBrains Mono" font-weight="900">📍 ${{s.ticker}}</text>
              <text x="${{cx}}" y="${{text2Y}}" text-anchor="middle" fill="#F8FAFC" font-size="${{selNameSize}}" font-family="Inter" font-weight="700">${{shortName}}</text>
            </g>
          `;
          selectedGroup = g;
        }} else {{
          let labelHtml = '';
          if (showTicker) {{
            if (showFullName) {{
              const isNearTop = (cy - r - tickerFontSize - nameFontSize - 10 < padT);
              const lbl1Y = isNearTop ? (cy + r + tickerFontSize + 3) : (cy - r - nameFontSize - 6);
              const lbl2Y = isNearTop ? (cy + r + tickerFontSize + nameFontSize + 7) : (cy - r - 4);

              labelHtml = `
                <g class="pointer-events-none select-none">
                  <text x="${{cx}}" y="${{lbl1Y}}" text-anchor="middle" fill="#0F172A" font-size="${{tickerFontSize}}" font-family="JetBrains Mono" font-weight="900" stroke="#FFFFFF" stroke-width="${{strokeTicker}}" paint-order="stroke fill" stroke-linejoin="round">${{s.ticker}}</text>
                  <text x="${{cx}}" y="${{lbl2Y}}" text-anchor="middle" fill="#0284C7" font-size="${{nameFontSize}}" font-family="Inter" font-weight="700" stroke="#FFFFFF" stroke-width="${{strokeName}}" paint-order="stroke fill" stroke-linejoin="round">${{shortName}}</text>
                </g>
              `;
            }} else {{
              const isNearTop = (cy - r - tickerFontSize - 8 < padT);
              const lblY = isNearTop ? (cy + r + tickerFontSize + 3) : (cy - r - 5);

              labelHtml = `
                <g class="pointer-events-none select-none">
                  <text x="${{cx}}" y="${{lblY}}" text-anchor="middle" fill="#0F172A" font-size="${{tickerFontSize}}" font-family="JetBrains Mono" font-weight="900" stroke="#FFFFFF" stroke-width="${{strokeTicker}}" paint-order="stroke fill" stroke-linejoin="round">${{s.ticker}}</text>
                </g>
              `;
            }}
          }}
          g.innerHTML = `
            ${{warningRingHtml}}
            ${{edgeRingHtml}}
            <circle cx="${{cx}}" cy="${{cy}}" r="${{Math.max(r + 10, 18)}}" fill="transparent" stroke="none" class="hitbox-bubble" />
            <circle cx="${{cx}}" cy="${{cy}}" r="${{r}}" fill="${{fillColor}}" fill-opacity="${{isEdge ? '0.95' : '0.88'}}" stroke="${{strokeColor}}" stroke-width="${{isEdge ? '1.8' : '1.3'}}" class="main-bubble transition-transform" />
            ${{labelHtml}}
          `;
          bubblesGroup.appendChild(g);
        }}
      }});

      // Ativo selecionado sempre no topo do z-index
      if (selectedGroup) {{
        bubblesGroup.appendChild(selectedGroup);
      }}

      // Atualizar contadores do pool e sub-barra
      updateFilterCounts();

      const countBadge = document.getElementById('matrixVisibleCount');
      if (countBadge) countBadge.innerText = visibleCount;

      // Atualizar Legenda Dinâmica
      updateMatrixLegend();

      // Sincronizar touch-action com base no nível de zoom
      svg.style.touchAction = matrixZoom > 1.05 ? 'none' : 'pan-y';
    }}

    // ATUALIZAR LEGENDA DINÂMICA DA MATRIZ
    function updateMatrixLegend() {{
      const leg = document.getElementById('matrixLegendContainer');
      if (!leg) return;

      if (matrixColorMode === 'asymmetry') {{
        leg.innerHTML = `
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-emerald-500"></span><span class="text-emerald-900 font-bold">Múltiplos Atrativos (P/L ≤ 11x)</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-sky-600"></span><span class="text-sky-900 font-bold">Desconto Relativo ao Moat</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-amber-500"></span><span class="text-amber-900 font-semibold">Prêmio s/ Curva (P/L ≤ 15x)</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-rose-500"></span><span class="text-rose-900 font-bold">Múltiplos Exigentes</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-red-900"></span><span class="text-red-900 font-semibold">Prejuízo</span></span>
          </div>
        `;
      }} else if (matrixColorMode === 'quadrant') {{
        leg.innerHTML = `
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-emerald-500"></span><span class="text-emerald-900 font-bold">Q1: Alta Qualidade / Barato</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-sky-500"></span><span class="text-sky-900 font-semibold">Q2: Qualidade / Prêmio</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-amber-500"></span><span class="text-amber-900 font-semibold">Q3: Múltiplos Baixos / Risco</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-rose-500"></span><span class="text-rose-900 font-bold">Q4: Preço Caro / Baixo Moat</span></span>
          </div>
        `;
      }} else if (matrixColorMode === 'momentum') {{
        leg.innerHTML = `
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-emerald-500"></span><span class="text-emerald-900 font-bold">Acelerando (&ge; +15%)</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-slate-400"></span><span class="text-slate-800 font-medium">Estável</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-orange-500"></span><span class="text-orange-900 font-semibold">Comprimindo (&le; -20%)</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-rose-500"></span><span class="text-rose-900 font-bold">Prejuízo Recente (3M)</span></span>
          </div>
        `;
      }} else if (matrixColorMode === 'dividend') {{
        leg.innerHTML = `
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-amber-500"></span><span class="text-amber-900 font-bold">DY &ge; 10%</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-emerald-500"></span><span class="text-emerald-900 font-semibold">6% a 10%</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-sky-400"></span><span class="text-sky-900 font-semibold">3% a 6%</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-slate-400"></span><span class="text-slate-700">&lt; 3%</span></span>
          </div>
        `;
      }} else if (matrixColorMode === 'sector') {{
        leg.innerHTML = `
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-sky-400"></span><span class="text-sky-900 font-semibold">Financeiro</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-emerald-500"></span><span class="text-emerald-900 font-semibold">Elétricas/Util</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-amber-500"></span><span class="text-amber-900 font-semibold">Commodities</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-pink-500"></span><span class="text-pink-900 font-semibold">Consumo</span></span>
          </div>
          <div class="flex items-center justify-between text-xs py-0.5">
            <span class="inline-flex items-center gap-2"><span class="w-3 h-3 rounded-full bg-purple-500"></span><span class="text-purple-900 font-semibold">Indústria</span></span>
          </div>
        `;
      }}
    }}

    function showMatrixTooltip(e, s) {{
      const tt = document.getElementById('matrixTooltip');
      if (!tt) return;
      const spreadStr = s.ey_spread !== null ? (s.ey_spread > 0 ? '+' : '') + formatNumberBR(s.ey_spread, 1, '%') : 'N/D';
      const volStr = formatBillions(s.liq_2m).replace('R$ ', '');
      const mcapStr = s.details && s.details.valor_mercado ? formatBillions(s.details.valor_mercado) : 'N/D';

      // Identificação do Quadrante 2x2
      const isHighQuality = (s.quality_score || 0) >= 75;
      const isLowPl = isPl ? (s.pl <= 14.0) : (s.earnings_yield_pct >= 7.14);
      let quadBadge = '';
      if (s.edgePlacement === 'left_loss') {{
        quadBadge = '<span class="px-2 py-0.5 rounded bg-rose-100 text-rose-900 border border-rose-300 font-bold text-[10px]">📌 Prejuízo LTM (Borda)</span>';
      }} else if (s.edgePlacement === 'right_high') {{
        quadBadge = '<span class="px-2 py-0.5 rounded bg-amber-100 text-amber-900 border border-amber-300 font-bold text-[10px]">📌 P/L &gt; 25x (Borda)</span>';
      }} else if (s.entry_tag === 'PASSIVO_DESCOBERTO') {{
        quadBadge = '<span class="px-2 py-0.5 rounded bg-rose-100 text-rose-900 border border-rose-300 font-bold text-[10px]">🛑 Passivo Descoberto</span>';
      }} else if (isHighQuality && isLowPl) {{
        quadBadge = '<span class="px-2 py-0.5 rounded bg-emerald-100 text-emerald-900 border border-emerald-300 font-bold text-[10px]">💎 Q1: Alta Qualidade &amp; Valuation Atrativo</span>';
      }} else if (isHighQuality && !isLowPl) {{
        quadBadge = '<span class="px-2 py-0.5 rounded bg-sky-100 text-sky-900 border border-sky-300 font-bold text-[10px]">🚀 Q2: Qualidade com Prêmio</span>';
      }} else if (!isHighQuality && isLowPl) {{
        quadBadge = '<span class="px-2 py-0.5 rounded bg-amber-100 text-amber-900 border border-amber-300 font-bold text-[10px]">⚖️ Q3: Múltiplos Baixos (Atenção a Moat)</span>';
      }} else {{
        quadBadge = '<span class="px-2 py-0.5 rounded bg-rose-100 text-rose-900 border border-rose-300 font-bold text-[10px]">⚠️ Q4: Múltiplos Elevados / Baixo Moat</span>';
      }}

      // Tag de Momento
      let momTag = '';
      if (s.run_rate_div_pct !== null && s.run_rate_div_pct !== undefined) {{
        if (s.run_rate_div_pct >= 15.0) momTag = `<span class="text-emerald-800 font-bold">⚡ Lucro Acelerando (+${{formatNumberBR(s.run_rate_div_pct, 0, '%')}})</span>`;
        else if (s.run_rate_div_pct <= -20.0) momTag = `<span class="text-amber-800 font-bold">⚠️ Lucro Comprimindo (${{formatNumberBR(s.run_rate_div_pct, 0, '%')}})</span>`;
        else momTag = `<span class="text-slate-600 font-medium">Estável (${{s.run_rate_div_pct > 0 ? '+' : ''}}${{formatNumberBR(s.run_rate_div_pct, 0, '%')}})</span>`;
      }}

      let warningBanner = '';
      if (s.is_distorted) {{
        warningBanner = `
          <div class="mt-1.5 p-1.5 bg-purple-50 border border-purple-200 rounded text-[10px] text-purple-900 font-sans">
            ⚠️ <b>Atenção de Valuation:</b> ${{s.distortion_label}}
          </div>
        `;
      }}

      const expPL = calcAdjustedFairPL(s);
      const plDisplay = s.edgePlacement === 'left_loss' 
        ? '<span class="text-rose-700 font-bold">Prejuízo LTM (Fixado na borda esquerda)</span>' 
        : formatMultiple(s.pl);

      tt.innerHTML = `
        <div class="font-bold text-slate-900 text-sm flex items-center justify-between gap-2">
          <span>${{s.ticker}} <span class="font-normal text-slate-600 font-sans text-xs">(${{s.empresa}})</span></span>
          <div class="flex items-center gap-1.5">
            ${{quadBadge}}
            <span class="text-[10px] font-sans px-1.5 py-0.5 rounded bg-slate-100 text-slate-700 font-medium border border-slate-200">${{s.setor}}</span>
          </div>
        </div>
        <div class="text-[11px] text-slate-600 font-sans my-1 border-b border-slate-200 pb-1">
          Cap: <b class="text-slate-900 font-bold">${{mcapStr}}</b> • Vol: <b class="text-slate-900 font-bold">R$ ${{volStr}}/d</b> • Bal: <b class="text-slate-800 font-semibold">${{s.ult_balanco}}</b>
        </div>
        <div class="text-slate-700">• Quality Score: <b class="text-slate-900 font-bold">${{formatNumberBR(s.quality_score, 1)}}/100</b> (${{s.quality_tier.split(':')[0]}})</div>
        <div class="text-slate-700">• P/L (12m): <b class="text-slate-900 font-bold">${{plDisplay}}</b> (P/L Teórico Ajustado: <b class="text-emerald-800 font-bold">${{formatNumberBR(expPL, 1, 'x')}}</b>)</div>
        <div class="text-slate-700">• Momento (${{s.tri_balanco ? s.tri_balanco.split(' ')[0] : 'Trimestre'}}): ${{momTag}}</div>
        <div class="text-slate-700">• Earnings Yield: <b class="text-slate-900 font-bold">${{formatPercent(s.earnings_yield_pct/100)}}</b> (Spread NTN-B: <b class="${{getColorSpread(s.ey_spread)}}">${{spreadStr}}</b>)</div>
        <div class="text-slate-700">• ROIC: <b class="text-slate-900 font-bold">${{s.is_financial ? 'N/A' : formatPercent(s.roic)}}</b> | ROE: <b class="text-slate-900 font-bold">${{formatPercent(s.roe)}}</b> | DY: <b class="text-emerald-800 font-bold">${{formatPercent(s.div_yield)}}</b></div>
        <div class="mt-1 text-[11px] font-sans font-semibold text-emerald-800">${{s.entry_status}}</div>
        ${{warningBanner}}
        <div class="mt-2 pt-1.5 border-t border-slate-200 flex items-center justify-between text-[10px] text-slate-500 font-sans">
          <span>Clique p/ selecionar ativo</span>
          <span class="text-emerald-700 font-bold font-mono">Ver Dossiê ➜</span>
        </div>
      `;
      tt.classList.remove('hidden');

      const cont = document.getElementById('matrixContainer');
      const rect = cont.getBoundingClientRect();
      let left = e.clientX - rect.left + 15;
      let top = e.clientY - rect.top - 20;

      if (left + 280 > rect.width) left = Math.max(10, left - 300);
      if (top + 220 > rect.height) top = Math.max(10, top - 180);
      if (top < 10) top = 10;

      tt.style.left = left + 'px';
      tt.style.top = top + 'px';
    }}

    function hideMatrixTooltip() {{
      const tt = document.getElementById('matrixTooltip');
      if (tt) tt.classList.add('hidden');
    }}

    function scrollToMatrixFilters() {{
      const sb = document.getElementById('matrixSidebar');
      if (sb) {{
        sb.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
      }}
    }}

    function initMatrixEvents() {{
      const svg = document.getElementById('matrixSvg');
      if (!svg) return;

      // Variáveis de controle de gestos táteis e aceleração por GPU
      let isPinching = false;
      let pinchStartDist = 0;
      let pinchStartZoom = 1.0;
      let pinchAnchorSvgX = 0;
      let pinchAnchorSvgY = 0;
      let pinchAnchorScreenX = 0;
      let pinchAnchorScreenY = 0;
      let pinchCurScale = 1.0;
      let pinchCurDxSvg = 0;
      let pinchCurDySvg = 0;

      let isPanDragging = false;
      let isMouseDragging = false;
      let panStartScreenX = 0;
      let panStartScreenY = 0;
      let panStartCenterX = matrixCenterX;
      let panStartCenterY = matrixCenterY;
      let panCurDxSvg = 0;
      let panCurDySvg = 0;

      let touchStartTime = 0;
      let touchStartX = 0;
      let touchStartY = 0;
      let touchIntentLocked = false;
      let isPageScrolling = false;

      let lastTapTime = 0;
      let lastTapX = 0;
      let lastTapY = 0;
      let rafPending = false;

      // Toque em área vazia fecha o card mobile e tooltip
      svg.addEventListener('click', (e) => {{
        if (hasMovedDuringPan) return;
        if (!e.target.closest('g[data-ticker]')) {{
          closeMobileSelectedCard();
          hideMatrixTooltip();
        }}
      }});

      // Duplo clique no canvas (Desktop): zoom in inteligente no ponto ou reset se já com zoom
      svg.addEventListener('dblclick', (e) => {{
        if (e.target.closest('g[data-ticker]')) return;
        if (matrixZoom <= 1.25) {{
          smoothAnimateZoom(2.4, e.clientX, e.clientY);
        }} else {{
          smoothAnimateZoom(1.0);
        }}
      }});

      // ---------------------------------------------------------
      // MOUSE EVENTS (Desktop Drag com aceleração por GPU)
      // ---------------------------------------------------------
      svg.addEventListener('mousedown', (e) => {{
        if (e.button !== 0) return;
        if (matrixAnimFrame) cancelAnimationFrame(matrixAnimFrame);
        isMouseDragging = true;
        hasMovedDuringPan = false;
        panStartScreenX = e.clientX;
        panStartScreenY = e.clientY;
        panStartCenterX = matrixCenterX;
        panStartCenterY = matrixCenterY;
        panCurDxSvg = 0;
        panCurDySvg = 0;
        svg.style.cursor = 'grabbing';
      }});

      window.addEventListener('mousemove', (e) => {{
        if (!isMouseDragging) return;
        const dx = e.clientX - panStartScreenX;
        const dy = e.clientY - panStartScreenY;
        if (Math.hypot(dx, dy) > 3) {{
          hasMovedDuringPan = true;
          const rect = svg.getBoundingClientRect();
          panCurDxSvg = (dx / rect.width) * 1200;
          panCurDySvg = (dy / rect.height) * 700;

          if (!rafPending) {{
            rafPending = true;
            requestAnimationFrame(() => {{
              rafPending = false;
              if (!isMouseDragging) return;
              const bgLayer = document.getElementById('matrixBackgroundLayer');
              if (bgLayer) bgLayer.setAttribute('transform', `translate(${{panCurDxSvg.toFixed(2)}}, ${{panCurDySvg.toFixed(2)}})`);
              const bubblesGroup = document.getElementById('matrixBubblesGroup');
              if (bubblesGroup) bubblesGroup.setAttribute('transform', `translate(${{panCurDxSvg.toFixed(2)}}, ${{panCurDySvg.toFixed(2)}})`);
            }});
          }}
        }}
      }});

      window.addEventListener('mouseup', () => {{
        if (isMouseDragging) {{
          isMouseDragging = false;
          svg.style.cursor = matrixZoom > 1.05 ? 'grab' : 'crosshair';
          if (hasMovedDuringPan) {{
            const padL = 70, padR = 30, padT = 35, padB = 55;
            const innerW = 1200 - padL - padR;
            const innerH = 700 - padT - padB;
            const cfg = getMatrixBaseConfig();
            const spanX = cfg.baseSpanX / matrixZoom;
            const spanY = cfg.baseSpanY / matrixZoom;

            matrixCenterX = panStartCenterX - (panCurDxSvg / innerW) * spanX;
            matrixCenterY = panStartCenterY + (panCurDySvg / innerH) * spanY;

            const marginX = spanX * 0.45;
            const marginY = spanY * 0.45;
            matrixCenterX = Math.max(cfg.baseXMin - marginX, Math.min(cfg.baseXMax + marginX, matrixCenterX));
            matrixCenterY = Math.max(cfg.baseYMin - marginY, Math.min(cfg.baseYMax + marginY, matrixCenterY));

            const bgLayer = document.getElementById('matrixBackgroundLayer');
            if (bgLayer) bgLayer.removeAttribute('transform');
            const bubblesGroup = document.getElementById('matrixBubblesGroup');
            if (bubblesGroup) bubblesGroup.removeAttribute('transform');
            renderMatrix();
          }}
        }}
      }});

      // ---------------------------------------------------------
      // TOUCH EVENTS (Mobile Multi-Touch Pinch & Pan a 120 FPS)
      // ---------------------------------------------------------
      svg.addEventListener('touchstart', (e) => {{
        hideMatrixTouchHint();
        if (matrixAnimFrame) cancelAnimationFrame(matrixAnimFrame);

        if (e.touches.length === 2) {{
          isPinching = true;
          isPanDragging = false;
          hasMovedDuringPan = true;
          touchIntentLocked = true;
          isPageScrolling = false;
          hideMatrixTooltip();

          const t0 = e.touches[0];
          const t1 = e.touches[1];
          pinchStartDist = Math.hypot(t1.clientX - t0.clientX, t1.clientY - t0.clientY);
          const midScreenX = (t0.clientX + t1.clientX) / 2;
          const midScreenY = (t0.clientY + t1.clientY) / 2;

          const rect = svg.getBoundingClientRect();
          pinchAnchorSvgX = ((midScreenX - rect.left) / rect.width) * 1200;
          pinchAnchorSvgY = ((midScreenY - rect.top) / rect.height) * 700;
          pinchAnchorScreenX = midScreenX;
          pinchAnchorScreenY = midScreenY;
          pinchStartZoom = matrixZoom;
          pinchCurScale = 1.0;
          pinchCurDxSvg = 0;
          pinchCurDySvg = 0;

          const bgLayer = document.getElementById('matrixBackgroundLayer');
          if (bgLayer) bgLayer.style.transition = 'none';
        }} else if (e.touches.length === 1) {{
          isPinching = false;
          hasMovedDuringPan = false;
          touchStartTime = Date.now();
          touchStartX = e.touches[0].clientX;
          touchStartY = e.touches[0].clientY;
          panStartScreenX = touchStartX;
          panStartScreenY = touchStartY;
          panStartCenterX = matrixCenterX;
          panStartCenterY = matrixCenterY;
          panCurDxSvg = 0;
          panCurDySvg = 0;
          touchIntentLocked = false;
          isPageScrolling = false;

          if (matrixZoom > 1.05) {{
            isPanDragging = true;
            touchIntentLocked = true;
          }} else {{
            isPanDragging = false;
          }}
        }}
      }}, {{ passive: true }});

      window.addEventListener('touchmove', (e) => {{
        const svgEl = document.getElementById('matrixSvg');
        if (!svgEl) return;
        const rect = svgEl.getBoundingClientRect();

        // 1. PINCH-TO-ZOOM (2 DEDOS)
        if (isPinching && e.touches.length === 2) {{
          if (e.cancelable) e.preventDefault();

          const t0 = e.touches[0];
          const t1 = e.touches[1];
          const curDist = Math.hypot(t1.clientX - t0.clientX, t1.clientY - t0.clientY);
          const curMidScreenX = (t0.clientX + t1.clientX) / 2;
          const curMidScreenY = (t0.clientY + t1.clientY) / 2;

          if (pinchStartDist > 0) {{
            let scale = curDist / pinchStartDist;
            const liveZoom = Math.min(8.5, Math.max(0.85, pinchStartZoom * scale));
            scale = liveZoom / pinchStartZoom;

            const dxScreen = curMidScreenX - pinchAnchorScreenX;
            const dyScreen = curMidScreenY - pinchAnchorScreenY;
            const dxSvg = (dxScreen / rect.width) * 1200;
            const dySvg = (dyScreen / rect.height) * 700;

            pinchCurScale = scale;
            pinchCurDxSvg = dxSvg;
            pinchCurDySvg = dySvg;

            if (!rafPending) {{
              rafPending = true;
              requestAnimationFrame(() => {{
                rafPending = false;
                if (!isPinching) return;

                // Move os fundos e cortes
                const bgLayer = document.getElementById('matrixBackgroundLayer');
                if (bgLayer) {{
                  bgLayer.setAttribute('transform', 
                    `translate(${{pinchCurDxSvg.toFixed(2)}}, ${{pinchCurDySvg.toFixed(2)}}) ` +
                    `translate(${{pinchAnchorSvgX.toFixed(2)}}, ${{pinchAnchorSvgY.toFixed(2)}}) ` +
                    `scale(${{pinchCurScale.toFixed(4)}}) ` +
                    `translate(${{-pinchAnchorSvgX.toFixed(2)}}, ${{-pinchAnchorSvgY.toFixed(2)}})`
                  );
                }}

                // Move as bolhas mantendo o raio fixo e constante (SEM inflar nem mudar de escala)
                const bubblesGroup = document.getElementById('matrixBubblesGroup');
                if (bubblesGroup) {{
                  const kids = bubblesGroup.children;
                  for (let i = 0; i < kids.length; i++) {{
                    const el = kids[i];
                    const x0 = Number(el.dataset.cx);
                    const y0 = Number(el.dataset.cy);
                    if (!isNaN(x0) && !isNaN(y0)) {{
                      const shiftX = (pinchCurScale - 1) * (x0 - pinchAnchorSvgX) + pinchCurDxSvg;
                      const shiftY = (pinchCurScale - 1) * (y0 - pinchAnchorSvgY) + pinchCurDySvg;
                      el.setAttribute('transform', `translate(${{shiftX.toFixed(1)}}, ${{shiftY.toFixed(1)}})`);
                    }}
                  }}
                }}

                // Feedback visual instantâneo de zoom
                const livePercent = Math.round(pinchStartZoom * pinchCurScale * 100);
                const mobBadge = document.getElementById('matrixMobileZoomPercent');
                if (mobBadge) mobBadge.innerText = livePercent + '%';
                const topBadge = document.getElementById('matrixZoomLabel');
                if (topBadge) topBadge.innerText = (livePercent / 100).toFixed(1) + 'x';
              }});
            }}
          }}
          return;
        }}

        // 2. PAN COM 1 DEDO
        if (!isPinching && e.touches.length === 1) {{
          const curX = e.touches[0].clientX;
          const curY = e.touches[0].clientY;
          const deltaX = curX - touchStartX;
          const deltaY = curY - touchStartY;

          if (!touchIntentLocked) {{
            if (Math.hypot(deltaX, deltaY) > 6) {{
              touchIntentLocked = true;
              if (matrixZoom <= 1.05 && Math.abs(deltaY) > Math.abs(deltaX)) {{
                isPageScrolling = true;
                isPanDragging = false;
                return;
              }} else if (matrixZoom > 1.05) {{
                isPageScrolling = false;
                isPanDragging = true;
                hasMovedDuringPan = true;
              }}
            }} else {{
              return;
            }}
          }}

          if (isPageScrolling) return;

          if (isPanDragging && matrixZoom > 1.05) {{
            if (e.cancelable) e.preventDefault();
            hasMovedDuringPan = true;

            const dxSvg = ((curX - panStartScreenX) / rect.width) * 1200;
            const dySvg = ((curY - panStartScreenY) / rect.height) * 700;
            panCurDxSvg = dxSvg;
            panCurDySvg = dySvg;

            if (!rafPending) {{
              rafPending = true;
              requestAnimationFrame(() => {{
                rafPending = false;
                if (!isPanDragging) return;
                const bgLayer = document.getElementById('matrixBackgroundLayer');
                if (bgLayer) bgLayer.setAttribute('transform', `translate(${{panCurDxSvg.toFixed(2)}}, ${{panCurDySvg.toFixed(2)}})`);
                const bubblesGroup = document.getElementById('matrixBubblesGroup');
                if (bubblesGroup) bubblesGroup.setAttribute('transform', `translate(${{panCurDxSvg.toFixed(2)}}, ${{panCurDySvg.toFixed(2)}})`);
              }});
            }}
          }}
        }}
      }}, {{ passive: false }});

      window.addEventListener('touchend', (e) => {{
        if (e.touches.length === 0) {{
          const padL = 70, padR = 30, padT = 35, padB = 55;
          const innerW = 1200 - padL - padR;
          const innerH = 700 - padT - padB;
          const isPl = currentXMetric === 'pl';
          const baseXMax = isPl ? 35.0 : 25.0;
          const baseXMin = 0;
          const baseYMax = 100.0;
          const baseYMin = 20.0;

          if (isPinching) {{
            isPinching = false;
            const finalZoom = Math.min(8.0, Math.max(1.0, pinchStartZoom * pinchCurScale));
            const cfg = getMatrixBaseConfig();
            if (finalZoom <= 1.05) {{
              matrixZoom = 1.0;
              matrixCenterX = cfg.baseCenterX;
              matrixCenterY = cfg.baseCenterY;
            }} else {{
              const oldSpanX = cfg.baseSpanX / pinchStartZoom;
              const oldSpanY = cfg.baseSpanY / pinchStartZoom;
              const curXMin = matrixCenterX - oldSpanX / 2;
              const curYMin = matrixCenterY - oldSpanY / 2;

              const dataX = curXMin + ((pinchAnchorSvgX - padL) / innerW) * oldSpanX;
              const dataY = curYMin + (1 - (pinchAnchorSvgY - padT) / innerH) * oldSpanY;

              const newSpanX = cfg.baseSpanX / finalZoom;
              const newSpanY = cfg.baseSpanY / finalZoom;

              const offSvgX = (pinchAnchorSvgX + pinchCurDxSvg) - (padL + innerW / 2);
              const offSvgY = (pinchAnchorSvgY + pinchCurDySvg) - (padT + innerH / 2);

              matrixCenterX = dataX - (offSvgX / innerW) * newSpanX;
              matrixCenterY = dataY + (offSvgY / innerH) * newSpanY;
              matrixZoom = finalZoom;
            }}

            const bgLayer = document.getElementById('matrixBackgroundLayer');
            if (bgLayer) bgLayer.removeAttribute('transform');
            const bubblesGroup = document.getElementById('matrixBubblesGroup');
            if (bubblesGroup) {{
              const kids = bubblesGroup.children;
              for (let i = 0; i < kids.length; i++) kids[i].removeAttribute('transform');
              bubblesGroup.removeAttribute('transform');
            }}
            updateZoomLabel();
            renderMatrix();
          }} else if (isPanDragging && hasMovedDuringPan) {{
            isPanDragging = false;
            const spanX = (baseXMax - baseXMin) / matrixZoom;
            const spanY = (baseYMax - baseYMin) / matrixZoom;
            matrixCenterX = panStartCenterX - (panCurDxSvg / innerW) * spanX;
            matrixCenterY = panStartCenterY + (panCurDySvg / innerH) * spanY;

            const bgLayer = document.getElementById('matrixBackgroundLayer');
            if (bgLayer) bgLayer.removeAttribute('transform');
            const bubblesGroup = document.getElementById('matrixBubblesGroup');
            if (bubblesGroup) bubblesGroup.removeAttribute('transform');
            renderMatrix();
          }}

          isPanDragging = false;
          isPageScrolling = false;

          // Detecção de Duplo Toque Rápido (Double-Tap Mobile)
          const tapDuration = Date.now() - touchStartTime;
          if (!hasMovedDuringPan && tapDuration < 280) {{
            const now = Date.now();
            const timeDiff = now - lastTapTime;
            const dist = Math.hypot(touchStartX - lastTapX, touchStartY - lastTapY);

            if (timeDiff > 40 && timeDiff < 360 && dist < 36) {{
              lastTapTime = 0;
              if (matrixZoom <= 1.25) {{
                smoothAnimateZoom(2.4, touchStartX, touchStartY);
              }} else {{
                smoothAnimateZoom(1.0);
              }}
            }} else {{
              lastTapTime = now;
              lastTapX = touchStartX;
              lastTapY = touchStartY;
            }}
          }}
        }}
      }});

      let wheelRaf = null;
      let targetWheelZoom = null;
      let targetWheelClientX = null;
      let targetWheelClientY = null;

      function handleMatrixWheel(e) {{
        e.preventDefault();
        e.stopPropagation();

        if (matrixAnimFrame) {{
          cancelAnimationFrame(matrixAnimFrame);
          matrixAnimFrame = null;
        }}

        const bgLayer = document.getElementById('matrixBackgroundLayer');
        if (bgLayer && bgLayer.hasAttribute('transform')) bgLayer.removeAttribute('transform');
        const bubblesGroup = document.getElementById('matrixBubblesGroup');
        if (bubblesGroup && bubblesGroup.hasAttribute('transform')) {{
          bubblesGroup.removeAttribute('transform');
          const kids = bubblesGroup.children;
          for (let i = 0; i < kids.length; i++) kids[i].removeAttribute('transform');
        }}

        let normalizedDelta = -e.deltaY;
        if (e.deltaMode === 1) normalizedDelta *= 33;
        else if (e.deltaMode === 2) normalizedDelta *= 400;

        const clampedDelta = Math.max(-250, Math.min(250, normalizedDelta));
        const factor = Math.exp(clampedDelta * 0.0018);

        const currentTarget = (targetWheelZoom !== null) ? targetWheelZoom : matrixZoom;
        let nextZoom = currentTarget * factor;
        if (factor > 1.0) {{
          nextZoom = Math.max(currentTarget * 1.08, nextZoom);
        }} else if (factor < 1.0) {{
          nextZoom = Math.min(currentTarget * 0.92, nextZoom);
        }}

        targetWheelZoom = Math.min(8.0, Math.max(1.0, nextZoom));
        targetWheelClientX = e.clientX;
        targetWheelClientY = e.clientY;

        if (!wheelRaf) {{
          wheelRaf = requestAnimationFrame(() => {{
            wheelRaf = null;
            if (targetWheelZoom === null) return;
            const target = calcMatrixZoomTarget(targetWheelZoom, targetWheelClientX, targetWheelClientY);
            targetWheelZoom = null;
            matrixZoom = target.zoom;
            matrixCenterX = target.centerX;
            matrixCenterY = target.centerY;
            updateZoomLabel();
            renderMatrix();
          }});
        }}
      }}

      svg.addEventListener('wheel', handleMatrixWheel, {{ passive: false }});
      const matrixCont = document.getElementById('matrixContainer');
      if (matrixCont && matrixCont !== svg) {{
        matrixCont.addEventListener('wheel', handleMatrixWheel, {{ passive: false }});
      }}
    }}

    // RENDERIZADOR DE GAUGES ANALÓGICOS BLOOMBERG CALIBRADOS COM BENCHMARKS
    function renderAnalogGauge(svgId, val, minVal, maxVal, label, options = {{}}) {{
      const svg = document.getElementById(svgId);
      if (!svg) return;

      if (options.isFinancial) {{
        svg.innerHTML = `
          <g transform="translate(80, 48)">
            <path d="M -50 0 A 50 50 0 0 1 50 0" fill="none" stroke="#E2E8F0" stroke-width="7" stroke-linecap="round" />
            <text x="0" y="-14" text-anchor="middle" fill="#0284C7" font-size="11" font-family="JetBrains Mono" font-weight="700">BANCOS</text>
            <text x="0" y="0" text-anchor="middle" fill="#64748B" font-size="8.5" font-family="Inter">Intermediação</text>
            <text x="0" y="14" text-anchor="middle" fill="#059669" font-size="9" font-family="JetBrains Mono" font-weight="bold">Basileia Ok</text>
          </g>
          <text x="80" y="73" text-anchor="middle" fill="#334155" font-size="10" font-family="JetBrains Mono" font-weight="700" letter-spacing="0.5">${{label.toUpperCase()}}</text>
          <text x="80" y="85" text-anchor="middle" fill="#64748B" font-size="8.5" font-family="Inter" font-weight="500">Ref: Basileia &gt; 11%</text>
        `;
        return;
      }}

      if (val === null || val === undefined || isNaN(val)) {{
        svg.innerHTML = `
          <g transform="translate(80, 48)">
            <path d="M -50 0 A 50 50 0 0 1 50 0" fill="none" stroke="#E2E8F0" stroke-width="7" stroke-linecap="round" />
            <text x="0" y="0" text-anchor="middle" fill="#94A3B8" font-size="11" font-family="JetBrains Mono" font-weight="bold">N/D</text>
          </g>
          <text x="80" y="73" text-anchor="middle" fill="#334155" font-size="10" font-family="JetBrains Mono" font-weight="700" letter-spacing="0.5">${{label.toUpperCase()}}</text>
          <text x="80" y="85" text-anchor="middle" fill="#64748B" font-size="8.5" font-family="Inter" font-weight="500">${{options.refText || ''}}</text>
        `;
        return;
      }}

      const norm = Math.max(0, Math.min(1, (val - minVal) / (maxVal - minVal)));
      const angleDeg = -180 + norm * 180;
      const angleRad = (angleDeg * Math.PI) / 180;

      const r = 50;
      const needleLen = 38;
      const nx = needleLen * Math.cos(angleRad);
      const ny = needleLen * Math.sin(angleRad);

      let valText = options.displayVal || (options.isPercent ? formatNumberBR(val * 100, 1, '%') : (options.isMultiple ? formatNumberBR(val, 1, 'x') : formatNumberBR(val, 1)));
      if (options.isSpread && !options.displayVal) valText = (val > 0 ? '+' : '') + formatNumberBR(val, 1, '%');
      if (options.isDebt && val < 0) valText = 'Caixa Líq.';

      // Cor semântica do texto
      let fillColor = '#059669';
      if (options.isDebt) {{
        fillColor = val <= 1.0 ? '#059669' : (val <= 2.2 ? '#D97706' : '#DC2626');
      }} else if (options.isSpread) {{
        fillColor = val >= 2.0 ? '#059669' : (val >= 0 ? '#D97706' : '#DC2626');
      }} else {{
        // ROIC / ROE: >= 15% é Verde Top, 10-15% Neutro, < 10% Alerta
        fillColor = val >= 0.15 ? '#059669' : (val >= 0.10 ? '#D97706' : '#DC2626');
      }}

      // Referência visual no arco (Tick mark)
      let refTickHtml = '';
      if (options.refVal !== undefined && options.refVal !== null) {{
        const refNorm = Math.max(0, Math.min(1, (options.refVal - minVal) / (maxVal - minVal)));
        const refDeg = -180 + refNorm * 180;
        const refRad = (refDeg * Math.PI) / 180;
        const rx1 = (r - 6) * Math.cos(refRad);
        const ry1 = (r - 6) * Math.sin(refRad);
        const rx2 = (r + 6) * Math.cos(refRad);
        const ry2 = (r + 6) * Math.sin(refRad);
        refTickHtml = `<line x1="${{rx1.toFixed(1)}}" y1="${{ry1.toFixed(1)}}" x2="${{rx2.toFixed(1)}}" y2="${{ry2.toFixed(1)}}" stroke="#334155" stroke-width="2" stroke-linecap="round" opacity="0.85" />`;
      }}

      // Gradiente semântico: Se for Dívida, inverte! (Verde na esquerda/Caixa Líquido e Vermelho na direita/Dívida alta)
      const gradStops = options.isDebt ? `
        <stop offset="0%" stop-color="#059669" />
        <stop offset="35%" stop-color="#10B981" />
        <stop offset="65%" stop-color="#F59E0B" />
        <stop offset="100%" stop-color="#EF4444" />
      ` : `
        <stop offset="0%" stop-color="#EF4444" />
        <stop offset="40%" stop-color="#F59E0B" />
        <stop offset="70%" stop-color="#10B981" />
        <stop offset="100%" stop-color="#059669" />
      `;

      svg.innerHTML = `
        <defs>
          <linearGradient id="gaugeGrad_${{svgId}}" x1="0" y1="0" x2="1" y2="0">
            ${{gradStops}}
          </linearGradient>
        </defs>
        <g transform="translate(80, 48)">
          <path d="M -${{r}} 0 A ${{r}} ${{r}} 0 0 1 ${{r}} 0" fill="none" stroke="#E2E8F0" stroke-width="6.5" stroke-linecap="round" />
          <path d="M -${{r}} 0 A ${{r}} ${{r}} 0 0 1 ${{r}} 0" fill="none" stroke="url(#gaugeGrad_${{svgId}})" stroke-width="6.5" stroke-linecap="round" opacity="0.9" />
          ${{refTickHtml}}
          <line x1="0" y1="0" x2="${{nx.toFixed(1)}}" y2="${{ny.toFixed(1)}}" stroke="#0F172A" stroke-width="2.5" stroke-linecap="round" />
          <circle cx="0" cy="0" r="4" fill="#0F172A" />
          <circle cx="0" cy="0" r="1.5" fill="#FFFFFF" />
          <text x="0" y="16" text-anchor="middle" fill="${{fillColor}}" font-size="12" font-family="JetBrains Mono" font-weight="800">${{valText}}</text>
        </g>
        <text x="80" y="73" text-anchor="middle" fill="#334155" font-size="10" font-family="JetBrains Mono" font-weight="700" letter-spacing="0.5">${{label.toUpperCase()}}</text>
        <text x="80" y="85" text-anchor="middle" fill="#64748B" font-size="8.5" font-family="Inter" font-weight="500">${{options.refText || ''}}</text>
      `;
    }}

    // RENDERIZAR PAINEL DE DIAGNÓSTICO
    function renderDiagnosis() {{
      let s = APP_DATA.stocks.find(item => item.ticker === selectedTicker);
      if (!s) {{
        const filtered = getFilteredStocks();
        s = filtered.length > 0 ? filtered[0] : APP_DATA.stocks[0];
        if (s) selectedTicker = s.ticker;
      }}
      if (!s) return;

      const volStr = formatBillions(s.liq_2m);
      const categories = getDisplayStockCategories(s);
      const qualityCats = categories.filter(c => c.group === 'QUALIDADE').slice(0, 4);
      const valuationCats = categories.filter(c => c.group === 'VALUATION').slice(0, 4);

      const renderDrawerPills = (list, emptyText) => {{
        if (!list || list.length === 0) {{
          return '<span class="text-[10px] font-mono text-slate-400 italic">' + emptyText + '</span>';
        }}
        return list.map(c => `
          <button onclick="filterByCategory('${{c.id}}')" class="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[10px] font-mono font-medium ${{c.bgClass}} hover:brightness-95 transition cursor-pointer" title="Filtrar tabela para ver todas as empresas em ${{c.label}}">
            <span class="w-1.5 h-1.5 rounded-full ${{c.ledClass}} inline-block"></span>
            <span>${{c.shortLabel || c.label}}</span>
          </button>
        `).join('');
      }};

      // Card Cabeçalho estilo Glassmorphic Fintech
      const headScoreColor = s.quality_score >= 80 ? 'bg-emerald-100 text-emerald-900 border-emerald-300 font-bold' : (s.quality_score >= 65 ? 'bg-amber-100 text-amber-900 border-amber-300 font-bold' : (s.quality_score < 50 ? 'bg-rose-100 text-rose-900 border-rose-300 font-bold' : 'bg-slate-100 text-slate-800 border-slate-300 font-bold'));

      document.getElementById('diagHeaderCard').innerHTML = `
        <div class="flex justify-between items-start gap-3">
          <div class="flex items-center gap-3">
            ${{getStockLogoHtml(s.ticker, s.empresa, 'w-11 h-11')}}
            <div>
              <div class="text-2xl font-bold font-mono text-slate-900 tracking-tight flex items-center gap-2">
                <span>${{s.ticker}}</span>
                <span class="text-xs px-2.5 py-0.5 rounded-full font-sans font-bold ${{s.is_latest_balanco ? 'bg-emerald-100 text-emerald-900 border border-emerald-300' : 'bg-slate-100 text-slate-800 border border-slate-300'}}">
                  ${{s.tri_balanco}}
                </span>
              </div>
              <div class="text-sm font-bold text-slate-900 truncate max-w-[280px] mt-0.5">${{s.empresa}}</div>
              <div class="text-xs text-slate-600 font-sans mt-0.5 font-medium">${{s.is_financial ? 'Setor Financeiro' : (s.setor || 'Geral')}} • Cotação: <b class="text-slate-900 font-mono font-bold tabular-nums">${{formatCurrency(s.cotacao)}}</b> • Liq: ${{volStr}}/d</div>
            </div>
          </div>
          <div class="flex flex-col items-end gap-1.5">
            <span class="px-3 py-1 rounded-full font-mono font-bold text-xs sm:text-sm border ${{headScoreColor}} shadow-2xs flex items-center gap-1.5">
              <span>SCORE ${{formatNumberBR(s.quality_score, 1)}}</span>
              <span class="text-[10px] font-mono opacity-85">• ${{s.quality_score >= 80 ? 'Tier 1 (Wide Moat)' : (s.quality_score >= 65 ? 'Tier 2 (Narrow Moat)' : (s.quality_score >= 50 ? 'Tier 3 (Sem Fosso / Cíclica)' : 'Tier 4 (Risco de Capital)'))}}</span>
            </span>
            <div class="text-[11px] font-mono text-slate-600 font-medium mt-0.5">
              P/L Teórico Ajustado: <b class="text-slate-900 font-bold tabular-nums">${{formatMultiple(calcAdjustedFairPL(s))}}</b>
            </div>
          </div>
        </div>

        <!-- Rótulos de Categorias Divididos por Grupo (Status Pills) -->
        <div class="mt-3 pt-2.5 border-t border-slate-200 space-y-1.5">
          <div class="flex flex-wrap items-center gap-1.5">
            <span class="text-[9.5px] font-mono font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1 min-w-[140px]">
              <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 inline-block"></span> QUALIDADE &amp; BALANÇO:
            </span>
            <div class="flex flex-wrap items-center gap-1">
              ${{renderDrawerPills(qualityCats, 'Padrão setorial')}}
            </div>
          </div>
          <div class="flex flex-wrap items-center gap-1.5">
            <span class="text-[9.5px] font-mono font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1 min-w-[140px]">
              <span class="w-1.5 h-1.5 rounded-full bg-cyan-500 inline-block"></span> VALUATION &amp; MOMENTO:
            </span>
            <div class="flex flex-wrap items-center gap-1">
              ${{renderDrawerPills(valuationCats, 'Neutro')}}
            </div>
          </div>
        </div>
      `;

      // Renderizar os 3 Semicircular Gauges Bloomberg Calibrados com Benchmarks
      const gaugeMetricVal = s.is_financial ? (s.roe !== null ? s.roe : 0) : (s.roic !== null ? s.roic : (s.roe || 0));
      const gaugeMetricLabel = s.is_financial ? 'ROE do Acionista' : 'ROIC Operacional';
      const gaugeMetricRef = s.is_financial ? 'Ref ROE: ≥ 15%' : 'Ref ROIC: ≥ 15%';
      renderAnalogGauge('gaugeRoe', gaugeMetricVal, 0.0, 0.35, gaugeMetricLabel, {{
        isPercent: true,
        displayVal: formatPercent(gaugeMetricVal),
        refVal: 0.15,
        refText: gaugeMetricRef
      }});

      renderAnalogGauge('gaugeDebt', s.div_liq_ebitda, -1.0, 3.5, 'Dív. Líq./EBITDA', {{
        isDebt: true,
        isFinancial: s.is_financial,
        refVal: 2.0,
        refText: 'Teto: 2.0x • Caixa = Top',
        displayVal: s.is_financial ? 'N/A' : (s.div_liq_ebitda !== null ? (s.div_liq_ebitda < 0 ? 'Caixa Líq.' : formatNumberBR(s.div_liq_ebitda, 2, 'x')) : 'N/D')
      }});

      renderAnalogGauge('gaugeSpread', s.ey_spread, -4.0, 10.0, 'Spread NTN-B', {{
        isSpread: true,
        refVal: 0.0,
        refText: 'Prêmio Real: > 0%',
        displayVal: s.ey_spread !== null ? (s.ey_spread > 0 ? '+' : '') + formatNumberBR(s.ey_spread, 1, '%') : 'N/D'
      }});

      // Radar Polar SVG
      renderPolarRadar(s);

      // KPI Grid com Distinção Rigorosa entre ROIC e ROE
      const spreadStr = s.ey_spread !== null ? (s.ey_spread > 0 ? '+' : '') + formatNumberBR(s.ey_spread, 1, '%') : 'N/D';
      const spreadColor = getColorSpread(s.ey_spread);
      const roicColor = s.is_financial ? 'text-slate-400' : getColorRoic(s.roic);
      const roeColor = getColorRoe(s.roe);
      const mrgColor = getColorMrgLiq(s.mrg_liq);
      const debtColor = getColorDebt(s.div_liq_ebitda, s.is_financial);
      const debtVal = s.div_liq_ebitda;
      const debtStr = s.is_financial ? 'Bancos' : (debtVal !== null ? (debtVal < 0 ? 'Caixa Líq. 🛡️' : formatNumberBR(debtVal, 2, 'x')) : 'N/D');

      const payoutStr = s.payout_implicito !== null ? formatNumberBR(s.payout_implicito, 0, '%') : 'N/D';
      let payoutColor = 'text-slate-500';
      if (s.payout_implicito !== null) {{
        const pVal = Number(s.payout_implicito);
        if (pVal > 100) payoutColor = 'text-rose-700 font-bold';
        else if (pVal >= 30 && pVal <= 85) payoutColor = 'text-emerald-700 font-bold';
        else if (pVal > 85) payoutColor = 'text-amber-800 font-semibold';
        else payoutColor = 'text-indigo-800 font-semibold';
      }}

      const sb = s.score_breakdown || {{}};
      const basPct = sb.basileia_pct !== undefined && sb.basileia_pct !== null ? Number(sb.basileia_pct) : null;
      const debtCardTitle = (s.is_financial && basPct !== null) ? 'Índice Basileia' : 'Dív.Líq / EBITDA';
      const debtCardVal = (s.is_financial && basPct !== null) ? formatNumberBR(basPct, 1, '%') : debtStr;
      const debtCardColor = (s.is_financial && basPct !== null)
        ? (basPct >= 15.0 ? 'text-emerald-700 font-bold' : (basPct >= 13.0 ? 'text-amber-800 font-semibold' : 'text-rose-700 font-bold'))
        : debtColor;
      const debtCardSub = (s.is_financial && basPct !== null)
        ? `${{sb.basileia_quarter || 'Bacen'}} | Mín. ${{sb.basileia_min_pct !== null && sb.basileia_min_pct !== undefined ? formatNumberBR(sb.basileia_min_pct, 1, '%') : '-'}}`
        : (s.is_financial ? 'Regulação Bacen' : 'Solvência Auditada');

      document.getElementById('kpiGrid').innerHTML = `
        <div class="glass-card rounded-xl border border-slate-200 p-2.5 text-center">
          <div class="text-[10px] text-slate-700 uppercase font-bold flex items-center justify-center gap-1">
            <span>ROIC (Operacional)</span>
            <span class="info-badge cursor-pointer" data-tooltip="roic">ⓘ</span>
          </div>
          <div class="text-sm font-bold ${{roicColor}} mt-0.5">${{s.is_financial ? 'N/A (Bancos)' : formatPercent(s.roic)}}</div>
          <div class="text-[9px] text-slate-500 font-sans mt-0.5">${{s.is_financial ? 'Inaplicável a bancos' : 'Capital Investido'}}</div>
        </div>
        <div class="glass-card rounded-xl border border-slate-200 p-2.5 text-center">
          <div class="text-[10px] text-slate-700 uppercase font-bold flex items-center justify-center gap-1">
            <span>ROE (do Acionista)</span>
            <span class="info-badge cursor-pointer" data-tooltip="roe">ⓘ</span>
          </div>
          <div class="text-sm font-bold ${{roeColor}} mt-0.5">${{formatPercent(s.roe)}}</div>
          <div class="text-[9px] text-slate-500 font-sans mt-0.5">Retorno s/ Patrimônio</div>
        </div>
        <div class="glass-card rounded-xl border border-slate-200 p-2.5 text-center">
          <div class="text-[10px] text-slate-700 uppercase font-bold flex items-center justify-center gap-1">
            <span>Spread NTN-B</span>
            <span class="info-badge cursor-pointer" data-tooltip="ey_spread">ⓘ</span>
          </div>
          <div class="text-sm font-bold ${{spreadColor}} mt-0.5">${{spreadStr}}</div>
          <div class="text-[9px] text-slate-500 font-sans mt-0.5">Ref: 6,5% a.a.</div>
        </div>
        <div class="glass-card rounded-xl border border-slate-200 p-2.5 text-center">
          <div class="text-[10px] text-slate-700 uppercase font-bold flex items-center justify-center gap-1">
            <span>${{debtCardTitle}}</span>
            <span class="info-badge cursor-pointer" data-tooltip="debt">ⓘ</span>
          </div>
          <div class="text-sm font-bold ${{debtCardColor}} mt-0.5">${{debtCardVal}}</div>
          <div class="text-[9px] text-slate-500 font-sans mt-0.5">${{debtCardSub}}</div>
        </div>
        <div class="glass-card rounded-xl border border-slate-200 p-2.5 text-center">
          <div class="text-[10px] text-slate-700 uppercase font-bold flex items-center justify-center gap-1">
            <span>Margem Líq.</span>
            <span class="info-badge cursor-pointer" data-tooltip="mrg_liq">ⓘ</span>
          </div>
          <div class="text-sm font-bold ${{mrgColor}} mt-0.5">${{formatPercent(s.mrg_liq)}}</div>
          <div class="text-[9px] text-slate-500 font-sans mt-0.5">Conversão em Lucro</div>
        </div>
        <div class="glass-card rounded-xl border border-slate-200 p-2.5 text-center">
          <div class="text-[10px] text-slate-700 uppercase font-bold flex items-center justify-center gap-1">
            <span>Payout Implícito</span>
            <span class="info-badge cursor-pointer" data-tooltip="payout">ⓘ</span>
          </div>
          <div class="text-sm font-bold ${{payoutColor}} mt-0.5">${{payoutStr}}</div>
          <div class="text-[9px] text-slate-500 font-sans mt-0.5">${{s.payout_tag ? s.payout_tag.split(' ')[1] || 'Normal' : 'Normal'}}</div>
        </div>
      `;

      // Espelho Balanço & DRE Reorganizado em Cartões Estruturados
      document.getElementById('auditSourceText').innerHTML = `
        <span class="text-slate-600 font-medium flex items-center gap-1.5"><span>🏛️</span> Fonte: ${{s.details.audit_source || 'Fundamentus'}}</span>
        <span class="px-2.5 py-0.5 rounded-full text-[10px] font-bold ${{s.is_latest_balanco ? 'bg-emerald-100 text-emerald-900 border border-emerald-300' : 'bg-slate-100 text-slate-800 border border-slate-300'}}">
          📅 Balanço Auditado: ${{s.ult_balanco}} (${{s.tri_balanco}})
        </span>
      `;

      const res10 = sb.resiliencia_10a || {{}};
      const convStr = (sb.cash_conversion_pct !== null && sb.cash_conversion_pct !== undefined) ? formatNumberBR(sb.cash_conversion_pct, 0, '%') : 'N/D';
      const fcfYStr = (sb.fcf_yield_pct !== null && sb.fcf_yield_pct !== undefined) ? formatNumberBR(sb.fcf_yield_pct, 1, '%') : 'N/D';
      const res10Str = (res10.anos_avaliados && res10.anos_avaliados > 0)
        ? `${{res10.anos_lucro}}/${{res10.anos_avaliados}} anos c/ lucro${{res10.roe_medio_10a_pct !== null && res10.roe_medio_10a_pct !== undefined ? ' (ROE méd. ' + formatNumberBR(res10.roe_medio_10a_pct, 1, '%') + ')' : ''}}`
        : 'Série 10A indisponível';
      const ajustesArr = Array.isArray(sb.ajustes_aplicados) ? sb.ajustes_aplicados : [];
      const ajustesHtml = ajustesArr.length > 0
        ? ajustesArr.map(a => `<span class="px-2 py-0.5 rounded-md text-[10px] font-medium ${{a.startsWith('+') ? 'bg-emerald-50 text-emerald-800 border border-emerald-200' : 'bg-amber-50 text-amber-900 border border-amber-200'}}">${{a}}</span>`).join('')
        : '<span class="text-[10px] text-slate-500 italic">Sem travas ou penalidades adicionais — nota composta puramente pelos 3 pilares auditados.</span>';

      document.getElementById('balanceSheetDetails').innerHTML = `
        <!-- Card 0: Auditoria Factual & Transparência do Score -->
        <div class="col-span-full glass-card rounded-xl p-3.5 border border-slate-200 bg-slate-50/70 flex flex-col gap-2">
          <div class="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 pb-1.5">
            <div class="font-bold text-slate-800 text-xs flex items-center gap-1.5">
              <span>🔎</span> Transparência do Score &amp; Fatos Auditados (Zero Previsões)
            </div>
            <div class="text-[10px] font-mono text-slate-600">
              Rentabilidade (40%): <b class="text-slate-900">${{formatNumberBR(s.pilar_rentabilidade, 1)}}</b> ·
              Solidez (35%): <b class="text-slate-900">${{formatNumberBR(s.pilar_solidez, 1)}}</b> ·
              Consistência (25%): <b class="text-slate-900">${{formatNumberBR(s.pilar_consistencia, 1)}}</b>
            </div>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-2 text-[11px] font-mono">
            <div class="bg-white rounded-lg border border-slate-200/80 px-2.5 py-1.5 flex justify-between items-center">
              <span class="text-slate-600 font-sans font-medium">${{s.is_financial ? 'Basileia Auditada:' : 'Conversão FCO / LL:'}}</span>
              <b class="text-slate-900">${{s.is_financial ? (basPct !== null ? formatNumberBR(basPct, 1, '%') : 'N/D') : convStr}}</b>
            </div>
            <div class="bg-white rounded-lg border border-slate-200/80 px-2.5 py-1.5 flex justify-between items-center">
              <span class="text-slate-600 font-sans font-medium">${{s.is_financial ? 'Basileia Mín. Hist.:' : 'FCF Yield (Caixa Livre):'}}</span>
              <b class="text-slate-900">${{s.is_financial ? (sb.basileia_min_pct !== null && sb.basileia_min_pct !== undefined ? formatNumberBR(sb.basileia_min_pct, 1, '%') : 'N/D') : fcfYStr}}</b>
            </div>
            <div class="bg-white rounded-lg border border-slate-200/80 px-2.5 py-1.5 flex justify-between items-center">
              <span class="text-slate-600 font-sans font-medium">Ciclo 10A (2016–25):</span>
              <b class="text-slate-900 text-[10px]">${{res10Str}}</b>
            </div>
          </div>
          <div class="flex flex-wrap gap-1.5 pt-0.5">${{ajustesHtml}}</div>
        </div>
        <!-- Card 1: Valuation & Mercado -->
        <div class="glass-card rounded-xl p-4 flex flex-col gap-2 border border-slate-200">
          <div class="font-bold text-amber-900 text-xs flex items-center gap-1.5 border-b border-slate-200 pb-1.5">
            <span><svg class="w-3.5 h-3.5 stroke-[1.75] inline-block text-amber-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M20.59 13.41l-7.17 7.17a2 2 0 01-2.83 0L2 12V2h10l8.59 8.59a2 2 0 010 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/></svg></span> Valuation &amp; Mercado
          </div>
          <div class="space-y-1 text-[11px] font-mono">
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Cotação Atual:</span> <b class="text-slate-900 font-bold">${{formatCurrency(s.cotacao)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Liquidez Média (2m):</span> <b class="text-slate-900 font-bold">${{volStr}}/dia</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Faixa 52 Semanas:</span> <b class="text-slate-800 font-semibold">${{formatCurrency(s.details.min_52sem)}} - ${{formatCurrency(s.details.max_52sem)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Valor de Mercado:</span> <b class="text-slate-900 font-bold">${{formatBillions(s.details.valor_mercado)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Valor da Firma (EV):</span> <b class="text-slate-900 font-bold">${{formatBillions(s.details.valor_firma)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">P/L (12M LTM):</span> <b class="${{getColorPl(s.pl)}} font-bold">${{formatMultiple(s.pl)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">P/L Run-Rate (${{s.tri_balanco ? s.tri_balanco.split(' ')[0] : '3M'}}):</span> <b class="${{getColorPl(s.pl_run_rate)}} font-bold">${{s.pl_run_rate ? formatMultiple(s.pl_run_rate) : 'N/D'}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">P/VP:</span> <b class="text-slate-800 font-bold">${{formatMultiple(s.pvp)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">EV / EBITDA:</span> <b class="text-slate-800 font-bold">${{s.is_financial ? 'N/A (Bancos)' : formatMultiple(s.ev_ebitda)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">ROIC (Capital Investido):</span> <b class="${{s.is_financial ? 'text-slate-400 font-normal' : getColorRoic(s.roic)}} font-bold">${{s.is_financial ? 'N/A (Bancos)' : formatPercent(s.roic)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">ROE (Patrimônio Líquido):</span> <b class="${{getColorRoe(s.roe)}} font-bold">${{formatPercent(s.roe)}}</b></div>
            <div class="flex justify-between py-0.5"><span class="text-slate-600 font-sans font-medium">Dividend Yield:</span> <b class="${{getColorDy(s.div_yield)}} font-bold">${{formatPercent(s.div_yield)}}</b></div>
          </div>
        </div>

        <!-- Card 2: Balanço Patrimonial & Solvência -->
        <div class="glass-card rounded-xl p-4 flex flex-col gap-2 border border-slate-200">
          <div class="font-bold text-sky-900 text-xs flex items-center gap-1.5 border-b border-slate-200 pb-1.5">
            <span><svg class="w-3.5 h-3.5 stroke-[1.75] inline-block text-sky-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg></span> Balanço &amp; Solvência
          </div>
          <div class="space-y-1 text-[11px] font-mono">
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Ativo Total:</span> <b class="text-slate-900 font-bold">${{formatBillions(s.details.ativo_total)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Ativo Circulante:</span> <b class="text-slate-900 font-bold">${{formatBillions(s.details.ativo_circulante)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Disponibilidades (Caixa):</span> <b class="text-emerald-700 font-bold">${{formatBillions(s.details.disponibilidades)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Dívida Bruta:</span> <b class="text-slate-800 font-bold">${{formatBillions(s.details.divida_bruta)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Dívida Líquida:</span> <b class="${{s.details.divida_liquida <= 0 ? 'text-emerald-700 font-bold' : (s.details.divida_liquida > 1e10 ? 'text-rose-700 font-bold' : 'text-slate-900 font-bold')}}">${{formatBillions(s.details.divida_liquida)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Dív. Líq. / EBITDA:</span> <b class="${{getColorDebt(s.div_liq_ebitda, s.is_financial)}} font-bold">${{s.is_financial ? 'N/A (Bancos)' : formatMultiple(s.div_liq_ebitda)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Patrimônio Líquido:</span> <b class="text-slate-900 font-bold">${{formatBillions(s.details.patrimonio_liquido)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Valor Patrimonial / Ação:</span> <b class="text-slate-800 font-bold">${{formatCurrency(s.details.vpa)}}</b></div>
            <div class="flex justify-between py-0.5"><span class="text-slate-600 font-sans font-medium">Estrutura de Capital:</span> <b class="${{s.details.divida_liquida <= 0 ? 'text-emerald-800 font-semibold' : 'text-amber-800 font-semibold'}}">${{s.details.divida_liquida <= 0 ? 'Caixa Líquido Positivo 🛡️' : 'Alavancagem Normal'}}</b></div>
          </div>
        </div>

        <!-- Card 3: DRE & Geração de Resultados (12M) -->
        <div class="glass-card rounded-xl p-4 flex flex-col gap-2 border border-slate-200">
          <div class="font-bold text-emerald-900 text-xs flex items-center gap-1.5 border-b border-slate-200 pb-1.5">
            <span><svg class="w-3.5 h-3.5 stroke-[1.75] inline-block text-emerald-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M4 4v16h16M4 12h16M12 4v16"/></svg></span> DRE &amp; Desempenho Operacional
          </div>
          <div class="space-y-1 text-[11px] font-mono">
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Receita Líquida (12m):</span> <b class="text-slate-900 font-bold">${{formatBillions(s.details.receita_liq_12m)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">EBIT Operacional (12m):</span> <b class="${{s.details.ebit_12m < 0 ? 'text-rose-700 font-bold' : 'text-slate-900 font-bold'}}">${{formatBillions(s.details.ebit_12m)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Lucro Líquido (12m):</span> <b class="${{s.details.lucro_liq_12m < 0 ? 'text-rose-700 font-bold' : 'text-emerald-700 font-bold'}}">${{formatBillions(s.details.lucro_liq_12m)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Lucro Trimestre (${{s.tri_balanco ? s.tri_balanco.split(' ')[0] : '3M'}}):</span> <b class="${{s.details.lucro_liq_3m < 0 ? 'text-rose-700 font-bold' : 'text-emerald-700 font-bold'}}">${{formatBillions(s.details.lucro_liq_3m)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">LPA (Lucro por Ação):</span> <b class="text-slate-800 font-bold">${{formatCurrency(s.details.lpa)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Margem Bruta:</span> <b class="${{s.mrg_bruta < 0 ? 'text-rose-700 font-bold' : 'text-slate-800 font-bold'}}">${{formatPercent(s.mrg_bruta)}}</b></div>
            <div class="flex justify-between py-0.5"><span class="text-slate-600 font-sans font-medium">Margem Líquida:</span> <b class="${{getColorMrgLiq(s.mrg_liq)}} font-bold">${{formatPercent(s.mrg_liq)}}</b></div>
          </div>
        </div>

        <!-- Card 4: Auditoria de Recorrência (Trimestre vs 12M) -->
        <div class="glass-card rounded-xl p-4 flex flex-col gap-2 border border-slate-200">
          <div class="flex justify-between items-center border-b border-slate-200 pb-1.5">
            <span class="font-bold text-indigo-900 text-xs flex items-center gap-1.5 font-sans">
              <span><svg class="w-3.5 h-3.5 stroke-[1.75] inline-block text-indigo-700" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 3v18m-7-5l7-13 7 13M5 16h14M3 19h4m10 0h4"/></svg></span> Auditoria de Recorrência (${{s.tri_balanco ? s.tri_balanco.split(' ')[0] : 'Trimestre'}} vs 12M)
            </span>
            <span class="text-[10px] px-2 py-0.5 rounded-full font-bold font-mono ${{s.is_distorted ? 'bg-purple-100 text-purple-900 border border-purple-300 font-bold' : (s.details.lucro_liq_3m < 0 ? 'bg-rose-100 text-rose-900 border border-rose-300 font-bold' : 'bg-emerald-100 text-emerald-900 border border-emerald-300 font-bold')}}">
              ${{s.distortion_label}}
            </span>
          </div>
          <div class="space-y-1 text-[11px] font-mono">
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Lucro 3M (${{s.tri_balanco ? s.tri_balanco.split(' ')[0] : '3M'}}):</span> <b class="${{s.details.lucro_liq_3m < 0 ? 'text-rose-700 font-bold' : 'text-slate-900 font-bold'}}">${{formatBillions(s.details.lucro_liq_3m)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">Lucro 12M (LTM):</span> <b class="${{s.details.lucro_liq_12m < 0 ? 'text-rose-700 font-bold' : 'text-slate-900 font-bold'}}">${{formatBillions(s.details.lucro_liq_12m)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">P/L LTM Histórico:</span> <b class="${{getColorPl(s.pl)}} font-semibold">${{formatMultiple(s.pl)}}</b></div>
            <div class="flex justify-between py-0.5 border-b border-slate-200/60"><span class="text-slate-600 font-sans font-medium">P/L Run-Rate (${{s.tri_balanco ? s.tri_balanco.split(' ')[0] : 'Run-Rate'}}):</span> <b class="${{getColorPl(s.pl_run_rate)}} font-semibold">${{s.pl_run_rate ? formatMultiple(s.pl_run_rate) : 'Prej/ND'}}</b></div>
            <div class="text-[10px] text-slate-600 font-sans pt-1 leading-relaxed font-medium">
              ${{s.is_distorted ? '⚠️ <b>Aviso Contábil:</b> Divergência relevante entre o lucro recente e os últimos 12 meses. O múltiplo LTM pode carregar efeito de one-off não recorrente.' : '💎 <b>Consistência Contábil:</b> O ritmo de lucro do ' + (s.tri_balanco ? s.tri_balanco.split(' ')[0] : 'trimestre recente') + ' anualizado acompanha o histórico de 12 meses sem distorções anormais de ciclo.'}}
            </div>
          </div>
        </div>
      `;

      // Síntese Fundamentalista
      const diagTitleColor = (s.entry_color === '#10E79D' || s.entry_color === '#10B981') ? '#047857' : (s.entry_color === '#0284C7' ? '#0369A1' : ((s.entry_color === '#FBBF24' || s.entry_color === '#F59E0B') ? '#B45309' : ((s.entry_color === '#F43F5E' || s.entry_color === '#EF4444') ? '#BE123C' : '#1E293B')));
      document.getElementById('sinteseStatusBanner').innerHTML = `
        <div class="p-3.5 rounded-xl border text-xs backdrop-blur-md" style="background-color: ${{s.entry_color}}14; border-color: ${{s.entry_color}}44;">
          <div class="font-bold font-mono text-sm" style="color: ${{diagTitleColor}};">${{s.entry_status}}</div>
          <div class="text-slate-700 text-xs mt-1 font-sans leading-relaxed">${{s.rationale}}</div>
        </div>
      `;

      let flagsHtml = '';
      if (s.is_commodity_peak) flagsHtml += '<span class="px-2.5 py-1 text-[10px] font-semibold bg-slate-100 text-slate-800 border border-slate-300 font-bold rounded-full">⚠️ Pico de Ciclo Commodities</span>';
      if (s.is_debt_vulnerable) flagsHtml += '<span class="px-2.5 py-1 text-[10px] font-semibold bg-rose-100 text-rose-900 border border-rose-300 font-bold rounded-full">⚠️ Vulnerabilidade a Juros</span>';
      if (!s.is_latest_balanco) flagsHtml += '<span class="px-2.5 py-1 text-[10px] font-semibold bg-slate-100 text-slate-800 border border-slate-300 font-bold rounded-full">⚠️ Balanço Defasado</span>';
      if (s.is_distorted) flagsHtml += `<span class="px-2.5 py-1 text-[10px] font-semibold bg-purple-100 text-purple-900 border border-purple-300 font-bold rounded-full">⚠️ Distorção Trimestral (${{s.distortion_tag}})</span>`;
      if (s.payout_implicito && s.payout_implicito > 100) flagsHtml += '<span class="px-2.5 py-1 text-[10px] font-semibold bg-rose-100 text-rose-900 border border-rose-300 font-bold rounded-full">⚠️ Payout Insustentável</span>';
      else if (s.payout_implicito && s.payout_implicito >= 40 && s.payout_implicito <= 85) flagsHtml += '<span class="px-2.5 py-1 text-[10px] font-semibold bg-emerald-100 text-emerald-900 border border-emerald-300 font-bold rounded-full">💎 Proventos Disciplinados</span>';
      document.getElementById('sinteseFlagsContainer').innerHTML = flagsHtml;

      // Checklist de Rigor Fundamentalista (Auditoria 100% Fundamentus & CVM)
      const capIntVal = s.capital_intensity !== null ? s.capital_intensity : null;
      const isAcidPass = s.is_financial ? (s.roe && s.roe >= 0.15) : (capIntVal !== null && capIntVal >= 0.75);
      const acidDisplay = s.is_financial ? ('ROE ' + formatNumberBR(s.roe * 100, 1, '%')) : (capIntVal !== null ? formatNumberBR(capIntVal * 100, 1, '%') : 'N/D');

      const dlVal = s.details ? s.details.divida_liquida : null;
      const isSolvencyPass = s.is_financial || (dlVal !== null && dlVal <= 0) || (s.div_liq_ebitda !== null && s.div_liq_ebitda <= 1.0);
      const solvencyDisplay = s.is_financial ? 'Regulação Bacen' : (dlVal !== null && dlVal <= 0 ? 'Caixa Líquido' : (s.div_liq_ebitda !== null ? (formatNumberBR(s.div_liq_ebitda, 1, 'x') + ' EBITDA') : 'N/D'));

      const tipoStr = (s.details && s.details.tipo) ? s.details.tipo : 'N/D';
      const isGovPass = tipoStr.toUpperCase().includes('ON');

      const rawCres = (s.details && s.details.raw_indicators && s.details.raw_indicators['Cres. Rec (5a)']) || 'N/D';
      let numCres = 0;
      try {{ numCres = parseFloat(rawCres.replace('%','').replace('.','').replace(',','.')); }} catch(e){{}}
      const isGrowthPass = !isNaN(numCres) && numCres >= 20.0;

      const isCleanEarnings = !s.is_distorted;
      const isSafeCycle = !s.is_commodity_peak;

      let checklistHtml = `
        <div class="glass-card border border-amber-300 bg-amber-50/30 rounded-xl p-3 text-xs font-mono mb-2">
          <div class="flex items-center justify-between border-b border-amber-200 pb-1.5 mb-2">
            <span class="font-bold text-amber-950 uppercase tracking-wider flex items-center gap-1.5">
              <span>🛡️</span> CHECKLIST DE RIGOR FUNDAMENTALISTA (BASE AUDITADA CVM)
            </span>
            <span class="text-[10px] px-2 py-0.5 rounded-full font-bold ${{isAcidPass && isSolvencyPass && isCleanEarnings && isSafeCycle ? 'bg-emerald-100 text-emerald-900 border border-emerald-300' : 'bg-slate-100 text-slate-800 border border-slate-300'}}">
              ${{isAcidPass && isSolvencyPass && isCleanEarnings && isSafeCycle ? '💎 APROVADA NO FILTRO' : 'AUDITORIA COMPLETA'}}
            </span>
          </div>
          <div class="grid grid-cols-2 sm:grid-cols-3 gap-2 text-[11px]">
            <div class="p-2 rounded-lg bg-white border border-slate-200 shadow-2xs">
              <div class="text-[10px] text-slate-700 font-bold">1. Munger Acid Test</div>
              <div class="font-bold ${{isAcidPass ? 'text-emerald-800' : 'text-amber-800'}} flex items-center justify-between">
                <span>${{acidDisplay}}</span>
                <span>${{isAcidPass ? '✅' : '⚠️'}}</span>
              </div>
              <div class="text-[9px] text-slate-500 font-sans">${{isAcidPass ? 'EBITDA vira EBIT' : 'Capex/Deprec. alto'}}</div>
            </div>

            <div class="p-2 rounded-lg bg-white border border-slate-200 shadow-2xs">
              <div class="text-[10px] text-slate-700 font-bold">2. Solvência Anti-Selic</div>
              <div class="font-bold ${{isSolvencyPass ? 'text-emerald-800' : 'text-rose-700'}} flex items-center justify-between">
                <span>${{solvencyDisplay}}</span>
                <span>${{isSolvencyPass ? '✅' : '⚠️'}}</span>
              </div>
              <div class="text-[9px] text-slate-500 font-sans">${{isSolvencyPass ? 'Dívida blindada' : 'Alavancagem alta'}}</div>
            </div>

            <div class="p-2 rounded-lg bg-white border border-slate-200 shadow-2xs">
              <div class="text-[10px] text-slate-700 font-bold">3. Governança Tag Along</div>
              <div class="font-bold ${{isGovPass ? 'text-emerald-800' : 'text-amber-800'}} flex items-center justify-between">
                <span>${{tipoStr}}</span>
                <span>${{isGovPass ? '✅' : 'ℹ️'}}</span>
              </div>
              <div class="text-[9px] text-slate-500 font-sans">${{isGovPass ? '100% Tag Along (ON)' : 'PN/UNT (Verificar)'}}</div>
            </div>

            <div class="p-2 rounded-lg bg-white border border-slate-200 shadow-2xs">
              <div class="text-[10px] text-slate-700 font-bold">4. Crescimento 5 Anos</div>
              <div class="font-bold ${{isGrowthPass ? 'text-emerald-800' : 'text-slate-700'}} flex items-center justify-between">
                <span>${{rawCres}}</span>
                <span>${{isGrowthPass ? '✅' : 'ℹ️'}}</span>
              </div>
              <div class="text-[9px] text-slate-500 font-sans">${{isGrowthPass ? 'Crescimento real' : 'Abaixo da inflação'}}</div>
            </div>

            <div class="p-2 rounded-lg bg-white border border-slate-200 shadow-2xs">
              <div class="text-[10px] text-slate-700 font-bold">5. Recorrência (${{s.tri_balanco ? s.tri_balanco.split(' ')[0] : 'Tri'}})</div>
              <div class="font-bold ${{isCleanEarnings ? 'text-emerald-800' : 'text-purple-800'}} flex items-center justify-between">
                <span>${{isCleanEarnings ? 'Lucro Limpo' : 'Distorção'}}</span>
                <span>${{isCleanEarnings ? '✅' : '⚠️'}}</span>
              </div>
              <div class="text-[9px] text-slate-500 font-sans">${{isCleanEarnings ? 'Sem one-offs' : s.distortion_tag}}</div>
            </div>

            <div class="p-2 rounded-lg bg-white border border-slate-200 shadow-2xs">
              <div class="text-[10px] text-slate-700 font-bold">6. Ciclo Commodities</div>
              <div class="font-bold ${{isSafeCycle ? 'text-emerald-800' : 'text-amber-800'}} flex items-center justify-between">
                <span>${{isSafeCycle ? 'Ciclo Seguro' : 'Pico de Ciclo'}}</span>
                <span>${{isSafeCycle ? '✅' : '⚠️'}}</span>
              </div>
              <div class="text-[9px] text-slate-500 font-sans">${{isSafeCycle ? 'Fora de risco agudo' : 'Desaceleração Trimestral'}}</div>
            </div>
          </div>
        </div>
      `;

      let bulletsHtml = '';
      s.cfa_bullets.forEach(b => {{
        bulletsHtml += `
          <div class="glass-card border border-slate-200 bg-white rounded-xl p-3 text-xs shadow-2xs">
            <div class="text-[11px] font-bold uppercase tracking-wider text-slate-800 mb-1 flex items-center gap-1.5">
              <span>${{b.icon}}</span> <span>${{b.title}}</span>
            </div>
            <div class="text-slate-700 leading-relaxed font-sans text-xs">${{b.content}}</div>
          </div>
        `;
      }});
      document.getElementById('sinteseBulletsList').innerHTML = checklistHtml + bulletsHtml;

      // Renderizar aba Histórico & Consistência 5 Anos
      renderHistoryTab(s);
    }}

    function renderHistoryTab(s) {{
      const container = document.getElementById('dview-history');
      if (!container) return;

      const h = s.historical_5y;
      if (!h || !h.years) {{
        container.innerHTML = `<div class="p-6 text-center text-slate-400 font-mono">Dados históricos indisponíveis para este ativo.</div>`;
        return;
      }}

      // 1. Badges Mungerianos de Consistência
      const cagrRecColor = h.cagr_receita_pct >= 10.0 ? 'text-emerald-900 bg-emerald-100 border-emerald-300' : (h.cagr_receita_pct >= 0 ? 'text-sky-900 bg-sky-100 border-sky-300' : 'text-rose-900 bg-rose-100 border-rose-300');
      const cagrLucColor = h.cagr_lucro_pct >= 10.0 ? 'text-emerald-900 bg-emerald-100 border-emerald-300' : (h.cagr_lucro_pct >= 0 ? 'text-amber-900 bg-amber-100 border-amber-300' : 'text-rose-900 bg-rose-100 border-rose-300');
      const cagrPlVal = (h.cagr_patrimonio_pct !== null && h.cagr_patrimonio_pct !== undefined) ? h.cagr_patrimonio_pct : 0;
      const cagrPlColor = cagrPlVal >= 8.0 ? 'text-emerald-900 bg-emerald-100 border-emerald-300' : (cagrPlVal >= 0 ? 'text-indigo-900 bg-indigo-100 border-indigo-300' : 'text-rose-900 bg-rose-100 border-rose-300');
      const anosLucColor = h.is_all_profitable ? 'text-emerald-900 bg-emerald-100 border-emerald-300' : 'text-amber-900 bg-amber-100 border-amber-300';

      const badgesHtml = `
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
          <div class="glass-card rounded-xl p-3 border border-slate-200 flex flex-col justify-between">
            <div class="text-[10px] text-slate-700 uppercase font-bold font-mono flex items-center justify-between">
              <span>CAGR Receita (5A)</span>
              <span>📈</span>
            </div>
            <div class="mt-1 flex items-baseline justify-between gap-1">
              <span class="text-lg font-bold font-mono text-slate-900">${{h.cagr_receita_pct > 0 ? '+' : ''}}${{formatNumberBR(h.cagr_receita_pct, 1, '%')}}</span>
              <span class="text-[10px] px-2 py-0.5 rounded-full font-bold font-mono border ${{cagrRecColor}} whitespace-nowrap">
                ${{h.cagr_receita_pct >= 10 ? 'Forte Expansão' : (h.cagr_receita_pct >= 0 ? 'Crescimento Real' : 'Contração')}}
              </span>
            </div>
            <div class="text-[9px] text-slate-500 font-sans mt-0.5">Taxa anualizada 2022-2026</div>
          </div>

          <div class="glass-card rounded-xl p-3 border border-slate-200 flex flex-col justify-between">
            <div class="text-[10px] text-slate-700 uppercase font-bold font-mono flex items-center justify-between">
              <span>Consistência de Lucro</span>
              <span>🛡️</span>
            </div>
            <div class="mt-1 flex items-baseline justify-between gap-1">
              <span class="text-lg font-bold font-mono text-emerald-800">${{h.anos_com_lucro}}</span>
              <span class="text-[10px] px-2 py-0.5 rounded-full font-bold font-mono border ${{anosLucColor}} whitespace-nowrap">
                ${{h.is_all_profitable ? 'Lucro Ininterrupto' : 'Com Oscilações'}}
              </span>
            </div>
            <div class="text-[9px] text-slate-500 font-sans mt-0.5">Ausência de queima de capital</div>
          </div>

          <div class="glass-card rounded-xl p-3 border border-slate-200 flex flex-col justify-between">
            <div class="text-[10px] text-slate-700 uppercase font-bold font-mono flex items-center justify-between">
              <span>CAGR Lucro (5A)</span>
              <span>⚖️</span>
            </div>
            <div class="mt-1 flex items-baseline justify-between gap-1">
              <span class="text-lg font-bold font-mono text-slate-900">${{h.cagr_lucro_pct > 0 ? '+' : ''}}${{formatNumberBR(h.cagr_lucro_pct, 1, '%')}}</span>
              <span class="text-[10px] px-2 py-0.5 rounded-full font-bold font-mono border ${{cagrLucColor}} whitespace-nowrap">
                ${{h.estabilidade_margens}}
              </span>
            </div>
            <div class="text-[9px] text-slate-500 font-sans mt-0.5">Previsibilidade operacional</div>
          </div>

          <div class="glass-card rounded-xl p-3 border border-slate-200 flex flex-col justify-between">
            <div class="text-[10px] text-slate-700 uppercase font-bold font-mono flex items-center justify-between">
              <span>CAGR Patrimônio (5A)</span>
              <span>🏛️</span>
            </div>
            <div class="mt-1 flex items-baseline justify-between gap-1">
              <span class="text-lg font-bold font-mono text-slate-900">${{cagrPlVal > 0 ? '+' : ''}}${{formatNumberBR(cagrPlVal, 1, '%')}}</span>
              <span class="text-[10px] px-2 py-0.5 rounded-full font-bold font-mono border ${{cagrPlColor}} whitespace-nowrap">
                ${{cagrPlVal >= 8 ? 'Acúmulo Sólido' : (cagrPlVal >= 0 ? 'Alto Payout / Estável' : 'Erosão de PL')}}
              </span>
            </div>
            <div class="text-[9px] text-slate-500 font-sans mt-0.5">Evolução do Book Value</div>
          </div>
        </div>
      `;

      // 2. Gráfico 1: Área SVG - Evolução de Receita Líquida vs Lucro Líquido (5 Anos)
      const w1 = 540, h1 = 175;
      const padL = 48, padR = 25, padT = 25, padB = 28;
      const innerW1 = w1 - padL - padR;
      const innerH1 = h1 - padT - padB;

      const maxRev = Math.max(...h.receita, 1);
      const scaleX1 = (idx) => padL + (idx / 4) * innerW1;
      const scaleY1 = (val) => padT + innerH1 - (Math.max(0, val) / maxRev) * innerH1;

      // Pontos da Receita
      const revPts = h.receita.map((v, i) => [scaleX1(i), scaleY1(v)]);
      const revPath = revPts.map((p, i) => (i === 0 ? 'M' : 'L') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ');
      const revArea = revPath + ` L${{scaleX1(4).toFixed(1)}},${{(padT + innerH1).toFixed(1)}} L${{scaleX1(0).toFixed(1)}},${{(padT + innerH1).toFixed(1)}} Z`;

      // Pontos do Lucro
      const lucroPts = h.lucro_liquido.map((v, i) => [scaleX1(i), scaleY1(v)]);
      const lucroPath = lucroPts.map((p, i) => (i === 0 ? 'M' : 'L') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ');
      const lucroArea = lucroPath + ` L${{scaleX1(4).toFixed(1)}},${{(padT + innerH1).toFixed(1)}} L${{scaleX1(0).toFixed(1)}},${{(padT + innerH1).toFixed(1)}} Z`;

      // Labels anos
      const yearsLabelsHtml = h.years.map((y, i) => `
        <text x="${{scaleX1(i).toFixed(1)}}" y="${{h1 - 8}}" text-anchor="middle" fill="#94A3B8" font-size="10" font-family="JetBrains Mono" font-weight="600">${{y.replace(' (LTM)','*')}}</text>
      `).join('');

      // Círculos e Rótulos no Gráfico
      const revDotsHtml = revPts.map((p, i) => `
        <circle cx="${{p[0].toFixed(1)}}" cy="${{p[1].toFixed(1)}}" r="3.5" fill="#38BDF8" stroke="#080C14" stroke-width="1.5" />
        <text x="${{p[0].toFixed(1)}}" y="${{(p[1] - 8).toFixed(1)}}" text-anchor="middle" fill="#38BDF8" font-size="9" font-family="JetBrains Mono" font-weight="700">${{formatBillions(h.receita[i])}}</text>
      `).join('');

      const lucroDotsHtml = lucroPts.map((p, i) => `
        <circle cx="${{p[0].toFixed(1)}}" cy="${{p[1].toFixed(1)}}" r="3.5" fill="#10E79D" stroke="#080C14" stroke-width="1.5" />
        <text x="${{p[0].toFixed(1)}}" y="${{(p[1] + 13).toFixed(1)}}" text-anchor="middle" fill="#10E79D" font-size="9" font-family="JetBrains Mono" font-weight="700">${{formatBillions(h.lucro_liquido[i])}}</text>
      `).join('');

      const chart1Html = `
        <div class="glass-card rounded-xl p-4 border border-slate-200 flex flex-col gap-2">
          <div class="flex items-center justify-between border-b border-slate-200 pb-2">
            <div class="font-mono font-bold text-xs text-slate-900 flex items-center gap-1.5">
              <span>📊</span> EVOLUÇÃO 5 ANOS: RECEITA LÍQUIDA VS. LUCRO LÍQUIDO
            </div>
            <div class="flex items-center gap-3 text-[10px] font-mono">
              <span class="flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-full bg-[#38BDF8]"></span> <span class="text-slate-700 font-semibold">Receita</span></span>
              <span class="flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-full bg-[#10E79D]"></span> <span class="text-slate-700 font-semibold">Lucro Líquido</span></span>
            </div>
          </div>
          <div class="w-full overflow-x-auto">
            <svg viewBox="0 0 ${{w1}} ${{h1}}" class="w-full h-40 select-none">
              <defs>
                <linearGradient id="gradRev" x1="0%" y1="0%" x2="0%" y2="100%">
                  <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.25" />
                  <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.0" />
                </linearGradient>
                <linearGradient id="gradLucro" x1="0%" y1="0%" x2="0%" y2="100%">
                  <stop offset="0%" stop-color="#10E79D" stop-opacity="0.30" />
                  <stop offset="100%" stop-color="#10E79D" stop-opacity="0.0" />
                </linearGradient>
              </defs>
              <line x1="${{padL}}" y1="${{padT}}" x2="${{padL + innerW1}}" y2="${{padT}}" stroke="#E2E8F0" stroke-dasharray="3,3" />
              <line x1="${{padL}}" y1="${{padT + innerH1/2}}" x2="${{padL + innerW1}}" y2="${{padT + innerH1/2}}" stroke="#E2E8F0" stroke-dasharray="3,3" />
              <line x1="${{padL}}" y1="${{padT + innerH1}}" x2="${{padL + innerW1}}" y2="${{padT + innerH1}}" stroke="#CBD5E1" stroke-width="1.2" />

              <path d="${{revArea}}" fill="url(#gradRev)" />
              <path d="${{revPath}}" fill="none" stroke="#38BDF8" stroke-width="2" />
              ${{revDotsHtml}}

              <path d="${{lucroArea}}" fill="url(#gradLucro)" />
              <path d="${{lucroPath}}" fill="none" stroke="#10E79D" stroke-width="2.5" />
              ${{lucroDotsHtml}}

              ${{yearsLabelsHtml}}
            </svg>
          </div>
        </div>
      `;

      // 3. Grid de 2 Gráficos: ROIC Histórico e Dividend Yield Histórico
      const w2 = 250, h2 = 125;
      const padL2 = 30, padR2 = 15, padT2 = 20, padB2 = 24;
      const innerW2 = w2 - padL2 - padR2;
      const innerH2 = h2 - padT2 - padB2;

      // Gráfico ROIC
      const maxRoic = Math.max(...h.roic_roe, 0.25, 0.05);
      const scaleX2 = (idx) => padL2 + (idx / 4) * innerW2;
      const scaleYRoic = (val) => padT2 + innerH2 - (Math.max(0, val) / maxRoic) * innerH2;

      const roicPts = h.roic_roe.map((v, i) => [scaleX2(i), scaleYRoic(v)]);
      const roicPath = roicPts.map((p, i) => (i === 0 ? 'M' : 'L') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ');
      const roic15LineY = scaleYRoic(0.15);

      const roicDotsHtml = roicPts.map((p, i) => `
        <circle cx="${{p[0].toFixed(1)}}" cy="${{p[1].toFixed(1)}}" r="3" fill="#FBBF24" stroke="#080C14" stroke-width="1.5" />
        <text x="${{p[0].toFixed(1)}}" y="${{(p[1] - 6).toFixed(1)}}" text-anchor="middle" fill="#FBBF24" font-size="8.5" font-family="JetBrains Mono" font-weight="700">${{formatNumberBR(h.roic_roe[i] * 100, 1, '%')}}</text>
      `).join('');

      const yearsLabels2Html = h.years.map((y, i) => `
        <text x="${{scaleX2(i).toFixed(1)}}" y="${{h2 - 6}}" text-anchor="middle" fill="#64748B" font-size="8.5" font-family="JetBrains Mono">${{y.substring(2,4)}}</text>
      `).join('');

      // Gráfico Dividend Yield (Barras Verticais)
      const maxDy = Math.max(...h.div_yield, 0.10, 0.02);
      const barW = (innerW2 / 5) * 0.55;
      const dyBarsHtml = h.div_yield.map((dy, i) => {{
        const barH = (dy / maxDy) * innerH2;
        const x = scaleX2(i) - barW / 2;
        const y = padT2 + innerH2 - barH;
        const col = dy >= 0.06 ? '#10E79D' : (dy > 0 ? '#38BDF8' : '#64748B');
        return `
          <rect x="${{x.toFixed(1)}}" y="${{y.toFixed(1)}}" width="${{barW.toFixed(1)}}" height="${{barH.toFixed(1)}}" rx="2" fill="${{col}}" fill-opacity="0.85" />
          <text x="${{scaleX2(i).toFixed(1)}}" y="${{(y - 4).toFixed(1)}}" text-anchor="middle" fill="${{col}}" font-size="8.5" font-family="JetBrains Mono" font-weight="700">${{formatNumberBR(dy * 100, 1, '%')}}</text>
        `;
      }}).join('');

      const chart2Html = `
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div class="glass-card rounded-xl p-3.5 border border-slate-200 flex flex-col justify-between">
            <div class="flex items-center justify-between border-b border-slate-200 pb-1.5 mb-1">
              <span class="font-mono font-bold text-xs text-amber-900 flex items-center gap-1">
                <span>🎯</span> Retorno s/ Capital (ROIC/ROE)
              </span>
              <span class="text-[9px] font-mono text-amber-800 font-semibold">Tier 1 &ge; 15%</span>
            </div>
            <svg viewBox="0 0 ${{w2}} ${{h2}}" class="w-full h-28 select-none">
              <line x1="${{padL2}}" y1="${{roic15LineY.toFixed(1)}}" x2="${{padL2 + innerW2}}" y2="${{roic15LineY.toFixed(1)}}" stroke="#38BDF8" stroke-dasharray="2,2" opacity="0.6" />
              <text x="${{padL2 - 4}}" y="${{(roic15LineY + 3).toFixed(1)}}" text-anchor="end" fill="#38BDF8" font-size="8" font-family="JetBrains Mono">15%</text>
              <path d="${{roicPath}}" fill="none" stroke="#FBBF24" stroke-width="2" />
              ${{roicDotsHtml}}
              ${{yearsLabels2Html}}
            </svg>
          </div>

          <div class="glass-card rounded-xl p-3.5 border border-slate-200 flex flex-col justify-between">
            <div class="flex items-center justify-between border-b border-slate-200 pb-1.5 mb-1">
              <span class="font-mono font-bold text-xs text-emerald-900 flex items-center gap-1">
                <span>💰</span> Histórico Dividend Yield
              </span>
              <span class="text-[9px] font-mono text-emerald-800 font-semibold">Meta &ge; 6%</span>
            </div>
            <svg viewBox="0 0 ${{w2}} ${{h2}}" class="w-full h-28 select-none">
              <line x1="${{padL2}}" y1="${{padT2 + innerH2}}" x2="${{padL2 + innerW2}}" y2="${{padT2 + innerH2}}" stroke="#CBD5E1" stroke-width="1.2" />
              ${{dyBarsHtml}}
              ${{yearsLabels2Html}}
            </svg>
          </div>
        </div>
      `;

      // 4. Tabela Resumo Anual (2022 a 2026 LTM)
      const tableRowsHtml = `
        <div class="glass-card rounded-xl p-3 border border-slate-200 overflow-hidden">
          <div class="text-[11px] font-mono font-bold uppercase tracking-wider text-slate-800 mb-2 flex items-center gap-1.5">
            <span>📋</span> DEMONSTRAÇÃO COMPARATIVA QUINQUENAL (2022 - 2026)
          </div>
          <div class="overflow-x-auto">
            <table class="w-full text-left font-mono text-[11px] whitespace-nowrap">
              <thead class="border-b border-slate-200 bg-slate-100 text-slate-800 text-[10px] uppercase font-bold">
                <tr>
                  <th class="py-1.5 px-2">Métrica Contábil</th>
                  ${{h.years.map(y => `<th class="py-1.5 px-2 text-right">${{y}}</th>`).join('')}}
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-100">
                <tr>
                  <td class="py-1.5 px-2 font-sans font-semibold text-slate-800">Receita Líquida</td>
                  ${{h.receita.map(r => `<td class="py-1.5 px-2 text-right text-slate-900 font-bold">${{formatBillions(r)}}</td>`).join('')}}
                </tr>
                <tr>
                  <td class="py-1.5 px-2 font-sans font-semibold text-slate-800">Lucro Líquido</td>
                  ${{h.lucro_liquido.map(l => `<td class="py-1.5 px-2 text-right font-bold ${{l > 0 ? 'text-emerald-800' : 'text-rose-700'}}">${{formatBillions(l)}}</td>`).join('')}}
                </tr>
                ${{h.patrimonio_liquido ? `
                <tr class="bg-indigo-50/30">
                  <td class="py-1.5 px-2 font-sans font-semibold text-indigo-950">Patrimônio Líquido</td>
                  ${{h.patrimonio_liquido.map(pl => `<td class="py-1.5 px-2 text-right font-bold ${{pl > 0 ? 'text-indigo-900' : 'text-rose-700'}}">${{formatBillions(pl)}}</td>`).join('')}}
                </tr>` : ''}}
                ${{h.pl_historico ? `
                <tr class="bg-sky-50/40">
                  <td class="py-1.5 px-2 font-sans font-semibold text-sky-950">Múltiplo P/L <span class="text-[9px] font-mono text-slate-500 font-normal">(Preço/Lucro)</span></td>
                  ${{h.pl_historico.map(pe => {{
                    if (pe === null || pe === undefined || Number(pe) <= 0) {{
                      return `<td class="py-1.5 px-2 text-right font-bold text-rose-700">Prej.</td>`;
                    }}
                    const peNum = Number(pe);
                    const peCls = (peNum <= 10.5 && s.quality_score >= 60) ? 'text-emerald-700 font-bold' : (peNum <= 16.0 ? 'text-sky-900 font-bold' : 'text-amber-700 font-semibold');
                    return `<td class="py-1.5 px-2 text-right ${{peCls}}">${{peNum > 65 ? '>65x' : formatNumberBR(peNum, 1, 'x')}}</td>`;
                  }}).join('')}}
                </tr>` : ''}}
                <tr>
                  <td class="py-1.5 px-2 font-sans font-semibold text-slate-800">Margem Líquida</td>
                  ${{h.lucro_liquido.map((l, i) => {{
                    const mrg = h.receita[i] > 0 ? (l / h.receita[i]) : 0;
                    return `<td class="py-1.5 px-2 text-right ${{getColorMrgLiq(mrg)}}">${{formatPercent(mrg)}}</td>`;
                  }}).join('')}}
                </tr>
                <tr>
                  <td class="py-1.5 px-2 font-sans font-semibold text-slate-800">ROIC / ROE</td>
                  ${{h.roic_roe.map(r => `<td class="py-1.5 px-2 text-right font-semibold ${{getColorRoe(r)}}">${{formatPercent(r)}}</td>`).join('')}}
                </tr>
                <tr>
                  <td class="py-1.5 px-2 font-sans font-semibold text-slate-800">Dividend Yield</td>
                  ${{h.div_yield.map(dy => `<td class="py-1.5 px-2 text-right font-semibold ${{getColorDy(dy)}}">${{formatPercent(dy)}}</td>`).join('')}}
                </tr>
                ${{h.score_history ? `
                <tr class="bg-emerald-50/40 border-t border-emerald-200/70">
                  <td class="py-1.5 px-2 font-sans font-bold text-emerald-950">Moat Quality Score</td>
                  ${{h.score_history.map(sc => `<td class="py-1.5 px-2 text-right font-bold ${{sc >= 80 ? 'text-emerald-800' : (sc >= 65 ? 'text-teal-700' : (sc >= 50 ? 'text-amber-700' : 'text-rose-700'))}}">${{formatNumberBR(sc, 1, '')}} <span class="text-[9px] text-slate-400 font-normal">/100</span></td>`).join('')}}
                </tr>` : ''}}
              </tbody>
            </table>
          </div>
        </div>
      `;

      container.innerHTML = badgesHtml + chart1Html + chart2Html + tableRowsHtml;
    }}

    function renderPolarRadar(s) {{
      const svg = document.getElementById('radarSvg');
      if (!svg) return;

      // 1. Cálculo Auditado dos 5 Pilares Munger (0 a 100)
      // Pilar 1: Valuation & Preço (Spread vs NTN-B, P/L, P/VP)
      let valScore = 50;
      if (s.ey_spread !== null && s.ey_spread !== undefined) {{
        valScore = Math.max(15, Math.min(100, Math.round(50 + s.ey_spread * 7.5)));
      }}
      if (s.pl && s.pl > 0 && s.pl < 8.0) valScore = Math.min(100, valScore + 10);
      if (s.pl && s.pl > 25.0) valScore = Math.max(15, valScore - 15);

      // Pilar 2: Rentabilidade & Fosso Moat (ROIC, ROE, Margem Líquida)
      const rentScore = Math.max(10, Math.min(100, Math.round(s.pilar_rentabilidade || 50)));

      // Pilar 3: Dividendos & Proventos (DY, Payout sustentável)
      let divScore = 30;
      const dy = s.div_yield || 0;
      const pay = s.payout_implicito !== null && s.payout_implicito !== undefined ? s.payout_implicito : null;
      if (dy >= 0.09) divScore = 90;
      else if (dy >= 0.06) divScore = 80;
      else if (dy >= 0.03) divScore = 60;
      else if (dy > 0) divScore = 40;
      else divScore = 20;

      if (pay !== null) {{
        if (pay >= 35 && pay <= 85) divScore = Math.min(100, divScore + 10);
        else if (pay > 100) divScore = Math.max(15, divScore - 25);
      }}

      // Pilar 4: Saúde Financeira & Solvência (Dívida, Caixa Líquido, Basileia)
      const solScore = Math.max(10, Math.min(100, Math.round(s.pilar_solidez || 50)));

      // Pilar 5: Consistência & Recorrência 2T26 (Sem distorções, Acid Test)
      let consScore = Math.round(s.pilar_consistencia || 65);
      if (!s.is_distorted) consScore = Math.min(100, consScore + 10);
      else consScore = Math.max(20, consScore - 20);
      if (s.capital_intensity !== null && s.capital_intensity >= 0.75) consScore = Math.min(100, consScore + 5);
      consScore = Math.max(10, Math.min(100, consScore));

      const scores = [valScore, rentScore, divScore, solScore, consScore];
      const maxR = 90;

      // Função de coordenadas do pentágono (5 vértices: -90, -18, 54, 126, 198 graus)
      const pt = (idx, score) => {{
        const angleDeg = -90 + idx * 72;
        const rad = angleDeg * (Math.PI / 180);
        const r = (score / 100) * maxR;
        return [r * Math.cos(rad), r * Math.sin(rad)];
      }};

      // Níveis concêntricos de referência (25, 50, 75, 100)
      const ringLevels = [25, 50, 75, 100];
      let ringsHtml = ringLevels.map(lvl => {{
        const pts = [0, 1, 2, 3, 4].map(i => pt(i, lvl).map(v => v.toFixed(1)).join(',')).join(' ');
        const isOuter = lvl === 100;
        return `<polygon points="${{pts}}" fill="none" stroke="${{isOuter ? '#CBD5E1' : '#E2E8F0'}}" stroke-width="${{isOuter ? 1.5 : 0.8}}" />`;
      }}).join('');

      // Benchmark Tier 1 (80 pts tracejado)
      const benchPts = [0, 1, 2, 3, 4].map(i => pt(i, 80).map(v => v.toFixed(1)).join(',')).join(' ');
      const benchmarkHtml = `<polygon points="${{benchPts}}" fill="none" stroke="#38BDF8" stroke-width="1.5" stroke-dasharray="3,3" opacity="0.65" />`;

      // Linhas radiais do centro até cada ponta
      const radialsHtml = [0, 1, 2, 3, 4].map(i => {{
        const [x, y] = pt(i, 100);
        return `<line x1="0" y1="0" x2="${{x.toFixed(1)}}" y2="${{y.toFixed(1)}}" stroke="#E2E8F0" stroke-width="1" />`;
      }}).join('');

      // Helper de Cores e Status dos Pilares
      function getPillarInfo(score) {{
        if (score >= 70) {{
          return {{
            hex: '#059669',
            color: 'text-emerald-950',
            border: 'border-emerald-300 bg-emerald-50/90',
            badge: 'bg-emerald-100 text-emerald-950 border-emerald-300',
            status: 'Forte'
          }};
        }} else if (score >= 50) {{
          return {{
            hex: '#D97706',
            color: 'text-amber-950',
            border: 'border-amber-300 bg-amber-50/90',
            badge: 'bg-amber-100 text-amber-950 border-amber-300',
            status: 'Neutro'
          }};
        }} else {{
          return {{
            hex: '#DC2626',
            color: 'text-rose-950',
            border: 'border-rose-300 bg-rose-50/90',
            badge: 'bg-rose-100 text-rose-950 border-rose-300',
            status: 'Atenção'
          }};
        }}
      }}

      // Polígono da Empresa
      const companyPts = scores.map((sc, i) => pt(i, sc).map(v => v.toFixed(1)).join(',')).join(' ');
      const companyPointsHtml = scores.map((sc, i) => {{
        const [x, y] = pt(i, sc);
        const info = getPillarInfo(sc);
        return `<circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="4.5" fill="${{info.hex}}" stroke="#FFFFFF" stroke-width="1.8" />`;
      }}).join('');

      // Rótulos dos 5 Pilares no SVG
      const labels = [
        {{ name: 'Valuation', val: valScore, offX: 0, offY: -12, anchor: 'middle' }},
        {{ name: 'Rentabilidade', val: rentScore, offX: 12, offY: -2, anchor: 'start' }},
        {{ name: 'Dividendos', val: divScore, offX: 10, offY: 14, anchor: 'start' }},
        {{ name: 'Saúde Fin.', val: solScore, offX: -10, offY: 14, anchor: 'end' }},
        {{ name: 'Consistência', val: consScore, offX: -12, offY: -2, anchor: 'end' }}
      ];

      const labelsHtml = labels.map((l, i) => {{
        const [x, y] = pt(i, 100);
        const info = getPillarInfo(l.val);
        return `
          <text x="${{(x + l.offX).toFixed(1)}}" y="${{(y + l.offY).toFixed(1)}}" text-anchor="${{l.anchor}}" fill="#334155" font-size="9.5" font-family="Inter" font-weight="700">
            ${{l.name}} <tspan fill="${{info.hex}}" font-family="JetBrains Mono" font-weight="bold">(${{l.val}})</tspan>
          </text>
        `;
      }}).join('');

      svg.innerHTML = `
        <defs>
          <radialGradient id="radarGrad" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="#10B981" stop-opacity="0.35" />
            <stop offset="100%" stop-color="#059669" stop-opacity="0.10" />
          </radialGradient>
        </defs>

        <!-- Anéis Concêntricos -->
        ${{ringsHtml}}

        <!-- Linhas Radiais -->
        ${{radialsHtml}}

        <!-- Benchmark Tier 1 (80 pts) -->
        ${{benchmarkHtml}}

        <!-- Polígono da Empresa -->
        <polygon points="${{companyPts}}" fill="url(#radarGrad)" stroke="#059669" stroke-width="2.5" stroke-linejoin="round" />
        ${{companyPointsHtml}}

        <!-- Rótulos Externos -->
        ${{labelsHtml}}
      `;

      // 2. Renderizar 5 Mini-Cards dos Pilares logo abaixo do SVG
      const pillarsGrid = document.getElementById('radarPillarsGrid');
      if (pillarsGrid) {{
        const pillarCards = [
          {{ label: 'Valuation', score: valScore, desc: s.ey_spread !== null ? (s.ey_spread > 0 ? '+' : '') + formatNumberBR(s.ey_spread, 1, '% Real') : 'P/L ' + formatMultiple(s.pl), ...getPillarInfo(valScore) }},
          {{ label: 'Rentabilidade', score: rentScore, desc: formatPercent(s.roic || s.roe), ...getPillarInfo(rentScore) }},
          {{ label: 'Dividendos', score: divScore, desc: formatPercent(s.div_yield), ...getPillarInfo(divScore) }},
          {{ label: 'Saúde Fin.', score: solScore, desc: s.is_financial ? 'Basileia Ok' : (s.div_liq_ebitda !== null ? (s.div_liq_ebitda < 0 ? 'Caixa Líq.' : formatNumberBR(s.div_liq_ebitda, 1, 'x')) : 'N/D'), ...getPillarInfo(solScore) }},
          {{ label: 'Consistência', score: consScore, desc: s.is_distorted ? 'Distorção' : 'Lucro ' + (s.tri_balanco ? s.tri_balanco.split(' ')[0] : 'Tri') + ' Ok', ...getPillarInfo(consScore) }}
        ];

        pillarsGrid.innerHTML = pillarCards.map(c => `
          <div class="border ${{c.border}} rounded-xl p-2.5 flex flex-col items-center justify-between text-center shadow-2xs transition">
            <div class="text-[9.5px] text-slate-600 font-sans uppercase font-semibold truncate w-full">${{c.label}}</div>
            <div class="text-sm font-mono font-extrabold ${{c.color}} my-0.5">${{c.score}}</div>
            <span class="text-[8.5px] font-mono px-1.5 py-0.2 rounded-full font-bold ${{c.badge}}">${{c.status}}</span>
          </div>
        `).join('');
      }}
    }}

    function showToast(message, type = 'info') {{
      const toast = document.getElementById('statusToast');
      const content = document.getElementById('statusToastContent');
      
      let bg = 'bg-blue-950/80 border-blue-800 text-blue-300';
      if (type === 'success') bg = 'bg-emerald-50 border border-emerald-300 text-emerald-900 shadow-lg';
      if (type === 'error') bg = 'bg-rose-50 border border-rose-300 text-rose-900 shadow-lg';

      toast.className = `mb-4 p-3 rounded-xl border text-xs font-mono flex items-center justify-between transition-all ${{bg}}`;
      content.innerHTML = message;
      toast.classList.remove('hidden');
    }}

    function hideToast() {{
      document.getElementById('statusToast').classList.add('hidden');
    }}

    // MOTOR DE ATUALIZAÇÃO VIA BACKEND / API
    async function triggerDataRefresh() {{
      if (isRefreshing) return;

      // Se aberto diretamente via arquivo local (file://), redireciona suavemente para o servidor local
      if (window.location.protocol === 'file:') {{
        showToast('🔄 <b>Redirecionando para o Servidor Local</b>: Conectando a <code>http://localhost:8050</code> para atualização ao vivo...', 'info');
        setTimeout(() => {{
          window.location.href = 'http://localhost:8050/index.html?auto_refresh=1';
        }}, 500);
        return;
      }}

      isRefreshing = true;

      const btn = document.getElementById('btn-refresh-data');
      const icon = document.getElementById('btn-refresh-icon');
      const text = document.getElementById('btn-refresh-text');

      icon.classList.add('spin-active');
      text.innerText = 'Atualizando Fundamentus...';
      btn.classList.add('opacity-75', 'pointer-events-none');

      showToast('🔄 <b>Conectando ao Fundamentus</b>: Coletando cotações e balanços patrimoniais ao vivo...', 'info');

      try {{
        const targetUrl = '/api/refresh';

        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 20000);

        const res = await fetch(targetUrl, {{ method: 'POST', signal: controller.signal }});
        clearTimeout(timeoutId);

        if (!res.ok) {{
          const errPayload = await res.json().catch(() => ({{}}));
          throw new Error(errPayload.error || ('HTTP ' + res.status));
        }}

        const data = await res.json();

        if (data && data.stocks) {{
          APP_DATA = data;
          updateHeaderInfo();
          render();
          showToast(`✅ <b>Sucesso!</b> Base do Fundamentus atualizada às ${{data.audit_timestamp}}. ${{data.stocks.length}} ativos auditados.`, 'success');
        }} else {{
          throw new Error('Formato de resposta inválido');
        }}
      }} catch (err) {{
        console.warn('Falha na atualização:', err);
        showToast(`⚠️ <b>Servidor Local Offline</b>: Para atualizar os dados, inicie o servidor executando <code>python server.py</code> ou dê duplo clique em <code>iniciar_terminal.bat</code> e acesse <b>http://localhost:8050/index.html</b>.`, 'error');
      }} finally {{
        isRefreshing = false;
        icon.classList.remove('spin-active');
        text.innerText = 'Atualizar Dados';
        btn.classList.remove('opacity-75', 'pointer-events-none');
      }}
    }}

    function resetData() {{
      activeFilters.clear();
      currentFilter = 'ALL';
      currentSector = 'ALL';
      searchQuery = '';
      const inp = document.getElementById('searchInput');
      if (inp) inp.value = '';
      updateFilterButtonsVisualState();
      updateSectorDropdown();
      resetMatrixZoom();
      selectTicker(APP_DATA.stocks[0].ticker);
      switchWorkspace('home');
      renderActiveFilterChips();
      render();
      hideToast();
    }}

    function render() {{
      updateFilterCounts();
      renderHomePage();
      renderPortfolios();
      renderMatrix();
      renderTable();
      renderDiagnosis();
    }}

    // =========================================================================
    // DICIONÁRIO DE TOOLTIPS DIDÁTICOS (BALÕEZINHOS EXPLICATIVOS MUNGER)
    // =========================================================================
    const METRIC_TOOLTIPS = {{
      quality_score: {{
        title: '🏆 Moat & Quality Score Munger (0 a 100)',
        desc: 'Avalia a força e largura do fosso competitivo econômico. Combina rentabilidade sobre capital (ROIC/ROE 40%), solidez patrimonial anti-crise (35%) e consistência histórica de lucros (25%).',
        foot: 'Tier 1 (≥ 80) = Wide Moat • Tier 2 (≥ 65) = Narrow Moat'
      }},
      ey_spread: {{
        title: '📈 Spread Real vs NTN-B Soberana (IPCA+ 6,5% a.a.)',
        desc: 'Compara o rendimento em lucros da ação (Earnings Yield = Lucro/Preço) contra a taxa livre de risco do Tesouro IPCA+ 2035. Indica o prêmio de risco real para ser sócio da empresa.',
        foot: 'Spread > 0% = Ação compensa o risco soberano do Brasil'
      }},
      pl_ltm: {{
        title: '📊 P/L Histórico (Preço sobre Lucro 12M)',
        desc: 'Número de anos necessários para reaver o capital investido se a empresa mantiver o lucro líquido médio dos últimos 4 trimestres reportados.',
        foot: 'P/L baixo + ROIC alto = Combinação clássica de Charlie Munger'
      }},
      pl_run_rate: {{
        title: '⏱️ P/L Run-Rate (Ritmo Anualizado do Trimestre Recente)',
        desc: 'Anualização do último trimestre reportado (4x lucro trimestral). Identifica aceleração ou desaceleração recente em tempo real antes do mercado.',
        foot: 'Antecipa viradas de ciclo antes do mercado geral • Atenção à sazonalidade'
      }},
      graham: {{
        title: '📐 Valor Intrínseco de Benjamin Graham (V.I.)',
        desc: 'Fórmula clássica de Benjamin Graham: V = √(22,5 × LPA × VPA). Estipula uma referência intrínseca teórica ponderando lucros por ação e valor contábil.',
        foot: 'Cotação < Graham = Negociando abaixo do valor patrimonial ponderado'
      }},
      bazin: {{
        title: '🎯 Referência Décio Bazin (DY 6,0%)',
        desc: 'Modelo quantitativo de renda passiva: DPA / 0,06. Estima a cotação teórica em que o histórico de dividendos equivale a 6,0% ao ano em proventos.',
        foot: 'Cotação < Bazin = Yield implícito teórico superior a 6,0% a.a.'
      }},
      ev_ebitda: {{
        title: '🏢 EV / EBITDA (Múltiplo da Firma)',
        desc: 'Valor total da empresa (ações + dívidas líquidas) dividido pelo caixa operacional gerado. Excelente para indústrias e serviços; inaplicável a bancos.',
        foot: '< 6.0x = Múltiplo atrativo • > 12.0x = Exige forte crescimento'
      }},
      roic: {{
        title: '🏭 ROIC (Retorno sobre Capital Investido)',
        desc: 'Mede o lucro estritamente operacional (NOPAT) gerado sobre todo o capital produtivo empatado. O indicador supremo de Charlie Munger para atestar fossos competitivos duradouros.',
        foot: '≥ 15% ao ano = Excelência operacional e barreira de entrada'
      }},
      roe: {{
        title: '🏛️ ROE (Retorno sobre Patrimônio Líquido)',
        desc: 'Mede a velocidade com que o patrimônio dos sócios se multiplica a cada ano. Métrica soberana para bancos, seguradoras e holdings financeiras.',
        foot: '≥ 15% ao ano = Criação acelerada de valor para o acionista'
      }},
      mrg_liq: {{
        title: '💧 Margem Líquida (% de Conversão)',
        desc: 'Percentual da receita líquida que sobra livre no bolso da empresa após deduzir custos, salários, fornecedores, juros e tributos.',
        foot: '≥ 15% = Elevado poder de precificação e margem de segurança'
      }},
      debt: {{
        title: '🛡️ Dívida Líquida / EBITDA (Alavancagem)',
        desc: 'Quantos anos de caixa operacional seriam necessários para zerar o endividamento líquido. Valores negativos indicam Caixa Líquido (mais dinheiro em caixa que dívidas).',
        foot: '< 1.5x = Estrutura ultra-segura • > 3.0x = Risco em Selic alta'
      }},
      payout: {{
        title: '💰 Dividend Yield & Payout Implícito',
        desc: 'Dividend Yield é a taxa anual de proventos em dinheiro. Payout Implícito indica a fração do lucro líquido que foi distribuída aos acionistas.',
        foot: 'Payout entre 35% e 85% = Equilíbrio entre dividendos e reinvestimento'
      }},
      acid_test: {{
        title: '⚗️ Munger Acid Test (EBIT / EBITDA ≥ 75%)',
        desc: 'Mede quanto do EBITDA vira lucro antes de impostos após deduzir a depreciação. Negócios intensivos em capital pesado (Capex voraz) falham neste teste.',
        foot: 'Filtra empresas que corroem capital em manutenção constante'
      }},
      distortion: {{
        title: '🔍 Filtro de Distorções Contábeis & One-Offs',
        desc: 'Elimina empresas com lucros anormais causados por reversões fiscais extraordinárias, venda de ativos ou eventos isolados que não refletem a operação real.',
        foot: 'Garante que os múltiplos sejam baseados em lucros sustentáveis'
      }},
      liq: {{
        title: '💧 Liquidez Média Diária (≥ R$ 1 Milhão/dia)',
        desc: 'Volume médio negociado em bolsa nos últimos 2 meses. Garante que você consiga entrar e sair da posição sem distorcer o preço de mercado.',
        foot: 'Padrão mínimo institucional para liquidez de carteira'
      }},
      recency: {{
        title: '📅 Tempestividade do Balanço (Demonstrativo Vigente CVM)',
        desc: 'Filtra companhias com demonstrativos mais recentes em dia perante a CVM (2T26 e 3T26 vigentes), eliminando empresas com balanços defasados (1T26 ou anteriores).',
        foot: 'Garante 100% de precisão nos números correntes'
      }},
      tag_along: {{
        title: '⚖️ Ações Ordinárias (ON - Tag Along 100%)',
        desc: 'Ações com final 3 (ON) que conferem direito de voto e garantem por lei 100% do valor pago por ação no caso de venda do controle da companhia.',
        foot: 'Proteção fundamental de governança corporativa Munger'
      }},
      giro: {{
        title: '🔄 Giro do Ativo (Receita Líquida / Ativo Total)',
        desc: 'Mede a capacidade comercial de gerar vendas a partir de cada real em ativos. Parte integrante do desdobramento DuPont de rentabilidade.',
        foot: '> 1.0x = Alta eficiência na rotação dos ativos'
      }},
      alavancagem: {{
        title: '⚖️ Alavancagem Financeira (Ativo Total / Patrimônio)',
        desc: 'Fator multiplicador da análise DuPont: mostra em quanto o retorno aos sócios é amplificado por capital de terceiros.',
        foot: '< 2.5x = Alavancagem saudável e prudente'
      }}
    }};

    function initGlobalTooltips() {{
      const tooltip = document.getElementById('globalTooltip');
      const titleEl = document.getElementById('gtTitle');
      const descEl = document.getElementById('gtDesc');
      const footEl = document.getElementById('gtFoot');
      if (!tooltip || !titleEl || !descEl || !footEl) return;

      function show(target) {{
        const key = target.getAttribute('data-tooltip');
        const item = METRIC_TOOLTIPS[key];
        if (!item) return;

        titleEl.textContent = item.title;
        descEl.textContent = item.desc;
        footEl.textContent = item.foot || '';

        tooltip.classList.remove('hidden');
        position(target);
      }}

      function hide() {{
        tooltip.classList.add('hidden');
      }}

      function position(target) {{
        const rect = target.getBoundingClientRect();
        const tipRect = tooltip.getBoundingClientRect();
        const padding = 12;

        let top = rect.bottom + 8;
        let left = rect.left + (rect.width / 2) - (tipRect.width / 2);

        if (left + tipRect.width > window.innerWidth - padding) {{
          left = window.innerWidth - tipRect.width - padding;
        }}
        if (left < padding) left = padding;

        if (top + tipRect.height > window.innerHeight - padding) {{
          top = rect.top - tipRect.height - 8;
        }}
        if (top < padding) top = padding;

        tooltip.style.top = top + 'px';
        tooltip.style.left = left + 'px';
      }}

      document.addEventListener('mouseover', (e) => {{
        const target = e.target.closest('[data-tooltip]');
        if (target) {{
          show(target);
        }}
      }});

      document.addEventListener('mouseout', (e) => {{
        const target = e.target.closest('[data-tooltip]');
        if (target) {{
          if (e.relatedTarget && target.contains(e.relatedTarget)) return;
          hide();
        }}
      }});

      document.addEventListener('click', (e) => {{
        const target = e.target.closest('[data-tooltip]');
        if (target) {{
          e.stopPropagation();
          if (tooltip.classList.contains('hidden')) {{
            show(target);
          }} else {{
            hide();
          }}
        }} else {{
          hide();
        }}
      }});

      window.addEventListener('scroll', () => {{
        if (!tooltip.classList.contains('hidden')) hide();
      }}, {{ passive: true }});
    }}

    // Execução inicial
    updateHeaderInfo();
    updateSectorDropdown();
    initMatrixEvents();
    initGlobalTooltips();
    initWelcomeGuide();
    selectTicker(APP_DATA.stocks[0].ticker);
    switchWorkspace('home');
    render();

    // Leitura de parâmetros de URL (ex: ?workspace=matrix&ticker=VALE3 ou ?filter=CAT_EXPANSION)
    const urlParams = new URLSearchParams(window.location.search);
    const paramFilter = urlParams.get('filter');
    const paramTicker = urlParams.get('ticker');
    const paramWorkspace = urlParams.get('workspace') || urlParams.get('view');

    if (paramWorkspace) {{
      switchWorkspace(paramWorkspace);
    }}

    if (paramTicker) {{
      selectTicker(paramTicker);
      if (paramWorkspace !== 'matrix') {{
        openDossierDrawer(paramTicker);
      }}
    }}

    if (paramFilter) {{
      setFilter(paramFilter);
      switchWorkspace('table');
    }}

    // Auto-refresh se redirecionado com auto_refresh=1
    if (urlParams.get('auto_refresh') === '1') {{
      window.history.replaceState(null, '', window.location.pathname);
      setTimeout(triggerDataRefresh, 300);
    }}

    // Atalhos Globais de Teclado (Power-User Hotkeys: Ctrl+K, /, 1, 2, 3, Esc)
    document.addEventListener('keydown', (e) => {{
      // Ctrl+K ou Cmd+K abre a busca instantânea de qualquer lugar
      if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K')) {{
        e.preventDefault();
        const inp = document.getElementById('searchInput');
        if (inp) {{
          inp.focus();
          inp.select();
          handleSearchFocus();
        }}
        return;
      }}

      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName) || document.activeElement.isContentEditable) {{
        if (e.key === 'Escape') {{
          const dd = document.getElementById('searchDropdown');
          if (dd) dd.classList.add('hidden');
          document.activeElement.blur();
        }}
        return;
      }}

      if (e.key === '/') {{
        e.preventDefault();
        const inp = document.getElementById('searchInput');
        if (inp) {{
          inp.focus();
          inp.select();
          handleSearchFocus();
        }}
      }} else if (e.key === 'Escape') {{
        const dd = document.getElementById('searchDropdown');
        if (dd) dd.classList.add('hidden');
        closeDossierDrawer();
      }} else if (e.key === '1') {{
        switchWorkspace('home');
      }} else if (e.key === '2') {{
        switchWorkspace('matrix');
      }} else if (e.key === '3') {{
        switchWorkspace('table');
      }}
    }});

    // Fechar dropdown de busca ao clicar fora
    document.addEventListener('click', (e) => {{
      const wrapper = document.getElementById('searchWrapper');
      const dd = document.getElementById('searchDropdown');
      if (wrapper && dd && !wrapper.contains(e.target)) {{
        dd.classList.add('hidden');
      }}
    }});
  </script>

</body>
</html>"""

with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_template)
print(f"Generated standalone web app: {os.path.abspath(OUTPUT_HTML)}")

try:
    with open(ARTIFACT_HTML, "w", encoding="utf-8") as f:
        f.write(html_template)
    print(f"Generated artifact web app: {ARTIFACT_HTML}")
except Exception as e:
    print(f"Artifact write error: {e}")
