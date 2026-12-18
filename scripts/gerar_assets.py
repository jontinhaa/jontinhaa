"""Gera as imagens fixas do README do perfil, em estética neon/HUD.

Rodar:  pip install fonttools  &&  python3 scripts/gerar_assets.py
Saída:  assets/*.svg

Todo texto vira caminho vetorial (scripts/tipografia.py), então o visual é o
mesmo em qualquer aparelho. Nenhum serviço de terceiros é usado.
"""

from __future__ import annotations

import random
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tipografia import largura, quebrar, texto  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"

FUNDO = "#07080d"
PAINEL = "#0b0d15"
LINHA = "#1b2032"
LINHA_FORTE = "#2a3150"
TEXTO = "#e9ecf5"
SUAVE = "#8f98b3"
APAGADO = "#4b5372"
AMARELO = "#f3e600"
CIANO = "#00e5ff"
MAGENTA = "#ff2e63"
PRETO = "#07080d"


def salvar(nome: str, svg: str) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / nome).write_text(" ".join(svg.split()) + "\n", encoding="utf-8")


def e(t: str) -> str:
    return escape(t, {'"': "&quot;"})


def recorte(x: float, y: float, w: float, h: float, c: float = 22, cantos: str = "tr bl") -> str:
    """Pontos de um retângulo com cantos chanfrados."""
    tl = c if "tl" in cantos else 0
    tr = c if "tr" in cantos else 0
    br = c if "br" in cantos else 0
    bl = c if "bl" in cantos else 0
    pts = [
        (x + tl, y), (x + w - tr, y), (x + w, y + tr), (x + w, y + h - br),
        (x + w - br, y + h), (x + bl, y + h), (x, y + h - bl), (x, y + tl),
    ]
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)


def paralelogramo(x: float, y: float, w: float, h: float, incl: float = 10) -> str:
    return f"{x + incl},{y} {x + w},{y} {x + w - incl},{y + h} {x},{y + h}"


def colchetes(x: float, y: float, w: float, h: float, tam: float = 14, cor: str = AMARELO, esp: float = 2) -> str:
    """Cantoneiras de mira nos quatro cantos."""
    d = (
        f"M{x},{y + tam}V{y}H{x + tam} "
        f"M{x + w - tam},{y}H{x + w}V{y + tam} "
        f"M{x + w},{y + h - tam}V{y + h}H{x + w - tam} "
        f"M{x + tam},{y + h}H{x}V{y + h - tam}"
    )
    return f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="{esp}"/>'


def defs_comuns(id_: str) -> str:
    return f"""
<pattern id="scan{id_}" width="4" height="4" patternUnits="userSpaceOnUse">
  <rect width="4" height="1" fill="#ffffff" opacity="0.025"/>
</pattern>
<pattern id="grade{id_}" width="40" height="40" patternUnits="userSpaceOnUse">
  <path d="M40 0H0V40" fill="none" stroke="{CIANO}" stroke-opacity="0.06"/>
</pattern>"""


# ---------------------------------------------------------------- cabeçalho


def cidade(x0: int, x1: int, chao: int, rng: random.Random) -> str:
    """Silhueta de prédios com janelas acesas, algumas piscando."""
    partes = []
    x = x0
    mais_alto = (0, 0, 0)
    while x < x1:
        w = rng.randint(34, 74)
        h = rng.randint(110, 300)
        if h > mais_alto[2]:
            mais_alto = (x, w, h)
        topo = chao - h
        partes.append(f'<rect x="{x}" y="{topo}" width="{w}" height="{h}" fill="#0e1120"/>')
        partes.append(f'<rect x="{x}" y="{topo}" width="{w}" height="1.5" fill="{CIANO}" opacity="0.35"/>')
        for jy in range(topo + 12, chao - 10, 12):
            for jx in range(x + 7, x + w - 7, 9):
                if rng.random() < 0.22:
                    cor = rng.choice([AMARELO, AMARELO, CIANO, MAGENTA])
                    op = rng.uniform(0.25, 0.85)
                    anim = ""
                    if rng.random() < 0.07:
                        anim = (
                            f'<animate attributeName="opacity" values="{op:.2f};0.05;{op:.2f}" '
                            f'dur="{rng.uniform(2.5, 7):.1f}s" begin="{rng.uniform(0, 5):.1f}s" repeatCount="indefinite"/>'
                        )
                    partes.append(f'<rect x="{jx}" y="{jy}" width="4" height="6" fill="{cor}" opacity="{op:.2f}">{anim}</rect>')
        x += w + rng.randint(2, 10)
    ax, aw, ah = mais_alto
    mx = ax + aw / 2
    partes.append(f'<line x1="{mx}" y1="{chao - ah}" x2="{mx}" y2="{chao - ah - 46}" stroke="#2a3150" stroke-width="2"/>')
    partes.append(
        f'<circle cx="{mx}" cy="{chao - ah - 48}" r="3.5" fill="{MAGENTA}">'
        f'<animate attributeName="opacity" values="1;0.15;1" dur="1.6s" repeatCount="indefinite"/></circle>'
    )
    return "".join(partes)


