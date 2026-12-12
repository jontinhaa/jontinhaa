"""Transforma texto em caminhos SVG usando as fontes da pasta fontes/.

Assim o perfil fica igual em qualquer computador ou celular, sem depender das
fontes instaladas em quem visita. Precisa do pacote fonttools.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

PASTA = Path(__file__).resolve().parent.parent / "fontes"

FONTES = {
    "titulo": "chakra-petch-latin-700-normal.woff",
    "titulo-medio": "chakra-petch-latin-600-normal.woff",
    "tech": "chakra-petch-latin-400-normal.woff",
    "texto": "rajdhani-latin-500-normal.woff",
    "texto-forte": "rajdhani-latin-600-normal.woff",
    "rotulo": "rajdhani-latin-700-normal.woff",
}


# Rajdhani não tem alguns sinais (º, por exemplo); nesses casos usa a Chakra Petch.
RESERVA = {"texto": "tech", "texto-forte": "titulo-medio", "rotulo": "titulo"}


def _glifo(ch: str, nome: str):
    """Devolve (nome_da_fonte, glifo) com a fonte que tem o caractere."""
    for n in (nome, RESERVA.get(nome)):
        if n and ord(ch) in _fonte(n)[1]:
            return n, _fonte(n)[1][ord(ch)]
    raise ValueError(f"a fonte {nome} não tem o caractere {ch!r}")


@lru_cache(maxsize=None)
def _fonte(nome: str):
    f = TTFont(PASTA / FONTES[nome])
    return f, f.getBestCmap(), f.getGlyphSet(), f["hmtx"], f["head"].unitsPerEm


def largura(texto: str, nome: str, tam: float, espaco: float = 0) -> float:
    total = 0.0
    for ch in texto:
        n, g = _glifo(ch, nome)
        _, _, _, hmtx, upm = _fonte(n)
        total += hmtx[g][0] * tam / upm + espaco
    return total - (espaco if texto else 0)


def caminho(texto: str, x: float, y: float, nome: str, tam: float, espaco: float = 0, ancora: str = "start") -> str:
    """Devolve o atributo d de um <path> com o texto desenhado na linha de base y."""
    if ancora == "middle":
        x -= largura(texto, nome, tam, espaco) / 2
    elif ancora == "end":
        x -= largura(texto, nome, tam, espaco)
    partes = []
    cx = x
    for ch in texto:
        n, g = _glifo(ch, nome)
        _, _, glifos, hmtx, upm = _fonte(n)
        esc = tam / upm
        pen = SVGPathPen(glifos, ntos=lambda v: f"{v:.1f}")
        glifos[g].draw(TransformPen(pen, (esc, 0, 0, -esc, cx, y)))
        partes.append(pen.getCommands())
        cx += hmtx[g][0] * esc + espaco
    return "".join(p for p in partes if p)


def texto(t: str, x: float, y: float, nome: str, tam: float, cor: str, espaco: float = 0, ancora: str = "start", extra: str = "") -> str:
    d = caminho(t, x, y, nome, tam, espaco, ancora)
    return f'<path d="{d}" fill="{cor}" {extra}/>' if d else ""


def quebrar(t: str, nome: str, tam: float, max_larg: float) -> list[str]:
    linhas, atual = [], ""
    for palavra in t.split():
        teste = f"{atual} {palavra}".strip()
        if largura(teste, nome, tam) <= max_larg or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas
