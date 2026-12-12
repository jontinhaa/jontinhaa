"""Gera as imagens fixas do README do perfil (cabeçalho, projetos, prêmios e ferramentas).

Rodar:  python3 scripts/gerar_assets.py
Saída:  assets/*.svg

Tudo é SVG feito à mão, sem serviço de terceiros: o perfil não quebra se algum
site de badges sair do ar.
"""

from __future__ import annotations

import math
import random
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"

# Paleta: noite de floresta, verde de folha e âmbar de sol/fogo para os prêmios.
FUNDO_1 = "#0a1311"
FUNDO_2 = "#0f1f1b"
PAINEL = "#0f1a17"
BORDA = "#1e322c"
TEXTO = "#e7f0ea"
SUAVE = "#93a89f"
APAGADO = "#5d736a"
VERDE = "#34d399"
VERDE_ESCURO = "#0f5132"
AMBAR = "#f5b544"

SANS = "'Segoe UI', Inter, -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, Menlo, 'DejaVu Sans Mono', 'Liberation Mono', monospace"

NIVEIS = ["#13231f", "#0e4429", "#006d32", "#26a641", "#39d353"]


def salvar(nome: str, svg: str) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / nome).write_text(svg.strip() + "\n", encoding="utf-8")


def e(t: str) -> str:
    return escape(t, {'"': "&quot;"})


# ---------------------------------------------------------------- cabeçalho


def curvas_de_nivel(largura: int, altura: int, rng: random.Random) -> str:
    """Linhas de relevo onduladas, como num mapa topográfico."""
    caminhos = []
    for i in range(16):
        base = -40 + i * 26
        fase = rng.uniform(0, math.tau)
        amp = rng.uniform(10, 26)
        freq = rng.uniform(0.004, 0.009)
        pts = []
        for x in range(-20, largura + 40, 20):
            y = base + amp * math.sin(x * freq + fase) + 8 * math.sin(x * freq * 2.7 + fase * 1.3)
            pts.append(f"{x},{y:.1f}")
        caminhos.append(
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{VERDE}" '
            f'stroke-opacity="{0.05 + 0.04 * (i % 3):.2f}" stroke-width="1.2"/>'
        )
    return (
        '<g>'
        + "".join(caminhos)
        + '<animateTransform attributeName="transform" type="translate" '
        'values="0 0; -18 6; 0 0" dur="22s" repeatCount="indefinite"/></g>'
    )


def grade_de_atividade(x0: int, y0: int, rng: random.Random) -> str:
    """Quadradinhos no estilo do gráfico de contribuições, acendendo em onda."""
    tam, gap, cols, linhas = 15, 5, 17, 7
    out = []
    for c in range(cols):
        # a densidade cresce da esquerda para a direita: a sequência que pegou ritmo
        peso = c / (cols - 1)
        for r in range(linhas):
            sorteio = rng.random() * 0.75 + peso * 0.55
            nivel = 0 if sorteio < 0.35 else 1 if sorteio < 0.55 else 2 if sorteio < 0.75 else 3 if sorteio < 0.95 else 4
            x = x0 + c * (tam + gap)
            y = y0 + r * (tam + gap)
            cor = NIVEIS[nivel]
            anim = ""
            if nivel >= 2:
                inicio = c * 0.18 + r * 0.05
                anim = (
                    f'<animate attributeName="opacity" values="1;0.45;1" dur="4.8s" '
                    f'begin="{inicio:.2f}s" repeatCount="indefinite"/>'
                )
            out.append(f'<rect x="{x}" y="{y}" width="{tam}" height="{tam}" rx="3" fill="{cor}">{anim}</rect>')
    return "".join(out)