def chuva(w: int, h: int, rng: random.Random) -> str:
    linhas = []
    for _ in range(46):
        x = rng.uniform(0, w + 60)
        y = rng.uniform(0, h)
        comp = rng.uniform(14, 26)
        for dy in (0, -h):
            linhas.append(
                f'<line x1="{x:.0f}" y1="{y + dy:.0f}" x2="{x - comp * 0.28:.0f}" y2="{y + dy + comp:.0f}"/>'
            )
    return (
        f'<g stroke="{CIANO}" stroke-opacity="0.16" stroke-width="1">'
        + "".join(linhas)
        + f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-{h * 0.28:.0f} {h}" dur="1.6s" repeatCount="indefinite"/></g>'
    )


def linha_digitada(x: float, y: float, frases: list[str], tam: float = 23) -> str:
    n = len(frases)
    ciclo = 4.6 * n
    defs, textos = [], []
    cur_k, cur_v = [], []
    for i, frase in enumerate(frases):
        w = largura(frase, "tech", tam) + 4
        a, b, c, d = i / n, (i + 0.4) / n, (i + 0.86) / n, (i + 1) / n
        pares: list[tuple[float, float]] = []
        for k, v in ((0.0, 0), (a, 0), (b, w), (c, w), (d, 0), (1.0, 0)):
            if pares and abs(pares[-1][0] - k) < 1e-9:
                pares[-1] = (k, v)
            else:
                pares.append((k, v))
        kt = ";".join(f"{k:.4f}" for k, _ in pares)
        vs = ";".join(f"{v:.1f}" for _, v in pares)
        defs.append(
            f'<clipPath id="fr{i}"><rect x="{x}" y="{y - tam}" height="{tam + 10}" width="0">'
            f'<animate attributeName="width" values="{vs}" keyTimes="{kt}" dur="{ciclo}s" repeatCount="indefinite"/></rect></clipPath>'
        )
        textos.append(texto(frase, x, y, "tech", tam, TEXTO, extra=f'clip-path="url(#fr{i})"'))
        for k, v in ((a, 0), (b, w), (c, w), (d - 1e-4, 0)):
            cur_k.append(k)
            cur_v.append(x + v + 3)
    cur_k.append(1.0)
    cur_v.append(x + 3)
    cursor = (
        f'<rect y="{y - tam + 4}" width="12" height="{tam}" fill="{AMARELO}" x="{x}">'
        f'<animate attributeName="x" values="{";".join(f"{v:.1f}" for v in cur_v)}" '
        f'keyTimes="{";".join(f"{k:.4f}" for k in cur_k)}" dur="{ciclo}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="0.9s" repeatCount="indefinite"/></rect>'
    )
    return "<defs>" + "".join(defs) + "</defs>" + "".join(textos) + cursor


def cabecalho() -> None:
    W, H = 1200, 440
    rng = random.Random(2077)
    nome = "JHONATAN ALMEIDA"
    tam_nome = 74
    while largura(nome, "titulo", tam_nome, 1) > 700:
        tam_nome -= 2
    x_nome, y_nome = 56, 186
    larg_nome = largura(nome, "titulo", tam_nome, 1)

    def camada_nome(cor: str, extra: str = "") -> str:
        return texto(nome, x_nome, y_nome, "titulo", tam_nome, cor, 1, extra=extra)

    glitch = f"""
<g opacity="0">{camada_nome(CIANO)}
  <animate attributeName="opacity" values="0;0;0.85;0;0.7;0;0" keyTimes="0;0.90;0.91;0.925;0.94;0.955;1" dur="7s" repeatCount="indefinite"/>
  <animateTransform attributeName="transform" type="translate" values="0 0;-5 0;3 0;-4 1;0 0" keyTimes="0;0.91;0.925;0.94;1" dur="7s" repeatCount="indefinite"/>
</g>
<g opacity="0">{camada_nome(MAGENTA)}
  <animate attributeName="opacity" values="0;0;0.85;0;0.7;0;0" keyTimes="0;0.90;0.91;0.925;0.94;0.955;1" dur="7s" repeatCount="indefinite"/>
  <animateTransform attributeName="transform" type="translate" values="0 0;5 0;-3 0;4 -1;0 0" keyTimes="0;0.91;0.925;0.94;1" dur="7s" repeatCount="indefinite"/>
</g>"""
    fatia = f"""
<clipPath id="fatia"><rect x="0" y="{y_nome - 38}" width="{W}" height="12"/></clipPath>
<g clip-path="url(#fatia)" opacity="0">{camada_nome(AMARELO)}
  <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.905;0.91;0.95;0.955;1" dur="7s" repeatCount="indefinite"/>
  <animateTransform attributeName="transform" type="translate" values="0 0;14 0;-9 0;0 0" keyTimes="0;0.91;0.94;1" dur="7s" repeatCount="indefinite"/>
</g>"""

    frases = [
        "engenharia de IA e full stack",
        "IA aplicada a problemas reais",
        "RAG, LLMs e aplicações web",
    ]

    leituras = [
        ("FORMAÇÃO", "ENG. SOFTWARE · UEPA"),
        ("FOCO", "IA · FULL STACK"),
        ("BASE", "ULIANÓPOLIS, PA"),
    ]
    bloco_leit = []
    lx = 56
    for rot, val in leituras:
        bloco_leit.append(texto(rot, lx, 376, "rotulo", 13, APAGADO, 2.2))
        bloco_leit.append(texto(val, lx, 400, "texto-forte", 18, SUAVE, 1.2))
        bloco_leit.append(f'<rect x="{lx - 14}" y="364" width="3" height="40" fill="{LINHA_FORTE}"/>')
        lx += max(largura(val, "texto-forte", 18, 1.2), largura(rot, "rotulo", 13, 2.2)) + 52

    aba = "DEV_ID // JONTINHAA"
    larg_aba = largura(aba, "rotulo", 16, 2.4) + 60

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Jhonatan Almeida. Engenharia de Software, UEPA. IA e full stack. Ulianópolis, Pará.">
<title>Jhonatan Almeida · Engenharia de Software</title>
<defs>
  {defs_comuns("c")}
  <clipPath id="moldura"><polygon points="{recorte(0, 0, W, H, 34, "tr bl")}"/></clipPath>
  <linearGradient id="nevoa" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0.48" stop-color="{FUNDO}" stop-opacity="1"/>
    <stop offset="0.72" stop-color="{FUNDO}" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="luzM" cx="0.86" cy="0.95" r="0.5"><stop offset="0" stop-color="{MAGENTA}" stop-opacity="0.22"/><stop offset="1" stop-color="{MAGENTA}" stop-opacity="0"/></radialGradient>
  <radialGradient id="luzC" cx="0.62" cy="0.1" r="0.45"><stop offset="0" stop-color="{CIANO}" stop-opacity="0.12"/><stop offset="1" stop-color="{CIANO}" stop-opacity="0"/></radialGradient>
  <pattern id="zebra" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="7" height="14" fill="{AMARELO}"/>
  </pattern>
