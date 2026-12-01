# /// script
# dependencies = ["opencv-python-headless>=4.8", "numpy"]
# ///
"""Maquetes rapidas (so para escolher): organizador de canetas + porta-clips."""
import math
import build123d as bd
from cad import model
import bola as b

VERDE, BRANCO, CINZA = "#2E8B3C", "#F4F4F2", "#9A9A9A"


def _pinta(s, cor, nome):
    s.color, s.label = cor, nome
    return s


def organizador(z_topo=b.ALTURA - 4.0):
    """Grade em D na boca: furos de 13 mm para canetas e 18 mm para marca-texto."""
    _, _, r_boca = b.boca()
    r = r_boca - 3.0
    d = b.cilindro(r, z_topo - 4, z_topo) & b.caixa(-60, 60, 3.0, 60, 0, 200)
    furos = []
    for (x, y, rr) in [(-26, 12, 6.5), (-12, 10, 6.5), (2, 10, 6.5), (16, 11, 6.5), (29, 14, 6.5),
                       (-20, 26, 9), (0, 25, 9), (20, 26, 9), (-8, 38, 6.5), (8, 38, 6.5)]:
        furos.append(b.cilindro(rr, z_topo - 10, z_topo + 2, x=x, y=y))
    for f in furos:
        d = d - f
    return d


def _bola():
    partes = []
    for nome, m in b.PECAS:
        s = m().shape
        s.label = nome
        s.color = b.CORES.get(nome, s.color)
        partes.append(s)
    return partes


@model
def conceito_a_gavetas():
    """A) Gavetinhas nas laterais da bola (uma de cada lado), a da direita aberta."""
    partes = _bola() + [_pinta(organizador(), VERDE, "organizador")]
    for sx, aberta in ((-1, 0.0), (1, 28.0)):
        x0, x1 = (30, 76) if sx > 0 else (-76, -30)
        caixa = b.caixa(x0, x1, -22, 22, 14, 38) & b.esfera(b.R)
        gav = caixa - b.caixa(min(x0, x1) + 2, max(x0, x1) - 2, -20, 20, 16, 40) - (b.esfera(b.R + 5) - b.esfera(b.R - 2.5))
        gav = gav + (caixa & (b.esfera(b.R) - b.esfera(b.R - 2.5)))
        puxador = bd.Pos(sx * (b.R + 1), 0, 26) * bd.Box(4, 14, 4)
        g = bd.Pos(sx * aberta, 0, 0) * (gav + puxador)
        partes.append(_pinta(g, BRANCO, f"gaveta_{'dir' if sx > 0 else 'esq'}"))
    c = bd.Compound(children=partes)
    c.label = "conceito_a_gavetas"
    return c


@model
def conceito_b_potinhos():
    """B) Base verde mais larga com dois potinhos de clips, um de cada lado da bola."""
    partes = [p for p in _bola() if p.label != "base"]
    base = bd.Pos(0, 0, 0) * bd.extrude(bd.SlotCenterToCenter(80, 150), b.BASE_H)
    base = bd.fillet(base.edges().group_by(bd.Axis.Z)[-1], 3.0)
    partes.append(_pinta(base, VERDE, "base_larga"))
    for sx in (-1, 1):
        pote = bd.Pos(sx * 88, 10, b.BASE_H) * bd.Cylinder(22, 26, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        pote = pote - bd.Pos(sx * 88, 10, b.BASE_H + 3) * bd.Cylinder(19.5, 30, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        partes.append(_pinta(pote, BRANCO, f"potinho_{'dir' if sx > 0 else 'esq'}"))
    partes.append(_pinta(organizador(), VERDE, "organizador"))
    c = bd.Compound(children=partes)
    c.label = "conceito_b_potinhos"
    return c


@model
def conceito_c_interno():
    """C) Peca interna que sai pela boca: grade de canetas em cima e 2 copinhos de clips embaixo."""
    partes = _bola()
    sobe = 95.0
    org = organizador()
    coluna = b.caixa(-4, 4, 6, 30, 45, b.ALTURA - 8)
    copos = []
    for sx in (-1, 1):
        cp = bd.Pos(sx * 22, 22, 45) * bd.Cylinder(17, 22, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        cp = cp - bd.Pos(sx * 22, 22, 47) * bd.Cylinder(15, 30, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        copos.append(cp)
    peca = bd.Pos(0, 0, sobe) * (org + coluna + copos[0] + copos[1])
    partes.append(_pinta(peca, VERDE, "organizador_com_copinhos"))
    c = bd.Compound(children=partes)
    c.label = "conceito_c_interno"
    return c


if __name__ == "__main__":
    conceito_a_gavetas()
    conceito_b_potinhos()
    conceito_c_interno()