def linha_digitada(x: int, y: int, frases: list[str], fs: int = 21) -> str:
    """Frases que aparecem uma de cada vez, como se fossem digitadas."""
    n = len(frases)
    larg_char = fs * 0.6
    ciclo = 4.5 * n
    defs, textos = [], []
    cursor_x, cursor_keys = [], []
    for i, frase in enumerate(frases):
        w = len(frase) * larg_char + 4
        a, b, c_, d = i / n, (i + 0.42) / n, (i + 0.86) / n, (i + 1) / n
        keys = [0.0, a, b, c_, d, 1.0]
        vals = [0, 0, w, w, 0, 0]
        # tira repetições de keyTimes nas pontas
        pares = []
        for k, v in zip(keys, vals):
            if pares and abs(pares[-1][0] - k) < 1e-9:
                pares[-1] = (k, v)
            else:
                pares.append((k, v))
        kt = ";".join(f"{k:.4f}" for k, _ in pares)
        vs = ";".join(f"{v:.1f}" for _, v in pares)
        defs.append(
            f'<clipPath id="f{i}"><rect x="{x}" y="{y - fs}" height="{fs + 10}" width="0">'
            f'<animate attributeName="width" values="{vs}" keyTimes="{kt}" dur="{ciclo}s" repeatCount="indefinite"/>'
            f"</rect></clipPath>"
        )
        textos.append(
            f'<text x="{x}" y="{y}" clip-path="url(#f{i})" font-family="{MONO}" font-size="{fs}" fill="{TEXTO}">{e(frase)}</text>'
        )
        cursor_x.append((i, w))
    # cursor acompanha a borda do texto da vez
    keys, vals = [], []
    for i, w in cursor_x:
        a, b, c_, d = i / n, (i + 0.42) / n, (i + 0.86) / n, (i + 1) / n
        for k, v in ((a, 0), (b, w), (c_, w), (d - 1e-4, 0)):
            keys.append(k)
            vals.append(x + v + 2)
    keys.append(1.0)
    vals.append(x + 2)
    kt = ";".join(f"{k:.4f}" for k in keys)
    vs = ";".join(f"{v:.1f}" for v in vals)
    cursor = (
        f'<rect y="{y - fs + 3}" width="11" height="{fs + 2}" fill="{VERDE}" x="{x}">'
        f'<animate attributeName="x" values="{vs}" keyTimes="{kt}" dur="{ciclo}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="0.9s" repeatCount="indefinite"/>'
        f"</rect>"
    )
    return "<defs>" + "".join(defs) + "</defs>" + "".join(textos) + cursor


def cabecalho() -> None:
    W, H = 1200, 330
    rng = random.Random(7)
    frases = [
        "sites e sistemas para negócios do Pará",
        "IA aplicada a problemas reais",
        "dados, automação e controle de processo",
    ]
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Jhonatan Almeida, Engenharia de Software">
  <title>Jhonatan Almeida · Engenharia de Software</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{FUNDO_1}"/>
      <stop offset="1" stop-color="{FUNDO_2}"/>
    </linearGradient>
    <radialGradient id="brilho" cx="0.78" cy="0.45" r="0.45">
      <stop offset="0" stop-color="{VERDE}" stop-opacity="0.16"/>
      <stop offset="1" stop-color="{VERDE}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="moldura"><rect width="{W}" height="{H}" rx="20"/></clipPath>
  </defs>
  <g clip-path="url(#moldura)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    {curvas_de_nivel(W, H + 60, rng)}
    <rect width="{W}" height="{H}" fill="url(#brilho)"/>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{BORDA}"/>

  <text x="64" y="82" font-family="{MONO}" font-size="16" fill="{APAGADO}">~/jontinhaa</text>
  <text x="62" y="150" font-family="{SANS}" font-size="58" font-weight="700" fill="{TEXTO}" letter-spacing="-1">Jhonatan Almeida</text>
  <text x="64" y="192" font-family="{SANS}" font-size="21" fill="{SUAVE}">Engenharia de Software · UEPA · Pará, Brasil</text>
  <text x="64" y="252" font-family="{MONO}" font-size="21" fill="{VERDE}">›</text>
  {linha_digitada(90, 252, frases)}

  {grade_de_atividade(812, 92, rng)}
  <text x="812" y="262" font-family="{MONO}" font-size="13" fill="{APAGADO}">commit, deploy, repete</text>