</defs>
<g clip-path="url(#moldura)">
  <rect width="{W}" height="{H}" fill="{FUNDO}"/>
  <rect width="{W}" height="{H}" fill="url(#gradec)"/>
  <rect width="{W}" height="{H}" fill="url(#luzM)"/>
  <rect width="{W}" height="{H}" fill="url(#luzC)"/>
  {cidade(690, W + 20, H - 26, rng)}
  <rect width="{W}" height="{H}" fill="url(#nevoa)"/>
  {chuva(W, H, rng)}
  <rect x="0" y="{H - 26}" width="{W}" height="26" fill="{FUNDO}"/>
  <rect x="0" y="{H - 26}" width="{W}" height="1" fill="{CIANO}" opacity="0.35"/>
  <rect x="{W - 300}" y="{H - 16}" width="250" height="8" fill="url(#zebra)" opacity="0.9"/>
  <rect width="{W}" height="{H}" fill="url(#scanc)"/>
</g>
<polygon points="{recorte(0.75, 0.75, W - 1.5, H - 1.5, 34, "tr bl")}" fill="none" stroke="{LINHA_FORTE}" stroke-width="1.5"/>

<polygon points="0,0 {larg_aba},0 {larg_aba - 18},36 0,36" fill="{AMARELO}"/>
{texto(aba, 22, 24.5, "rotulo", 16, PRETO, 2.4)}
<circle cx="{larg_aba + 26}" cy="18" r="4.5" fill="{CIANO}"><animate attributeName="opacity" values="1;0.2;1" dur="1.8s" repeatCount="indefinite"/></circle>
{texto("ONLINE", larg_aba + 40, 24, "rotulo", 14, CIANO, 2.4)}

{texto("// ENGENHARIA DE SOFTWARE", x_nome + 2, 104, "rotulo", 16, MAGENTA, 3)}
{glitch}
{camada_nome(AMARELO)}
{fatia}
<path d="M{x_nome} {y_nome + 22}H{x_nome + larg_nome}" stroke="{AMARELO}" stroke-width="2"/>
<path d="M{x_nome + larg_nome - 90} {y_nome + 22}l10 10H{x_nome + larg_nome}" fill="none" stroke="{AMARELO}" stroke-width="2"/>
{"".join(f'<rect x="{x_nome + i * 18}" y="{y_nome + 28}" width="10" height="3" fill="{AMARELO}" opacity="{0.9 - i * 0.12:.2f}"/>' for i in range(6))}

