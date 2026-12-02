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


# ------------------------------------------------------------------ D) porta-trecos nos gomos brancos
PT_FACES = ((5, 7, 11), (4, 8, 9))     # os dois hexagonos brancos das laterais, na metade de cima
PT_FUNDO, PT_PAREDE = 24.0, 2.5        # fundo do bolso (mm para dentro da bola) e parede do copinho


def _hexagono(face):
    vs = b.direcoes_pentagonos()
    c = (vs[face[0]] + vs[face[1]] + vs[face[2]]).normalized()
    cantos = []
    for i in face:
        for j in face:
            if i != j:
                cantos.append((vs[i] + (vs[j] - vs[i]) / 3).normalized())
    ref = (cantos[0] - c * cantos[0].dot(c)).normalized()
    perp = c.cross(ref)
    cantos.sort(key=lambda d: math.atan2(d.dot(perp), d.dot(ref)))
    return c, [(d - c * d.dot(c)) * b.R for d in cantos]     # centro e cantos (no plano do hexagono)


def _tronco(c, lat, k0, d0, k1, d1):
    w0 = bd.Wire.make_polygon([b.C + c * d0 + u * k0 for u in lat], close=True)
    w1 = bd.Wire.make_polygon([b.C + c * d1 + u * k1 for u in lat], close=True)
    return bd.Solid.make_loft([w0, w1])


def bolso(face):
    """(vao, copinho): o vao entra pelo gomo branco; o copinho fecha o vao por dentro da bola."""
    c, lat = _hexagono(face)
    vao = _tronco(c, lat, 0.80, b.R + 6, 0.48, b.R - PT_FUNDO)
    k = PT_PAREDE / b.R
    copo = _tronco(c, lat, 0.80 + 2 * k, b.R + 6, 0.48 + 2 * k, b.R - PT_FUNDO - PT_PAREDE)
    return vao, (copo & b.esfera(b.R)) - vao


@model
def conceito_d_porta_trecos():
    """D) Dois gomos brancos das laterais afundam para dentro da bola: dois bolsinhos (clips, borracha, pen drive)."""
    partes = []
    for nome, m in b.PECAS:
        s = m().shape
        if nome in ("corpo_superior", "corpo_inferior"):
            for f in PT_FACES:
                vao, copo = bolso(f)
                s = s - vao + copo
                s = s - vao
        s.label, s.color = nome, b.CORES.get(nome, s.color)
        partes.append(s)
    c = bd.Compound(children=partes)
    c.label = "conceito_d_porta_trecos"
    return c


if __name__ == "__main__":
    conceito_a_gavetas()
    conceito_b_potinhos()
    conceito_c_interno()
    conceito_d_porta_trecos()