</svg>
"""
    salvar("cabecalho.svg", svg)


# ---------------------------------------------------------------- projetos

PROJETOS = [
    {
        "arq": "projeto-jusbot.svg",
        "nome": "JusBot",
        "selo": "TCC · UEPA",
        "premio": False,
        "texto": "Assistente jurídico com RAG. Responde dúvidas de consumidor e de trabalho em linguagem simples e cita o artigo da lei que fundamenta a resposta (CDC e CLT).",
        "stack": ["Python", "FastAPI", "ChromaDB", "Claude", "React"],
        "icone": "balanca",
    },
    {
        "arq": "projeto-aceiro.svg",
        "nome": "Aceiro",
        "selo": "2º lugar · Hackathon IAGRO 2026",
        "premio": True,
        "texto": "Rede de alerta comunitário contra fogo rural em Paragominas. Queima declarada, focos do INPE e detecção de fumaça por câmera, com aviso por ligação que funciona até em 2G.",
        "stack": ["Python", "YOLO", "Dados INPE", "WhatsApp"],
        "icone": "fogo",
    },
    {
        "arq": "projeto-agrodata.svg",
        "nome": "AgroData",
        "selo": "1º lugar · Hackathon Agropec 2025",
        "premio": True,
        "texto": "IA que roda offline para cadastro e rastreabilidade de bovinos em fazendas sem internet. Desafio proposto pelo Banpará.",
        "stack": ["IA local", "Offline-first", "Edge", "Agro"],
        "icone": "folha",
    },
    {
        "arq": "projeto-financas.svg",
        "nome": "Finanças",
        "selo": "PWA · PC e celular",
        "premio": False,
        "texto": "Finanças pessoais com importação de extrato, lançamento por frase e o Financin, um assistente que conversa e faz as contas no próprio aparelho. Segundo fator exigido no banco de dados.",
        "stack": ["TypeScript", "React", "Supabase", "Postgres RLS", "Telegram"],
        "icone": "grafico",
    },
    {
        "arq": "projeto-rain.svg",
        "nome": "Rain na PGM",
        "selo": "PWA · sem backend",
        "premio": False,
        "texto": "O tempo em Paragominas agora, quando choveu por último e aviso no celular quando a chance de chuva passa de 70%. Funciona offline e não custa nada para manter.",
        "stack": ["JavaScript", "Service Worker", "Open-Meteo", "Vercel"],
        "icone": "chuva",
    },
    {
        "arq": "projeto-setpoint.svg",
        "nome": "Auditoria de setpoint",
        "selo": "micro1 Frontier Engineering Challenge",
        "premio": False,
        "texto": "Agente que cruza registros de turno com a telemetria para explicar por que a operação desvia do setpoint recomendado. 83% de acerto, contra 42% do baseline.",
        "stack": ["Python", "Qwen2.5 local", "Ollama", "Avaliação"],
        "icone": "medidor",
    },
]


def icone(tipo: str, x: int, y: int, cor: str) -> str:
    s = f'transform="translate({x},{y})" fill="none" stroke="{cor}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
    formas = {
        "balanca": '<path d="M18 4v30M8 34h20M4 12h28M10 12l-6 12h12zM26 12l-6 12h12zM4 24a6 3 0 0 0 12 0M20 24a6 3 0 0 0 12 0"/>',
        "fogo": '<path d="M18 34c-7 0-12-5-12-11 0-7 6-10 7-17 4 3 6 6 6 10 2-1 3-3 3-5 4 3 8 8 8 13 0 6-5 10-12 10z"/><path d="M18 34c-3 0-5-2-5-5 0-3 3-5 4-8 2 2 6 5 6 8s-2 5-5 5z"/>',
        "folha": '<path d="M6 32C6 16 16 6 32 6c0 16-10 26-26 26z"/><path d="M6 32 22 16"/>',
        "grafico": '<path d="M4 32h28"/><path d="M8 26l7-8 6 5 9-13"/><circle cx="30" cy="10" r="2"/>',
        "chuva": '<path d="M10 20a7 7 0 0 1 2-13 9 9 0 0 1 17 3 6 6 0 0 1-1 10z"/><path d="M12 26l-2 6M19 26l-2 6M26 26l-2 6"/>',
        "medidor": '<path d="M5 28a13 13 0 1 1 26 0"/><path d="M18 28l7-9"/><circle cx="18" cy="28" r="2"/>',
    }
    return f"<g {s}>{formas[tipo]}</g>"


def chips(itens: list[str], x: int, y: int, fs: int = 13) -> str:
    out, cx = [], x
    for it in itens:
        w = int(len(it) * fs * 0.62 + 22)
        out.append(
            f'<rect x="{cx}" y="{y}" width="{w}" height="26" rx="13" fill="{FUNDO_2}" stroke="{BORDA}"/>'
            f'<text x="{cx + w / 2}" y="{y + 17.5}" text-anchor="middle" font-family="{MONO}" font-size="{fs}" fill="{SUAVE}">{e(it)}</text>'
        )
        cx += w + 8
    return "".join(out)


def card_projeto(p: dict) -> None:
    W, H = 600, 250
    cor_selo = AMBAR if p["premio"] else VERDE
    linhas = textwrap.wrap(p["texto"], 58)
    corpo = "".join(
        f'<text x="32" y="{118 + i * 23}" font-family="{SANS}" font-size="16.5" fill="{SUAVE}">{e(l)}</text>'
        for i, l in enumerate(linhas[:4])
    )
    w_selo = int(len(p["selo"]) * 12.5 * 0.6 + 26)
    trofeu = ""
    if p["premio"]:
        trofeu = (
            f'<g transform="translate({32 + 12},{70})" fill="none" stroke="{AMBAR}" stroke-width="1.6" stroke-linecap="round">'
            '<path d="M-6 -8h12v4a6 6 0 0 1-12 0z M-6 -6h-3a3 3 0 0 0 3 5 M6 -6h3a3 3 0 0 1-3 5 M0 2v4 M-4 7h8"/></g>'
        )
        x_texto_selo = 32 + 26
    else:
        x_texto_selo = 32 + 13
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{e(p['nome'])}: {e(p['texto'])}">
  <title>{e(p['nome'])}</title>
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{PAINEL}"/><stop offset="1" stop-color="{FUNDO_1}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="url(#g)" stroke="{BORDA}"/>
  <rect x="0.5" y="0.5" width="4" height="{H - 1}" rx="2" fill="{cor_selo}" opacity="0.85"/>
  {icone(p['icone'], W - 70, 26, cor_selo)}
  <text x="32" y="48" font-family="{SANS}" font-size="25" font-weight="700" fill="{TEXTO}">{e(p['nome'])}</text>
  <rect x="32" y="{70 - 13}" width="{w_selo + (14 if p['premio'] else 0)}" height="26" rx="13" fill="{cor_selo}" fill-opacity="0.12" stroke="{cor_selo}" stroke-opacity="0.45"/>
  {trofeu}
  <text x="{x_texto_selo}" y="{70 + 4.5}" font-family="{MONO}" font-size="12.5" fill="{cor_selo}">{e(p['selo'])}</text>
  {corpo}
  {chips(p['stack'], 32, H - 48)}
</svg>
"""
    salvar(p["arq"], svg)