{texto(">_", x_nome, 286, "tech", 23, CIANO)}
{linha_digitada(x_nome + 40, 286, frases)}
{"".join(bloco_leit)}
{colchetes(W - 60, 52, 34, 34, 12, CIANO, 1.5)}
</svg>
"""
    salvar("cabecalho.svg", svg)


# ---------------------------------------------------------------- divisórias de seção


def divisoria(num: str, titulo_: str, nota: str, arq: str) -> None:
    W, H = 1200, 72
    larg_t = largura(titulo_, "titulo", 26, 2.5)
    x_t = 118
    x_nota = W - 36
    larg_nota = largura(nota, "rotulo", 14, 2.4)
    marcas = "".join(
        f'<rect x="{x}" y="{H / 2 - (5 if i % 5 == 0 else 2.5):.1f}" width="1.5" height="{10 if i % 5 == 0 else 5}" fill="{LINHA_FORTE}"/>'
        for i, x in enumerate(range(int(x_t + larg_t + 34), int(x_nota - larg_nota - 26), 9))
    )
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{e(titulo_.title())}">
<title>{e(titulo_)}</title>
<polygon points="{recorte(0, 0, W, H, 16, "tr bl")}" fill="{PAINEL}" stroke="{LINHA}" stroke-width="1.5"/>
<polygon points="{paralelogramo(18, 14, 78, H - 28, 12)}" fill="{AMARELO}"/>
{texto(num, 57, H / 2 + 9, "titulo", 25, PRETO, 1, "middle")}
{texto(titulo_, x_t, H / 2 + 9.5, "titulo", 26, TEXTO, 2.5)}
{marcas}
{texto(nota, x_nota, H / 2 + 5, "rotulo", 14, CIANO, 2.4, "end")}
</svg>
"""
    salvar(arq, svg)


# ---------------------------------------------------------------- projetos

PROJETOS = [
    {
        "arq": "projeto-jusbot.svg",
        "nome": "JusBot",
        "selo": "TCC · nota 10",
        "premio": False,
        "texto": "Motor RAG do meu TCC. Responde dúvidas de consumidor e de trabalho, gera peças jurídicas e cita a lei, com busca híbrida sobre 3.767 trechos de cinco leis.",
        "stack": ["Python", "FastAPI", "pgvector", "pg_trgm", "Claude"],
    },
    {
        "arq": "projeto-financas.svg",
        "nome": "Finanças",
        "selo": "PWA · PC e celular",
        "premio": False,
        "texto": "Finanças pessoais com importação de extrato, lançamento por frase e o Financin, um assistente que conversa e faz as contas no próprio aparelho. Segundo fator exigido no banco de dados.",
        "stack": ["TypeScript", "React", "Supabase", "Postgres RLS", "Telegram"],
    },
    {
        "arq": "projeto-aceiro.svg",
        "nome": "Aceiro",
        "selo": "2º lugar · IAGRO 2026",
        "premio": True,
        "texto": "Rede de alerta comunitário contra fogo rural em Paragominas. Queima declarada, focos do INPE e detecção de fumaça por câmera, com aviso por ligação que funciona até em 2G.",
        "stack": ["Python", "YOLO", "Dados INPE", "WhatsApp"],
    },
    {
        "arq": "projeto-agrodata.svg",
        "nome": "AgroData",
        "selo": "1º lugar · Agropec 2025",
        "premio": True,
        "texto": "IA que roda offline para cadastro e rastreabilidade de bovinos em fazendas sem internet. Desafio proposto pelo Banpará no Hackathon Agropec 2025.",
        "stack": ["IA local", "Offline-first", "Edge", "Agro"],
    },
    {
        "arq": "projeto-rain.svg",
        "nome": "Rain na PGM",
        "selo": "PWA · sem backend",
        "premio": False,
        "texto": "O tempo em Paragominas agora, quando choveu por último e aviso no celular quando a chance de chuva passa de 70%. Funciona offline e não custa nada para manter.",
        "stack": ["JavaScript", "Service Worker", "Open-Meteo", "Vercel"],
    },
    {
        "arq": "projeto-setpoint.svg",
        "nome": "Auditoria de setpoint",
        "selo": "micro1 Challenge",
        "premio": False,
        "texto": "Agente que cruza registros de turno com a telemetria para explicar por que a operação desvia do setpoint recomendado. 83% de acerto, contra 42% do baseline.",
        "stack": ["Python", "Qwen2.5 local", "Ollama", "Avaliação"],
    },
]


def card_projeto(i: int, p: dict) -> None:
    W, H = 600, 312
    num = f"{i + 1:02d}"
    cor = AMARELO if p["premio"] else CIANO
    selo = p["selo"].upper()
    larg_selo = largura(selo, "rotulo", 14, 1.6) + 40
    x_selo = W - 30 - larg_selo
    if p["premio"]:
        selo_svg = (
            f'<polygon points="{paralelogramo(x_selo, 26, larg_selo, 28, 10)}" fill="{AMARELO}"/>'
            + texto(selo, x_selo + larg_selo / 2, 45, "rotulo", 14, PRETO, 1.6, "middle")
        )
    else:
        selo_svg = (
            f'<polygon points="{paralelogramo(x_selo, 26, larg_selo, 28, 10)}" fill="{CIANO}" fill-opacity="0.08" stroke="{CIANO}" stroke-opacity="0.7"/>'
            + texto(selo, x_selo + larg_selo / 2, 45, "rotulo", 14, CIANO, 1.6, "middle")
        )
    linhas = quebrar(p["texto"], "texto", 20.5, W - 64)[:4]
    corpo = "".join(texto(l, 30, 150 + k * 26, "texto", 20.5, SUAVE) for k, l in enumerate(linhas))
    stack_partes, sx = [], 30.0
    for k, item in enumerate(p["stack"]):
        it = item.upper()
        stack_partes.append(texto(it, sx, H - 32, "rotulo", 14.5, cor, 1.4))
        sx += largura(it, "rotulo", 14.5, 1.4)
        if k < len(p["stack"]) - 1:
            stack_partes.append(texto("/", sx + 9, H - 32, "rotulo", 14.5, APAGADO))
            sx += 26
    tam_nome = 34
    while largura(p["nome"], "titulo", tam_nome, 0.5) > x_selo - 50:
        tam_nome -= 1
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{e(p['nome'])}. {e(p['selo'])}. {e(p['texto'])}">
<title>{e(p['nome'])}</title>
<defs>
  {defs_comuns("p")}
  <clipPath id="c"><polygon points="{recorte(0, 0, W, H, 26)}"/></clipPath>
  <linearGradient id="varre" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{cor}" stop-opacity="0"/><stop offset="1" stop-color="{cor}" stop-opacity="0.10"/>
  </linearGradient>
