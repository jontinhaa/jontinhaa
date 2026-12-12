"""Gera o card de atividade do perfil a partir do calendário de contribuições.

Roda todo dia no GitHub Actions (.github/workflows/perfil.yml).
Uso:   python3 scripts/atividade.py <usuario> <saida.svg>
Prévia sem token:  python3 scripts/atividade.py --demo <saida.svg>

Precisa do pacote fonttools (para desenhar o texto). O token vem de GH_TOKEN (o GITHUB_TOKEN do Actions basta).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import random
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tipografia import largura, texto  # noqa: E402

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

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
FUSO = dt.timezone(dt.timedelta(hours=-3))  # Pará

CONSULTA = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def buscar(usuario: str) -> list[tuple[dt.date, int]]:
    token = os.environ["GH_TOKEN"]
    corpo = json.dumps({"query": CONSULTA, "variables": {"login": usuario}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=corpo,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        dados = json.load(r)
    if "errors" in dados:
        raise SystemExit(f"GraphQL: {dados['errors']}")
    semanas = dados["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [
        (dt.date.fromisoformat(d["date"]), d["contributionCount"])
        for s in semanas
        for d in s["contributionDays"]
    ]


def demo() -> list[tuple[dt.date, int]]:
    """Dados inventados só para ver o desenho; nunca vão para o perfil."""
    rng = random.Random(3)
    hoje = dt.datetime.now(FUSO).date()
    dias = []
    for i in range(364, -1, -1):
        d = hoje - dt.timedelta(days=i)
        ativo = rng.random() < (0.35 if d.month < 5 and d.year == hoje.year else 0.93)
        dias.append((d, rng.randint(1, 14) if ativo else 0))
    return dias


def sequencias(dias: list[tuple[dt.date, int]]) -> tuple[int, int, dt.date | None, dt.date | None]:
    hoje = dt.datetime.now(FUSO).date()
    dias = [x for x in dias if x[0] <= hoje]
    maior, ini_maior, fim_maior = 0, None, None
    atual_len, atual_ini = 0, None
    for d, n in dias:
        if n > 0:
            if atual_len == 0:
                atual_ini = d
            atual_len += 1
            if atual_len > maior:
                maior, ini_maior, fim_maior = atual_len, atual_ini, d
        else:
            atual_len = 0
    # sequência atual: conta de trás para frente; hoje sem commit ainda não quebra
    atual = 0
    rev = list(reversed(dias))
    if rev and rev[0][1] == 0:
        rev = rev[1:]
    for _, n in rev:
        if n == 0:
            break
        atual += 1
    return atual, maior, ini_maior, fim_maior


def por_mes(dias: list[tuple[dt.date, int]]) -> list[tuple[str, int]]:
    hoje = dt.datetime.now(FUSO).date()
    chaves = []
    a, m = hoje.year, hoje.month
    for _ in range(12):
        chaves.append((a, m))
        m -= 1
        if m == 0:
            a, m = a - 1, 12
    chaves.reverse()
    soma = {k: 0 for k in chaves}
    for d, n in dias:
        if (d.year, d.month) in soma:
            soma[(d.year, d.month)] += n
    return [(MESES[m - 1], soma[(a, m)]) for a, m in chaves]


def data_curta(d: dt.date) -> str:
    return f"{d.day:02d}/{MESES[d.month - 1]}"


def num(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def desenhar(dias: list[tuple[dt.date, int]]) -> str:
    W, H = 1200, 330
    total = sum(n for _, n in dias)
    ativos = sum(1 for _, n in dias if n > 0)
    atual, maior, ini, fim = sequencias(dias)
    meses = por_mes(dias)
    hoje = dt.datetime.now(FUSO).date()

    faixa = f"{data_curta(ini)} a {data_curta(fim)}".upper() if ini and fim else ""
    stats = [
        (num(total), "CONTRIBUIÇÕES NO ÚLTIMO ANO", "", AMARELO),
        (num(ativos), "DIAS COM CONTRIBUIÇÃO", "", TEXTO),
        (num(atual), "DIAS DE SEQUÊNCIA ATUAL", "", CIANO),
        (num(maior), "DIAS NA MAIOR SEQUÊNCIA", faixa, MAGENTA),
    ]
    blocos = []
    for i, (valor, rotulo, extra, cor) in enumerate(stats):
        x = 40 + (i % 2) * 262
        y = 66 + (i // 2) * 124
        blocos.append(
            f'<rect x="{x}" y="{y}" width="3" height="98" fill="{LINHA_FORTE}"/>'
            f'<rect x="{x}" y="{y}" width="3" height="26" fill="{cor}"/>'
            + texto(valor, x + 18, y + 54, "titulo", 52, cor, 1)
            + texto(rotulo, x + 19, y + 80, "rotulo", 13.5, SUAVE, 1.8)
        )
        if extra:
            blocos.append(texto(extra, x + 19, y + 99, "rotulo", 13, APAGADO, 1.8))

    # equalizador: cada mês é uma coluna de blocos
    x0, base, alt_max = 620, 268, 176
    larg, passo, bloco, folga = 30, 46, 8, 3
    maximo = max((n for _, n in meses), default=0) or 1
    barras = []
    for i, (rotulo, n) in enumerate(meses):
        x = x0 + i * passo
        qtd = round((alt_max / (bloco + folga)) * n / maximo)
        if n > 0:
            qtd = max(qtd, 1)
        ultimo = i == len(meses) - 1
        for k in range(qtd):
            y = base - (k + 1) * (bloco + folga) + folga
            frac = k / max(1, alt_max / (bloco + folga))
            cor = MAGENTA if frac > 0.8 else (AMARELO if frac > 0.5 else CIANO)
            op = 0.55 + 0.45 * (k + 1) / max(qtd, 1)
            t = min(0.95, (0.2 + i * 0.06 + k * 0.025) / 2.2)
            barras.append(
                f'<rect x="{x}" y="{y:.1f}" width="{larg}" height="{bloco}" fill="{cor}" opacity="{op:.2f}">'
                f'<animate attributeName="opacity" values="0;0;{op:.2f}" keyTimes="0;{t:.3f};1" dur="2.2s" calcMode="discrete" fill="freeze"/></rect>'
            )
        topo = base - qtd * (bloco + folga) - 8
        barras.append(texto(str(n), x + larg / 2, topo, "tech", 12.5, TEXTO if n else APAGADO, 0, "middle"))
        barras.append(texto(rotulo.upper(), x + larg / 2, base + 24, "rotulo", 13, AMARELO if ultimo else APAGADO, 1.2, "middle"))
        if ultimo:
            barras.append(f'<rect x="{x - 4}" y="{base + 32}" width="{larg + 8}" height="3" fill="{AMARELO}"/>')

    titulo = "CONTRIBUIÇÕES POR MÊS"
    data = f"SYNC {hoje.day:02d}.{hoje.month:02d}.{hoje.year}"
    corte = 24
    pontos = f"0,0 {W - corte},0 {W},{corte} {W},{H} {corte},{H} 0,{H - corte}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{num(total)} contribuições no último ano, {num(ativos)} dias ativos, sequência atual de {atual} dias e maior sequência de {maior} dias">
  <title>Atividade no GitHub</title>
  <defs>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#ffffff" opacity="0.025"/></pattern>
    <pattern id="grade" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{CIANO}" stroke-opacity="0.05"/></pattern>
  </defs>
  <polygon points="{pontos}" fill="{PAINEL}"/>
  <polygon points="{pontos}" fill="url(#grade)"/>
  <polygon points="{pontos}" fill="url(#scan)"/>
  <polygon points="{pontos}" fill="none" stroke="{LINHA_FORTE}" stroke-width="1.5"/>
  <path d="M{W - corte} 1 L{W - 1} {corte}" stroke="{AMARELO}" stroke-width="2"/>
  <path d="M1 {H - corte} L{corte} {H - 1}" stroke="{AMARELO}" stroke-width="2"/>
  <rect x="40" y="0" width="64" height="4" fill="{AMARELO}"/>
  <line x1="580" y1="36" x2="580" y2="{H - 36}" stroke="{LINHA}" stroke-width="1.5"/>
  {''.join(blocos)}
  {texto(titulo, x0, 50, "rotulo", 15, CIANO, 2.4)}
  <circle cx="{W - 46}" cy="44" r="4" fill="{CIANO}"><animate attributeName="opacity" values="1;0.2;1" dur="1.8s" repeatCount="indefinite"/></circle>
  {texto(data, W - 58, 49, "rotulo", 13, APAGADO, 2, "end")}
  <line x1="{x0}" y1="{base + 0.5}" x2="{x0 + 11 * passo + larg}" y2="{base + 0.5}" stroke="{LINHA_FORTE}"/>
  {''.join(barras)}
</svg>
"""


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    origem, saida = sys.argv[1], sys.argv[2]
    dias = demo() if origem == "--demo" else buscar(origem)
    os.makedirs(os.path.dirname(saida) or ".", exist_ok=True)
    with open(saida, "w", encoding="utf-8") as f:
        f.write(desenhar(dias))
    print("card gerado:", saida)


if __name__ == "__main__":
    main()