# ---------------------------------------------------------------- reconhecimentos

PREMIOS = [
    ("ICPC", "Menção honrosa", "2024 e 2025", "Maratona de programação · ICPC Brasil"),
    ("1º", "Hackathon Agropec", "2025", "AgroData · desafio Banpará"),
    ("2º", "Grand Prix SENAI", "2025", "Orienta.AI · agente de documentos"),
    ("2º", "Hackathon IAGRO", "2026", "Aceiro · fogo rural na seca"),
]


def reconhecimentos() -> None:
    W, H = 1200, 170
    col = W / len(PREMIOS)
    blocos = []
    for i, (marca, titulo, ano, sub) in enumerate(PREMIOS):
        cx = col * i + col / 2
        x0 = col * i + 14
        blocos.append(
            f'<rect x="{x0}" y="14" width="{col - 28}" height="{H - 28}" rx="14" fill="{PAINEL}" stroke="{BORDA}"/>'
            f'<circle cx="{cx}" cy="56" r="25" fill="{AMBAR}" fill-opacity="0.12" stroke="{AMBAR}" stroke-opacity="0.6">'
            f'<animate attributeName="stroke-opacity" values="0.6;0.25;0.6" dur="3.6s" begin="{i * 0.5}s" repeatCount="indefinite"/></circle>'
            f'<text x="{cx}" y="{56 + (6 if len(marca) < 3 else 5)}" text-anchor="middle" font-family="{SANS}" font-size="{18 if len(marca) < 3 else 14}" font-weight="700" fill="{AMBAR}">{e(marca)}</text>'
            f'<text x="{cx}" y="106" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="600" fill="{TEXTO}">{e(titulo)} · {e(ano)}</text>'
            f'<text x="{cx}" y="131" text-anchor="middle" font-family="{SANS}" font-size="13.5" fill="{SUAVE}">{e(sub)}</text>'
        )
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Reconhecimentos: ICPC menção honrosa 2024 e 2025; 1º lugar Hackathon Agropec 2025; 2º lugar Grand Prix SENAI 2025; 2º lugar Hackathon IAGRO 2026">
  <title>Reconhecimentos</title>
  {''.join(blocos)}