</defs>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="{PAINEL}"/>
  <rect width="{W}" height="{H}" fill="url(#gradep)" opacity="0.6"/>
  <g opacity="0.07">{texto(num, W - 22, H - 14, "titulo", 150, cor, 2, "end")}</g>
  <rect x="0" y="-60" width="{W}" height="60" fill="url(#varre)">
    <animate attributeName="y" values="-60;{H};{H}" keyTimes="0;0.55;1" dur="7s" begin="{i * 0.9:.1f}s" repeatCount="indefinite"/>
  </rect>
  <rect width="{W}" height="{H}" fill="url(#scanp)"/>
</g>
<polygon points="{recorte(0.75, 0.75, W - 1.5, H - 1.5, 26)}" fill="none" stroke="{LINHA_FORTE}" stroke-width="1.5"/>
<path d="M{W - 26} 1 L{W - 1} 26" stroke="{cor}" stroke-width="2"/>
<path d="M1 {H - 26} L26 {H - 1}" stroke="{cor}" stroke-width="2"/>
<rect x="30" y="0" width="64" height="4" fill="{cor}"/>
{texto("PROJETO // " + num, 30, 46, "rotulo", 14, APAGADO, 2.4)}
{selo_svg}
{texto(p["nome"], 29, 104, "titulo", tam_nome, TEXTO, 0.5)}
<rect x="30" y="118" width="42" height="2" fill="{MAGENTA}"/>
{corpo}
<rect x="30" y="{H - 62}" width="{W - 60}" height="1" fill="{LINHA}"/>
{"".join(stack_partes)}
</svg>
"""
    salvar(p["arq"], svg)


# ---------------------------------------------------------------- reconhecimentos

PREMIOS = [
    ("ICPC", "MENÇÃO HONROSA", "2024 e 2025 · maratona de programação"),
    ("1º", "HACKATHON AGROPEC", "2025 · AgroData, desafio Banpará"),
    ("2º", "GRAND PRIX SENAI", "2025 · Orienta.AI, agente de documentos"),
    ("2º", "HACKATHON IAGRO", "2026 · Aceiro, fogo rural na seca"),
]


def reconhecimentos() -> None:
    W, H = 1200, 236
    gap = 20
    pw = (W - gap * 3) / 4
    blocos = []
    for i, (marca, titulo_, sub) in enumerate(PREMIOS):
        x = i * (pw + gap)
        tam_marca = 58 if len(marca) < 3 else 46
        sub_linhas = quebrar(sub, "texto", 17, pw - 48)[:2]
        blocos.append(
            f'<polygon points="{recorte(x + 0.75, 0.75, pw - 1.5, H - 1.5, 20)}" fill="{PAINEL}" stroke="{LINHA_FORTE}" stroke-width="1.5"/>'
            + f'<path d="M{x + pw - 20} 1 L{x + pw - 1} 20" stroke="{AMARELO}" stroke-width="2"/>'
            + texto(f"CONQUISTA // {i + 1:02d}", x + 24, 38, "rotulo", 13, APAGADO, 2.2)
            + f'<g>{texto(marca, x + 22, 112, "titulo", tam_marca, AMARELO, 1)}'
            f'<animate attributeName="opacity" values="1;1;0.35;1;1" keyTimes="0;0.6;0.62;0.64;1" dur="5s" begin="{i * 1.1:.1f}s" repeatCount="indefinite"/></g>'
            + f'<rect x="{x + 24}" y="130" width="{pw - 48}" height="1" fill="{LINHA_FORTE}"/>'
            + f'<rect x="{x + 24}" y="129" width="28" height="3" fill="{MAGENTA}"/>'
            + texto(titulo_, x + 24, 160, "rotulo", 19, TEXTO, 1.6)
            + "".join(texto(l, x + 24, 186 + k * 21, "texto", 17, SUAVE) for k, l in enumerate(sub_linhas))
        )
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="ICPC, menção honrosa em 2024 e 2025. 1º lugar no Hackathon Agropec 2025. 2º lugar no Grand Prix SENAI 2025. 2º lugar no Hackathon IAGRO 2026.">
<title>Reconhecimentos</title>
{"".join(blocos)}
</svg>
"""
    salvar("reconhecimentos.svg", svg)


