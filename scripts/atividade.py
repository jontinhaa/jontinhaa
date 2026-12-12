"""Gera o card de atividade do perfil a partir do calendário de contribuições.

Roda todo dia no GitHub Actions (.github/workflows/perfil.yml).
Uso:   python3 scripts/atividade.py <usuario> <saida.svg>
Prévia sem token:  python3 scripts/atividade.py --demo <saida.svg>

Usa só a biblioteca padrão. O token vem de GH_TOKEN (o GITHUB_TOKEN do Actions basta).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import random
import sys
import urllib.request
from xml.sax.saxutils import escape

FUNDO_1 = "#0a1311"
PAINEL = "#0f1a17"
BORDA = "#1e322c"
TEXTO = "#e7f0ea"
SUAVE = "#93a89f"
APAGADO = "#5d736a"
VERDE = "#34d399"
AMBAR = "#f5b544"
SANS = "'Segoe UI', Inter, -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, Menlo, 'DejaVu Sans Mono', 'Liberation Mono', monospace"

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
    W, H = 1200, 300
    total = sum(n for _, n in dias)
    ativos = sum(1 for _, n in dias if n > 0)
    atual, maior, ini, fim = sequencias(dias)
    meses = por_mes(dias)

    faixa = f"{data_curta(ini)} a {data_curta(fim)}" if ini and fim else ""
    stats = [
        (num(total), "contribuições no último ano", ""),
        (num(ativos), "dias com contribuição", ""),
        (num(atual), "dias de sequência atual", ""),
        (num(maior), "dias na maior sequência", faixa),
    ]
    blocos = []
    for i, (valor, rotulo, extra) in enumerate(stats):
        x = 40 + (i % 2) * 260
        y = 104 + (i // 2) * 112
        cor = AMBAR if i == 3 else TEXTO
        blocos.append(
            f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="46" font-weight="700" fill="{cor}">{escape(valor)}</text>'
            f'<text x="{x + 2}" y="{y + 26}" font-family="{SANS}" font-size="14.5" fill="{SUAVE}">{escape(rotulo)}</text>'
        )
        if extra:
            blocos.append(
                f'<text x="{x + 2}" y="{y + 47}" font-family="{MONO}" font-size="12.5" fill="{AMBAR}" fill-opacity="0.85">{escape(extra)}</text>'
            )

    x0, base, alt_max = 612, 236, 150
    larg, passo = 34, 46
    maximo = max((n for _, n in meses), default=0) or 1
    barras = []
    for i, (rotulo, n) in enumerate(meses):
        h = max(3, round(alt_max * n / maximo))
        x = x0 + i * passo
        opac = 0.35 + 0.65 * (n / maximo)
        atraso = round(0.08 + i * 0.05, 3)  # fração do tempo da animação
        anim = (
            f'values="{{a0}};{{a0}};{{a1}}" keyTimes="0;{atraso};1" dur="1.4s" begin="0s" fill="freeze" '
            f'calcMode="spline" keySplines="0 0 1 1;0.2 0.8 0.2 1"'
        )
        barras.append(
            f'<rect x="{x}" y="{base - h}" width="{larg}" height="{h}" rx="5" fill="{VERDE}" fill-opacity="{opac:.2f}">'
            f'<animate attributeName="height" {anim.format(a0=0, a1=h)}/>'
            f'<animate attributeName="y" {anim.format(a0=base, a1=base - h)}/>'
            f"</rect>"
            f'<text x="{x + larg / 2}" y="{base - h - 8}" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{SUAVE}">{n}</text>'
            f'<text x="{x + larg / 2}" y="{base + 22}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{APAGADO}">{rotulo}</text>'
        )

    hoje = dt.datetime.now(FUSO).date()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{num(total)} contribuições no último ano, {num(ativos)} dias ativos, sequência atual de {atual} dias e maior sequência de {maior} dias">
  <title>Atividade no GitHub</title>
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{PAINEL}"/><stop offset="1" stop-color="{FUNDO_1}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="url(#g)" stroke="{BORDA}"/>
  <line x1="566" y1="36" x2="566" y2="{H - 36}" stroke="{BORDA}"/>
  {''.join(blocos)}
  <text x="{x0}" y="50" font-family="{MONO}" font-size="14" fill="{VERDE}">contribuições por mês</text>
  {''.join(barras)}
  <text x="{W - 36}" y="{H - 16}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{APAGADO}">atualizado em {hoje.day:02d}/{hoje.month:02d}/{hoje.year}</text>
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