</svg>
"""
    salvar("reconhecimentos.svg", svg)


# ---------------------------------------------------------------- ferramentas

FERRAMENTAS = [
    ("Linguagens", ["Python", "TypeScript", "JavaScript", "SQL"]),
    ("Web e apps", ["React", "Astro", "HTML e CSS", "PWA", "GSAP"]),
    ("Dados e IA", ["RAG", "ChromaDB", "LLMs locais", "Visão computacional", "Power BI"]),
    ("Back-end e infra", ["FastAPI", "Supabase", "PostgreSQL", "Docker", "Vercel"]),
]


def ferramentas() -> None:
    W, H = 1200, 44 + 52 * len(FERRAMENTAS)
    linhas = []
    for i, (grupo, itens) in enumerate(FERRAMENTAS):
        y = 40 + i * 52
        linhas.append(
            f'<text x="36" y="{y + 18}" font-family="{MONO}" font-size="14" fill="{VERDE}">{e(grupo)}</text>'
            + chips(itens, 230, y, fs=14)
        )
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ferramentas: {e('; '.join(g + ': ' + ', '.join(i) for g, i in FERRAMENTAS))}">
  <title>Ferramentas</title>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="{PAINEL}" stroke="{BORDA}"/>
  {''.join(linhas)}
</svg>
"""
    salvar("ferramentas.svg", svg)


# ---------------------------------------------------------------- botão de contato


def botao_linkedin() -> None:
    W, H = 260, 48
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="LinkedIn: jhonatanalmeida">
  <title>LinkedIn</title>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="24" fill="{PAINEL}" stroke="{BORDA}"/>
  <rect x="18" y="12" width="24" height="24" rx="5" fill="{VERDE}"/>
  <text x="30" y="30" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="700" fill="{FUNDO_1}">in</text>
  <text x="56" y="30" font-family="{MONO}" font-size="14.5" fill="{TEXTO}">/in/jhonatanalmeida</text>
</svg>
"""
    salvar("linkedin.svg", svg)


if __name__ == "__main__":
    cabecalho()
    for p in PROJETOS:
        card_projeto(p)
    reconhecimentos()
    ferramentas()
    botao_linkedin()
    print("ok:", sorted(x.name for x in ASSETS.glob("*.svg")))