# ---------------------------------------------------------------- ferramentas

FERRAMENTAS = [
    ("LINGUAGENS", ["Python", "TypeScript", "JavaScript", "SQL"]),
    ("WEB E APPS", ["React", "Astro", "HTML e CSS", "PWA", "GSAP"]),
    ("DADOS E IA", ["RAG e pgvector", "LLMs locais", "Visão computacional", "Power BI"]),
    ("BACK-END E INFRA", ["FastAPI", "Supabase", "PostgreSQL", "Docker", "Vercel"]),
]


def ferramentas() -> None:
    W = 1200
    gap = 20
    pw = (W - gap * 3) / 4
    linhas_max = max(len(i) for _, i in FERRAMENTAS)
    H = 80 + (linhas_max - 1) * 34 + 32
    blocos = []
    for i, (grupo, itens) in enumerate(FERRAMENTAS):
        x = i * (pw + gap)
        blocos.append(
            f'<polygon points="{recorte(x + 0.75, 0.75, pw - 1.5, H - 1.5, 20, "tr bl")}" fill="{PAINEL}" stroke="{LINHA_FORTE}" stroke-width="1.5"/>'
            + f'<polygon points="{x + 0.75},0.75 {x + pw - 70},0.75 {x + pw - 90},38 {x + 0.75},38" fill="{AMARELO}"/>'
            + texto(grupo, x + 20, 25.5, "rotulo", 15, PRETO, 2.2)
            + texto(f"0{i + 1}", x + pw - 30, 26, "rotulo", 15, CIANO, 1.5, "end")
        )
        for k, it in enumerate(itens):
            y = 80 + k * 34
            blocos.append(
                f'<rect x="{x + 22}" y="{y - 11}" width="7" height="7" fill="{CIANO}" transform="rotate(45 {x + 25.5} {y - 7.5})"/>'
                + texto(it, x + 42, y, "texto-forte", 19, TEXTO, 0.4)
            )
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{e('. '.join(g.title() + ': ' + ', '.join(i) for g, i in FERRAMENTAS))}.">
<title>Ferramentas</title>
{"".join(blocos)}
</svg>
"""
    salvar("ferramentas.svg", svg)


# ---------------------------------------------------------------- botão do LinkedIn


def botao_linkedin() -> None:
    rot = "LINKEDIN"
    usr = "/in/jhonatanalmeidaalvs"
    w1 = largura(rot, "rotulo", 17, 2.4)
    w2 = largura(usr, "texto-forte", 18, 0.6)
    W, H = int(w1 + w2 + 118), 50
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="LinkedIn: jhonatanalmeidaalvs">
<title>LinkedIn</title>
<polygon points="{paralelogramo(0, 0, W, H, 16)}" fill="{PAINEL}" stroke="{LINHA_FORTE}" stroke-width="1.5"/>
<polygon points="{paralelogramo(0, 0, w1 + 52, H, 16)}" fill="{AMARELO}"/>
{texto(rot, 30, 31.5, "rotulo", 17, PRETO, 2.4)}
{texto(usr, w1 + 66, 31.5, "texto-forte", 18, TEXTO, 0.6)}
<path d="M{W - 40} 31 l10 -10 M{W - 37} 21 h7 v7" fill="none" stroke="{CIANO}" stroke-width="2"/>
</svg>
"""
    salvar("linkedin.svg", svg)


# ---------------------------------------------------------------- rodapé: dupla olhando a lua


def emblema(cx: float, cy: float, r: float, cor: str = AMARELO, fundo: str = PRETO) -> str:
    """Emblema próprio: hexágono com duas barras inclinadas e um ponto (lua)."""
    import math

    pts = " ".join(
        f"{cx + r * math.cos(math.radians(a)):.1f},{cy + r * math.sin(math.radians(a)):.1f}"
        for a in range(30, 390, 60)
    )
    k = r / 10
    return (
        f'<polygon points="{pts}" fill="{cor}"/>'
        f'<polygon points="{cx - 6 * k:.1f},{cy + 5 * k:.1f} {cx - 3 * k:.1f},{cy + 5 * k:.1f} {cx + 2 * k:.1f},{cy - 5 * k:.1f} {cx - 1 * k:.1f},{cy - 5 * k:.1f}" fill="{fundo}"/>'
        f'<polygon points="{cx - 1 * k:.1f},{cy + 5 * k:.1f} {cx + 2 * k:.1f},{cy + 5 * k:.1f} {cx + 7 * k:.1f},{cy - 5 * k:.1f} {cx + 4 * k:.1f},{cy - 5 * k:.1f}" fill="{fundo}"/>'
        f'<circle cx="{cx + 5.5 * k:.1f}" cy="{cy + 3.5 * k:.1f}" r="{1.6 * k:.1f}" fill="{fundo}"/>'
    )


def rodape() -> None:
    W, H = 1200, 300
    rng = random.Random(1984)
    chao = 236  # topo do prédio onde os dois estão sentados

    estrelas = []
    for _ in range(70):
        x, y = rng.uniform(0, W), rng.uniform(8, 170)
        r = rng.choice([0.7, 0.9, 1.1, 1.5])
        op = rng.uniform(0.25, 0.8)
        anim = ""
        if rng.random() < 0.25:
            anim = f'<animate attributeName="opacity" values="{op:.2f};0.1;{op:.2f}" dur="{rng.uniform(2, 5):.1f}s" begin="{rng.uniform(0, 4):.1f}s" repeatCount="indefinite"/>'
        estrelas.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#dff8ff" opacity="{op:.2f}">{anim}</circle>')

    # lua
    lx, ly, lr = 930, 118, 78
    crateras = "".join(
        f'<circle cx="{lx + dx}" cy="{ly + dy}" r="{rr}" fill="#9fb4c4" opacity="{o}"/>'
        for dx, dy, rr, o in [(-28, -18, 14, 0.35), (18, -32, 8, 0.3), (24, 14, 18, 0.28), (-14, 30, 9, 0.3), (-40, 10, 6, 0.25), (44, -6, 5, 0.25)]
    )

    # cidade ao longe, na frente da lua
    predios = []
    x = 470
    while x < W:
        w = rng.randint(26, 60)
        h = rng.randint(40, 120)
        predios.append(f'<rect x="{x}" y="{H - 26 - h}" width="{w}" height="{h + 26}" fill="#0c0f1c"/>')
        for jy in range(H - 26 - h + 8, H - 30, 10):
            for jx in range(x + 5, x + w - 5, 8):
                if rng.random() < 0.12:
                    predios.append(f'<rect x="{jx}" y="{jy}" width="3" height="4" fill="{rng.choice([AMARELO, CIANO, MAGENTA])}" opacity="{rng.uniform(0.25, 0.7):.2f}"/>')
        x += w + rng.randint(3, 12)

    # prédio em primeiro plano, à esquerda
    teto = f"""
<polygon points="0,{chao} 620,{chao} 640,{chao + 14} 640,{H} 0,{H}" fill="#05060a"/>
<rect x="0" y="{chao}" width="620" height="2" fill="{CIANO}" opacity="0.35"/>
<rect x="60" y="{chao - 48}" width="4" height="48" fill="#0d1020"/>
<rect x="46" y="{chao - 52}" width="32" height="6" fill="#0d1020"/>
<circle cx="62" cy="{chao - 56}" r="3" fill="{MAGENTA}"><animate attributeName="opacity" values="1;0.15;1" dur="1.6s" repeatCount="indefinite"/></circle>
<rect x="110" y="{chao - 22}" width="70" height="22" fill="#0b0e1a"/>
<rect x="116" y="{chao - 16}" width="58" height="3" fill="{LINHA_FORTE}"/>
<rect x="116" y="{chao - 10}" width="58" height="3" fill="{LINHA_FORTE}"/>"""

    # ele: de costas, jaqueta amarela de gola preta
    dx, dy = 360, chao
    ele = f"""
<g>
  <path d="M{dx - 30} {dy} L{dx - 27} {dy - 34} Q{dx - 24} {dy - 50} {dx - 8} {dy - 54} L{dx + 8} {dy - 54} Q{dx + 24} {dy - 50} {dx + 27} {dy - 34} L{dx + 30} {dy} Z" fill="{AMARELO}"/>
  <path d="M{dx - 27} {dy - 34} L{dx - 30} {dy} L{dx - 22} {dy} L{dx - 20} {dy - 30} Z" fill="#b8ad00"/>
  <path d="M{dx - 24} {dy - 22} L{dx + 24} {dy - 22} L{dx + 25} {dy - 15} L{dx - 25} {dy - 15} Z" fill="{PRETO}"/>
  <path d="M{dx - 12} {dy - 54} L{dx + 12} {dy - 54} L{dx + 9} {dy - 46} L{dx - 9} {dy - 46} Z" fill="{PRETO}"/>
  {emblema(dx, dy - 35, 7.5)}
  <path d="M{dx - 9} {dy - 54} Q{dx - 13} {dy - 72} {dx - 2} {dy - 78} Q{dx + 11} {dy - 80} {dx + 12} {dy - 66} L{dx + 9} {dy - 54} Z" fill="#232a40"/>
  <path d="M{dx - 12} {dy - 66} L{dx - 18} {dy - 74} L{dx - 9} {dy - 73} L{dx - 11} {dy - 82} L{dx - 2} {dy - 78} L{dx + 2} {dy - 87} L{dx + 6} {dy - 78} L{dx + 15} {dy - 82} L{dx + 11} {dy - 72} L{dx + 19} {dy - 70} L{dx + 12} {dy - 64} Z" fill="#232a40"/>
  <path d="M{dx + 9} {dy - 54} L{dx + 12} {dy - 64} L{dx + 19} {dy - 70} L{dx + 11} {dy - 72} L{dx + 15} {dy - 82}" fill="none" stroke="#bff6ff" stroke-opacity="0.75" stroke-width="1.2"/>
  <path d="M{dx + 27} {dy - 34} L{dx + 30} {dy}" stroke="#fffbb0" stroke-width="1.5"/>
</g>"""

    # ela: de costas, cabelo branco e ciano em corte reto, cabeça encostada nele
    ex, ey = 404, chao
    ela = f"""
<defs>
  <linearGradient id="cabelo" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f4fdff"/><stop offset="0.55" stop-color="#bff6ff"/><stop offset="1" stop-color="{CIANO}"/>
  </linearGradient>
</defs>
<g>
  <path d="M{ex - 20} {ey} L{ex - 18} {ey - 30} Q{ex - 15} {ey - 44} {ex - 4} {ey - 46} L{ex + 6} {ey - 46} Q{ex + 17} {ey - 43} {ex + 19} {ey - 30} L{ex + 21} {ey} Z" fill="#232a40"/>
  <path d="M{ex + 19} {ey - 30} L{ex + 21} {ey}" stroke="{CIANO}" stroke-opacity="0.9" stroke-width="1.6"/>
  <path d="M{ex - 18} {ey - 30} L{ex - 20} {ey}" stroke="#bff6ff" stroke-opacity="0.25" stroke-width="1.2"/>
  <path d="M{ex - 6} {ey - 46} L{ex + 7} {ey - 46} L{ex + 6} {ey - 40} L{ex - 5} {ey - 40} Z" fill="#232a40"/>
  <g transform="rotate(-12 {ex} {ey - 46})">
    <path d="M{ex - 15} {ey - 50} Q{ex - 17} {ey - 76} {ex} {ey - 78} Q{ex + 17} {ey - 76} {ex + 15} {ey - 50} L{ex + 9} {ey - 53} L{ex + 4} {ey - 49} L{ex - 1} {ey - 53} L{ex - 6} {ey - 49} L{ex - 10} {ey - 53} Z" fill="url(#cabelo)">
      <animate attributeName="opacity" values="1;0.85;1" dur="3.2s" repeatCount="indefinite"/>
    </path>
    <path d="M{ex + 15} {ey - 50} Q{ex + 17} {ey - 70} {ex + 8} {ey - 76}" fill="none" stroke="{CIANO}" stroke-width="1.5" opacity="0.8"/>
  </g>
</g>"""

    rotulo = "PRÓXIMA PARADA // LUA"
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ilustração: dois amigos de costas, sentados no alto de um prédio, olhando a lua cheia sobre a cidade.">
<title>Próxima parada: Lua</title>
<defs>
  {defs_comuns("r")}
  <clipPath id="moldurar"><polygon points="{recorte(0, 0, W, H, 30, "tl br")}"/></clipPath>
  <radialGradient id="brilho" gradientUnits="userSpaceOnUse" cx="{lx}" cy="{ly}" r="{lr * 2.6}">
    <stop offset="0" stop-color="#bff6ff" stop-opacity="0.35"/><stop offset="1" stop-color="#bff6ff" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="faceLua" cx="0.4" cy="0.38" r="0.7"><stop offset="0" stop-color="#f4fbff"/><stop offset="1" stop-color="#bcd2df"/></radialGradient>
  <linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05060b"/><stop offset="1" stop-color="#0d1326"/></linearGradient>
</defs>
<g clip-path="url(#moldurar)">
  <rect width="{W}" height="{H}" fill="url(#ceu)"/>
  <rect width="{W}" height="{H}" fill="url(#gradr)" opacity="0.5"/>
  {"".join(estrelas)}
  <circle cx="{lx}" cy="{ly}" r="{lr * 2.6}" fill="url(#brilho)">
    <animate attributeName="opacity" values="1;0.75;1" dur="6s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{lx}" cy="{ly}" r="{lr}" fill="url(#faceLua)"/>
  {crateras}
  {"".join(predios)}
  {teto}
  <g transform="translate(440 {chao}) scale(1.75) translate(-380 -{chao})">{ele}{ela}</g>
  <rect width="{W}" height="{H}" fill="url(#scanr)"/>
</g>
<polygon points="{recorte(0.75, 0.75, W - 1.5, H - 1.5, 30, "tl br")}" fill="none" stroke="{LINHA_FORTE}" stroke-width="1.5"/>
{emblema(64, 54, 16)}
{texto(rotulo, 92, 50, "rotulo", 16, AMARELO, 3)}
{texto("DISTÂNCIA 384.400 KM · SINAL ESTÁVEL", 92, 72, "rotulo", 13, SUAVE, 2.2)}
</svg>
"""
    salvar("rodape.svg", svg)


if __name__ == "__main__":
    cabecalho()
    divisoria("01", "PROJETOS EM DESTAQUE", "06 REGISTROS", "secao-projetos.svg")
    divisoria("02", "RECONHECIMENTOS", "04 CONQUISTAS", "secao-reconhecimentos.svg")
    divisoria("03", "FERRAMENTAS", "STACK EM USO", "secao-ferramentas.svg")
    divisoria("04", "ATIVIDADE NO GITHUB", "ATUALIZA TODO DIA", "secao-atividade.svg")
    for i, p in enumerate(PROJETOS):
        card_projeto(i, p)
    reconhecimentos()
    ferramentas()
    botao_linkedin()
    rodape()
    print("ok:", sorted(x.name for x in ASSETS.glob("*.svg")))
