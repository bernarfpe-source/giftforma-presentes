# /// script
# dependencies = ["opencv-python-headless>=4.8", "numpy"]
# ///
"""Bola porta-celular + porta-canetas (brinde Rio Novo / FMT), no formato do mockup
(referencias/mockup-original.jpg): bola de futebol mais larga que a base, boca larga no topo,
canal na frente forrado por uma moldura verde onde o celular apoia, bandeja branca com duas
orelhas e emblema de bola, base verde baixa, logos rentes nos lados.

Pecas, cada uma de uma cor, impressas separadas (impressora de um bico, FDM, PLA), sem suporte:
  1) corpo_inferior / corpo_superior - a bola em duas metades (ressalto + canal);
  2) encosto   - moldura em U do canal do celular; a nervura de tras desce pela fenda da bola;
  3) suporte   - bandeja do celular (orelhas, vao no meio); entra no recorte da base;
  4) aro       - anel fino da boca; trava o encosto por cima;
  5) base      - disco de 120 mm; a bola assenta no rebaixo dela.
  + logos de encaixar, rentes a superficie da bola, colocados POR DENTRO da metade de cima antes
    de fechar a bola (uma plaquinha atras segura cada um): logo_rio_novo_azul (rio),
    logo_rio_novo_verde (letras), logo_fmf_verde/azul/branco/amarelo (escudo da FMF: metades + insertos);
  + emblema_bola - disco da frente da bandeja (branco, pentagono preto: troca de filamento a 2,0 mm).

Montagem: base -> metades da bola (com os logos) -> suporte no recorte da base -> encosto descendo
pela fenda ate o canal do suporte -> aro.
Folga de encaixe: FOLGA por lado (0,2 mm).

Rodar:      cad run src/bola.py
Exportar:   cad run src/exportar.py   (um 3MF por peca, ja deitada para imprimir, e o STEP da montagem)
Check:      cad model dfm "$ID" --process printing --technology fdm --material pla

Milimetros, +Z para cima, a FRENTE (onde fica o celular) e -Y.
"""
import math
import os

import build123d as bd
from cad import model
from cad.build123d import memo

AQUI = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ PARAMETROS
R = model.param("raio_bola", 56.0, min=45, max=75, unit="mm")
PAREDE = model.param("parede", 3.0, min=2, max=5, unit="mm")
ANG_APOIO = model.param("inclinacao_celular", 70.0, min=55, max=86, unit="deg")
CANAL_LARG = model.param("largura_canal", 62.0, min=50, max=100, unit="mm")
CELULAR_ESP = model.param("encaixe_celular", 12.0, min=9, max=20, unit="mm")
LOGO_LARG = model.param("largura_logo", 54.0, min=25, max=70, unit="mm")
FOLGA = model.param("folga_encaixe", 0.2, min=0.1, max=0.4, unit="mm")

ALTURA = 110.0        # altura total (topo do aro)
BASE_R = 66.0         # raio da base (132 mm: a parede da frente da base do celular apoia nela)
BASE_H = 8.0          # espessura da base; a bola assenta em cima
ZC = BASE_H + 52.0    # centro da bola
Z_TOPO = ALTURA - 6.0  # corte do topo da bola (o aro tem 6 mm)
Z_CORTE = ZC - 14.0   # divisao entre as duas metades (abaixo dos logos)
RESSALTO_H, RESSALTO_ESP = 3.0, 1.4
Z_FUNDO_CONE = ZC - 22.0
PE_R, PE_H = 17.0, 1.5             # "pe" da bola, entra no rebaixo da base
ENC_ESP = 3.0                      # espessura do encosto (placa verde)
LABIO = 5.0                        # a borda branca do rebaixo fica 5 mm na frente da placa verde
CANAL_MEIO = 54.0                  # largura do rebaixo na "cintura" (o rebaixo e mais largo em cima e embaixo)
SAIA_LARG = 76.0                   # largura embaixo, onde o rebaixo entra na bandeja
Z_OMBRO, Z_CINTURA, Z_SAIA = 78.0, 50.0, 32.0
Z_PRAT, PRAT_ESP = 34.0, 5.0        # prateleira do celular presa embaixo da placa verde (topo, espessura)
PRAT_W, ABA_H, ABA_ESP, VAO_CABO = 44.0, 12.0, 5.0, 24.0   # meia largura, aba acima da prateleira, espessura, vao do cabo
AVENTAL = 0.0                      # (nao usado)
ENC_TOPO_Z = 100.0                 # topo do encosto
PE_ENC_L, PE_ENC_H, PE_ENC_X = 12.0, 3.0, 24.0   # pezinhos do encosto (entram no piso da bandeja)
PISO_Z = 22.0                      # piso da bandeja, onde o celular apoia
BANDEJA_SOBRA = 4.0                # a frente da bandeja fica so 4 mm para fora da curva da bola
BANDEJA_W = 50.0                   # meia largura da bandeja
PONTA_W, PONTA_H = 6.0, 6.0       # pontas levantadas da bandeja (largura, altura acima do piso)
BLOCO_X0, BLOCO_P, BLOCO_H = 14.0, 6.0, 10.0   # blocos verdes: de x = 14 ate a ponta, 7 de fundo, 10 de altura
FRENTE_ESP = 3.0                   # parede da frente da bandeja
EMBLEMA_R, EMBLEMA_ESP = 6.0, 2.0
EMBLEMA_PINO, EMBLEMA_PINO_H = 1.6, 2.0      # pino atras do emblema (encaixe)
GOMO = 1.0           # (usado so no teste de onde cabe gomo)
GOMO_MIN = 1.2       # placa preta do gomo: espessura minima (nos cantos); o fundo do rebaixo e reto
GOMO_REFORCO = 2.5   # reforco por dentro da bola atras de cada rebaixo de gomo
LOGO_FOLGA = 0.15                  # folga dos logos nos furos da bola
LOGO_APOIO = 1.5                   # espessura da plaquinha de tras dos logos
LOGO_AFINA = -0.08                 # mm por lado (negativo engrossa): a 60 mm o traco do desenho tem
                                   # ~1,2 mm, ja perto do minimo de FDM (bico 0,4); nao da para afinar mais
LOGO_SEPARA = 1.35                 # vao minimo entre partes do logo (letras, faixas): parede de bola >= 1 mm
LOGO_SEPARA_RIO = 1.8              # vao entre o rio e o "io" (o rio recua)

LOGOS = [
    dict(nome="rio_novo", arquivo="../logos/rio-novo.png", largura=LOGO_LARG, azimute=110.0, dz=15.0,
         cores={"azul": "#0078C8", "verde": "#2E8B3C", "faixa_verde": "#2E8B3C", "faixa_amarela": "#F2C200"},
         # faixas do mockup por baixo do logo: arcos de um circulo de centro `centro` (mm, em relacao ao
         # centro do logo), raio interno e espessura, de x0 a x1, afinando nas pontas (`ponta` mm)
         faixas=(("faixa_verde", 132.5, 3.5), ("faixa_amarela", 138.0, 3.5)),
         faixas_geo=dict(centro=(0.0, 115.0), x0=-34.0, x1=32.0, ponta=12.0)),
    # FMF (Federacao Mato-grossense de Futebol): escudo oficial em vetor. As metades verde e azul atravessam
    # a bola como os outros logos; as letras brancas e a estrela amarela sao insertos colados em rebaixos na
    # frente das metades. O "MT" pequeno do escudo fica de fora (tracos de 0,4 mm nao imprimem).
    dict(nome="fmf", svg="../logos/fmf-escudo.svg", largura=28.0, azimute=-102.0, dz=11.0,
         cores={"verde": "#218218", "azul": "#24216D", "branco": "#F4F4F2", "amarelo": "#F8BC00"},
         insertos=("branco", "amarelo")),
]

CORES = {"corpo_inferior": "#F4F4F2", "corpo_superior": "#F4F4F2", "encosto": "#2E8B3C",
         "apoios_celular": "#2E8B3C",
         "suporte": "#F4F4F2", "aro": "#F4F4F2", "base": "#2E8B3C",
         "gomos_inferior": "#1A1A1A", "gomos_superior": "#1A1A1A"}

_a = math.radians(ANG_APOIO)
C = bd.Vector(0, 0, ZC)
N = bd.Vector(0, -math.sin(_a), math.cos(_a))      # normal do fundo do canal (frente/cima)
CIMA = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)


def meia_largura_canal(z):
    """Meia largura do rebaixo na altura z: CANAL_LARG em cima, CANAL_MEIO na cintura, SAIA_LARG embaixo."""
    if z >= Z_OMBRO:
        return CANAL_LARG / 2
    if z >= Z_CINTURA:
        t = (Z_OMBRO - z) / (Z_OMBRO - Z_CINTURA)
        return CANAL_LARG / 2 + t * (CANAL_MEIO - CANAL_LARG) / 2
    return CANAL_MEIO / 2


def _tangente_borda():
    """Distancia (do centro, ao longo de N) do plano inclinado que encosta na borda branca do rebaixo:
    o celular apoia ali; a placa verde fica LABIO mm atras (dentro da bola)."""
    d = 0.0
    z = Z_PRAT
    while z <= Z_TOPO:
        x = meia_largura_canal(z)
        q = R ** 2 - x ** 2 - (z - ZC) ** 2
        if q > 0:
            d = max(d, math.sqrt(q) * math.sin(_a) + (z - ZC) * math.cos(_a))
        z += 0.5
    return d


D_BORDA = _tangente_borda()
D_APOIO = D_BORDA - LABIO - ENC_ESP                  # fundo do rebaixo = costas do encosto


# ------------------------------------------------------------------ AJUDANTES
def plano_apoio(recuo=0.0):
    """Plano do fundo do canal do celular; x para a direita, y subindo pela rampa, z = N."""
    return bd.Plane(origin=C + N * (D_APOIO - recuo), x_dir=(1, 0, 0), z_dir=N)


def esfera(r):
    return bd.Pos(*C) * bd.Sphere(r)


def acima(shape, z):
    return bd.split(shape, bd.Plane.XY.offset(z), keep=bd.Keep.TOP)


def abaixo(shape, z):
    return bd.split(shape, bd.Plane.XY.offset(z), keep=bd.Keep.BOTTOM)


def atras_da_face(shape, recuo=0.0):
    return bd.split(shape, plano_apoio(recuo), keep=bd.Keep.BOTTOM)


def cilindro(r, z0, z1, x=0.0, y=0.0):
    return bd.Pos(x, y, z0) * bd.Cylinder(r, z1 - z0, align=CIMA)


def cone(r0, r1, z0, z1):
    return bd.Pos(0, 0, z0) * bd.Cone(r0, r1, z1 - z0, align=CIMA)


def anel(r0, r1, z0, z1):
    return cilindro(r1, z0, z1) - cilindro(r0, z0 - 1, z1 + 1)


def caixa(x0, x1, y0, y1, z0, z1, raio=0.0):
    b = bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)
    return bd.fillet(b.edges().filter_by(bd.Axis.Z), raio) if raio else b


def r_esfera_em(r, z):
    return math.sqrt(max(r ** 2 - (z - ZC) ** 2, 0.0))


def y_local(z):
    """Coordenada y no plano do canal da altura z."""
    return (z - (C + N * D_APOIO).Z) / math.sin(_a)


def perfil_canal(mais_lado=0.0):
    """Contorno do rebaixo no plano do encosto (x para a direita, y subindo pela rampa): largo em cima,
    cintura no meio; aberto em cima (o celular passa) e fechado embaixo, na prateleira do celular."""
    zs = [ALTURA + 80, Z_OMBRO, Z_CINTURA, Z_PRAT - PRAT_ESP]
    meia = [(meia_largura_canal(z), y_local(z)) for z in zs]
    pts = meia + [(-x, y) for x, y in reversed(meia)]
    f = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 0) for x, y in pts], close=True))
    dobras = [v for v in f.vertices() if v.Y < y_local(Z_OMBRO) + 1]
    f = bd.fillet(dobras, 5.0)
    return bd.offset(f, mais_lado) if mais_lado else f


def canal(mais_lado=0.0, mais_fundo=0.0):
    """O rebaixo do celular: tudo na frente do fundo do rebaixo, dentro do contorno.
    `mais_lado` alarga para os lados e `mais_fundo` recua o fundo (para as paredes e folgas)."""
    b = bd.extrude(bd.Pos(0, 0, -mais_fundo) * perfil_canal(mais_lado), 300 + mais_fundo, dir=(0, 0, 1))
    return plano_apoio().location * b


def boca():
    """Teto conico (45 graus) da cavidade ate a boca: (z_c, raio em z_c, raio da boca)."""
    z_c = Z_TOPO - 10.0
    r_c = r_esfera_em(R - PAREDE, z_c)
    return z_c, r_c, r_c - (Z_TOPO - z_c)


def _encosta(a, b):
    x = a & b
    return x is not None and x.volume > 1e-3


def _maior(shape):
    return sorted(shape.solids(), key=lambda s: s.volume, reverse=True)[0]


def _une(xs):
    s = xs[0]
    for x in xs[1:]:
        s = s + x
    return s


# ------------------------------------------------------------------ GOMOS (icosaedro truncado)
def direcoes_pentagonos():
    phi = (1 + 5 ** 0.5) / 2
    vs = []
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            vs += [bd.Vector(0, s1, s2 * phi), bd.Vector(s1, s2 * phi, 0), bd.Vector(s2 * phi, 0, s1)]
    # giro do padrao escolhido para deixar o maximo de gomos a vista, longe dos logos, do canal e da emenda
    m = ((-0.20944, -0.01161, 0.977753), (0.229388, -0.972609, 0.037588), (0.950534, 0.232157, 0.206367))
    return [bd.Vector(*(r[0] * v.X + r[1] * v.Y + r[2] * v.Z for r in m)).normalized() for v in vs]


def pentagonos(evitar):
    vs = direcoes_pentagonos()
    casca = esfera(R + 1) - esfera(R - GOMO)
    gomos = []
    for v in vs:
        viz = [w for w in vs if 0.4 < v.dot(w) < 0.5]
        cantos = [(v + (w - v) / 3).normalized() for w in viz]
        ref = (cantos[0] - v * cantos[0].dot(v)).normalized()
        perp = v.cross(ref)
        cantos.sort(key=lambda d: math.atan2(d.dot(perp), d.dot(ref)))
        perto = bd.Wire.make_polygon([C + d * 2 for d in cantos], close=True)
        longe = bd.Wire.make_polygon([C + d * (R * 1.3) for d in cantos], close=True)
        g = bd.Solid.make_loft([perto, longe]) & casca
        if not any(_encosta(g, e) for e in evitar):
            gomos.append(g)
    return gomos


def gomos_escolhidos():
    """(direcao do centro, 5 cantos) de cada gomo que cabe na bola (longe dos logos e da emenda)."""
    vs = direcoes_pentagonos()
    casca = esfera(R + 1) - esfera(R - GOMO)
    evitar = _evitar_gomos()
    saida = []
    for v in vs:
        viz = [w for w in vs if 0.4 < v.dot(w) < 0.5]
        cantos = [(v + (w - v) / 3).normalized() for w in viz]
        ref = (cantos[0] - v * cantos[0].dot(v)).normalized()
        perp = v.cross(ref)
        cantos.sort(key=lambda d: math.atan2(d.dot(perp), d.dot(ref)))
        perto = bd.Wire.make_polygon([C + d * 2 for d in cantos], close=True)
        longe = bd.Wire.make_polygon([C + d * (R * 1.3) for d in cantos], close=True)
        g = bd.Solid.make_loft([perto, longe]) & casca
        if not any(_encosta(g, e) for e in evitar):
            saida.append((v, cantos))
    return saida


def _pentagono_plano(v, cantos, mais=0.0):
    """O pentagono do gomo no plano do fundo reto do rebaixo (perpendicular a v), e a distancia do plano."""
    d_b = R * min(d.dot(v) for d in cantos) - GOMO_MIN
    pts = [C + d * (d_b / d.dot(v)) for d in cantos]
    f = bd.Face(bd.Wire.make_polygon(pts, close=True))
    return (bd.offset(f, mais) if mais else f), d_b


GOMO_PINO_R, GOMO_PINO_H = 2.0, 2.2   # pino atras da placa do gomo (encaixe no furo da bola)


def _fora():
    return abaixo(acima(esfera(R), BASE_H), Z_TOPO) - canal(FOLGA)


def _gomo_inteiro(v, cantos):
    """O gomo aparece inteiro (nao e cortado pelo rebaixo, pela boca ou pela base): leva pino."""
    f, d_b = _pentagono_plano(v, cantos)
    cheio = bd.extrude(f, R + 3 - d_b, dir=v) & esfera(R)
    corte = cheio & _fora()
    return corte is not None and corte.volume > 0.97 * cheio.volume


def pino_gomo(v, cantos, folga=0.0):
    """Pino que sai do fundo do rebaixo (faz parte da bola) e entra no furo da placa preta."""
    _, d_b = _pentagono_plano(v, cantos)
    base = bd.Plane(origin=C + v * (d_b - 0.5), z_dir=v)
    return base.location * bd.Cylinder(GOMO_PINO_R + folga, GOMO_PINO_H + 0.5 + folga, align=CIMA)


def placa_gomo(v, cantos):
    """Placa preta de encaixe: fundo reto com furo para o pino da bola, topo na curva da bola."""
    f, d_b = _pentagono_plano(v, cantos)
    _, _, r_boca = boca()
    p = (bd.extrude(f, R + 3 - d_b, dir=v) & esfera(R)) - cilindro(r_boca + 6.0, Z_TOPO - 6.0, Z_TOPO + 10)
    return p - pino_gomo(v, cantos, FOLGA) if _gomo_inteiro(v, cantos) else p


def rebaixo_gomo(v, cantos):
    f, d_b = _pentagono_plano(v, cantos, FOLGA)
    return bd.extrude(f, R + 5 - d_b, dir=v)


def reforco_gomo(v, cantos):
    """Material extra por dentro, atras do rebaixo: a parede da bola nao fica fina."""
    f, d_b = _pentagono_plano(v, cantos, 3.0)
    r = bd.extrude(bd.Pos(*(-v * GOMO_REFORCO)) * f, GOMO_REFORCO + 4.0, dir=v) & esfera(R - 0.3)
    r = abaixo(acima(r, BASE_H), Z_TOPO - 6.0)          # nao entra na espiga do aro nem passa da bola
    return r - cilindro(R + 2, Z_CORTE - RESSALTO_H - 2.5, Z_CORTE + 2.5)


COSTURA_L, COSTURA_P = 1.0, 0.7   # costuras da bola: sulcos de 1 mm de largura e 0,7 mm de fundo


@memo
def costuras():
    """As costuras da bola (as 90 arestas do icosaedro truncado: em volta dos gomos pretos e entre os
    hexagonos brancos), gravadas na superficie. Longe dos logos."""
    vs = direcoes_pentagonos()
    cantos_de = {}
    arestas = []
    for i, v in enumerate(vs):
        viz = [w for w in vs if 0.4 < v.dot(w) < 0.5]
        cs = [(v + (w - v) / 3).normalized() for w in viz]
        ref = (cs[0] - v * cs[0].dot(v)).normalized()
        perp = v.cross(ref)
        cs.sort(key=lambda d: math.atan2(d.dot(perp), d.dot(ref)))
        arestas += [(cs[k], cs[(k + 1) % 5]) for k in range(5)]          # contorno do pentagono
        for w in viz:                                                    # aresta so de hexagonos
            j = next(k for k, u in enumerate(vs) if (u - w).length < 1e-9)
            if i < j:
                arestas.append(((v + (w - v) / 3).normalized(), (w + (v - w) / 3).normalized()))
    casca = esfera(R + 1) - esfera(R - COSTURA_P)
    cunhas = []
    for a, b in arestas:
        f = bd.Face(bd.Wire.make_polygon([C, C + a * (R * 1.3), C + b * (R * 1.3)], close=True))
        cunhas.append(bd.extrude(f, COSTURA_L / 2, both=True))
    sulcos = bd.Compound(cunhas).fuse() & casca
    for i in range(len(LOGOS)):
        sulcos = sulcos - no_lugar(i, geometria_logo(i)[3])
    # na emenda das metades o encaixe por dentro deixaria a parede fina: ali a costura e a propria emenda
    return sulcos - cilindro(R + 2, Z_CORTE - RESSALTO_H - 1.5, Z_CORTE + 1.0)


# ------------------------------------------------------------------ LOGO (vetoriza o PNG por cor)
def mascara_faixa(forma, px_mm, centro, r_in, esp, x0, x1, ponta):
    """Faixa em arco (por baixo do centro), afinando ate zero nas pontas, como um swoosh."""
    import numpy as np

    alt, larg = forma
    yy, xx = np.mgrid[0:alt, 0:larg]
    X = (xx - larg / 2) / px_mm
    Y = (alt / 2 - yy) / px_mm
    d = np.hypot(X - centro[0], Y - centro[1])
    t = esp * np.clip(np.minimum((X - x0) / ponta, (x1 - X) / ponta), 0.0, 1.0)
    return (d >= r_in) & (d <= r_in + t) & (Y < centro[1])


def separa_partes(mascaras, px_mm, vao):
    """Cada parte solta (cada letra, o pingo do i, o rio, cada faixa) fica a pelo menos `vao` mm das
    outras: a parede de bola entre dois furos nao fica fina e as letras nao se juntam. As partes vao da
    menor para a maior, e quem recua e a maior (o pingo do i fica inteiro; a haste encurta)."""
    import cv2
    import numpy as np

    partes = []                     # (area, cor, mascara da parte)
    for cor, m in mascaras.items():
        n, rotulos = cv2.connectedComponents(m)
        for i in range(1, n):
            p = (rotulos == i).astype(np.uint8) * 255
            partes.append((int(np.count_nonzero(p)), cor, p))
    partes.sort(key=lambda t: t[0])
    saida = {c: np.zeros_like(m) for c, m in mascaras.items()}
    ja = None
    for _, cor, m in partes:
        if ja is not None:
            m = m & ~_morf(ja, "dilata", vao, px_mm)
        saida[cor] |= m
        ja = m.copy() if ja is None else (ja | m)
    return saida


def mascaras_do_logo(caminho, largura_mm, faixas=(), faixas_geo=None):
    """Mascaras (pixels) de cada cor do logo (e das faixas), imprimiveis:
      - letras (verde) afinadas (ou engrossadas, se negativo) LOGO_AFINA mm de cada lado;
      - o rio (azul) recortado a LOGO_SEPARA_RIO mm das letras (as letras ficam inteiras);
      - toda parte solta a pelo menos LOGO_SEPARA mm das outras (nada se junta);
      - o que ficar mais fino que 0,8 mm tirado.
    Devolve (mascaras, px por mm, largura, altura em px)."""
    import cv2
    import numpy as np

    img = cv2.imread(caminho, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(caminho)
    if img.ndim == 3 and img.shape[2] == 4:
        alfa = img[:, :, 3:4] / 255.0
        img = (img[:, :, :3] * alfa + 255 * (1 - alfa)).astype(np.uint8)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = (hsv[:, :, i].astype(int) for i in range(3))
    colorido = (s > 70) & (v > 50)
    cru = {"azul": colorido & (h >= 90) & (h <= 130), "verde": colorido & (h >= 35) & (h < 90)}
    alt, larg = img.shape[:2]
    px_mm = larg / largura_mm
    # margem em volta (cabe as faixas e as dilatacoes nao batem na borda da imagem)
    pad = int((30 if faixas else 4) * px_mm)
    ms = {c: np.pad(m.astype(np.uint8) * 255, pad) for c, m in cru.items()}
    alt, larg = alt + 2 * pad, larg + 2 * pad
    ms = {c: _morf(m, "abre", 0.15, px_mm) for c, m in ms.items()}          # tira o ruido do PNG
    k = int(round(abs(LOGO_AFINA) * px_mm))
    if k:
        el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))
        ms["verde"] = (cv2.erode if LOGO_AFINA > 0 else cv2.dilate)(ms["verde"], el)
    ms["azul"] = ms["azul"] & ~_morf(ms["verde"], "dilata", LOGO_SEPARA_RIO, px_mm)
    for nome, r_in, esp in faixas:
        g = faixas_geo
        f = mascara_faixa((alt, larg), px_mm, g["centro"], r_in, esp, g["x0"], g["x1"], g["ponta"])
        ms[nome] = f.astype(np.uint8) * 255
    ms = separa_partes(ms, px_mm, LOGO_SEPARA)
    ms = {c: _morf(m, "abre", 0.4, px_mm) for c, m in ms.items()}   # tira o mais fino que 0,8 mm
    return ms, px_mm, larg, alt


def _morf(m, op, mm, px_mm):
    """Operacao morfologica com um disco de raio `mm`: dilata, abre (tira o mais fino que 2*mm) ou
    fecha (junta o que esta a menos de 2*mm)."""
    import cv2

    r = max(1, int(round(mm * px_mm)))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    if op == "dilata":
        return cv2.dilate(m, k)
    return cv2.morphologyEx(m, cv2.MORPH_OPEN if op == "abre" else cv2.MORPH_CLOSE, k)


def faces_da_mascara(m, escala, larg, alt):
    import cv2

    conts, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)

    def wire(c):
        c = cv2.approxPolyDP(c, 0.8, True).reshape(-1, 2)
        pts = [bd.Vector((x - larg / 2) * escala, (alt / 2 - y) * escala, 0) for x, y in c]
        return bd.Wire.make_polygon(pts, close=True) if len(pts) >= 3 else None

    faces = []
    if hier is None:
        return faces
    for i, c in enumerate(conts):
        if hier[0][i][3] != -1 or cv2.contourArea(c) < 12:
            continue
        furos, j = [], hier[0][i][2]
        while j != -1:
            if cv2.contourArea(conts[j]) >= 6:
                furos.append(conts[j])
            j = hier[0][j][0]
        w = wire(c)
        if w is not None:
            faces.append(bd.Face(w, [f for f in (wire(h) for h in furos) if f is not None]))
    return faces


@memo
def desenho_do_logo(arquivo, largura, faixas=(), faixas_geo=None):
    """Faces 2D (no plano XY, centradas) do logo: as formas de cada cor, a plaquinha de apoio de cada
    cor e o furo na bola. Tudo feito nas mascaras (pixels), sem lascas finas:
      - plaquinha: o contorno da cor + LOGO_APOIO; numa cor de varias partes soltas (as letras), o
        retangulo delas + LOGO_APOIO (junta as letras); cada uma desvia das colunas das outras cores (0,6 mm) e das
        plaquinhas anteriores (0,3 mm), e perde o que ficar mais fino que 1,1 mm;
      - furo: a peca + LOGO_FOLGA, com os cantos estreitos fechados; a peca preenche o furo."""
    import cv2
    import numpy as np

    caminho = os.path.normpath(os.path.join(AQUI, arquivo))
    ms, px, larg, alt = mascaras_do_logo(caminho, largura, faixas, faixas_geo)
    ms = {c: m for c, m in ms.items() if m.any()}
    esc = 1.0 / px
    # pecas: nada fino demais (letras >= 1,1 mm, rio e faixas >= 1,3 mm)
    ms = {c: _morf(m, "abre", 0.55 if c == "verde" else 0.65, px) for c, m in ms.items()}
    # furo na bola: a peca + folga, fechando os cantos estreitos (< 1 mm) entre tracos, onde a bola
    # terminaria numa ponta fina. As partes estao a LOGO_SEPARA uma da outra: os furos nao se juntam.
    uniao = np.zeros_like(next(iter(ms.values())))
    for m in ms.values():
        uniao |= m
    furo = _morf(_morf(uniao, "dilata", LOGO_FOLGA, px), "fecha", 0.5, px)
    # a peca final preenche o furo (cada pixel para a cor mais proxima), menos a folga: sem vao aparente
    nomes = list(ms)
    dist = np.stack([cv2.distanceTransform(255 - ms[c], cv2.DIST_L2, 3) for c in nomes])
    mais_perto = np.argmin(dist, axis=0)
    r = max(1, int(round(LOGO_FOLGA * px)))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    # (a limpeza de novo tira os bicos finos do preenchimento; a peca limpa de antes fica inteira)
    ms = {c: _morf(cv2.erode(((furo > 0) & (mais_perto == i)).astype(np.uint8) * 255, k) | ms[c],
                   "abre", 0.55 if c == "verde" else 0.65, px)
          for i, c in enumerate(nomes)}
    apoios = {}
    for cor, m in ms.items():
        partes = cv2.connectedComponents(m)[0] - 1
        if not apoios or partes == 1:   # uma peca so: plaquinha no proprio contorno
            a = _morf(m, "dilata", LOGO_APOIO, px)
        else:
            x, y, w, h = cv2.boundingRect(m)
            a = np.zeros_like(m)
            a[y:y + h, x:x + w] = 255
            a = _morf(a, "dilata", LOGO_APOIO, px)
        for outra, mo in ms.items():
            if outra != cor:
                a = a & ~_morf(mo, "dilata", 0.6, px)
        for ap in apoios.values():
            a = a & ~_morf(ap, "dilata", 0.3, px)
        apoios[cor] = _morf(a, "abre", 0.55, px) | m   # sem tiras finas (< 1,1 mm)
    return {
        "formas": {c: faces_da_mascara(m, esc, larg, alt) for c, m in ms.items()},
        "apoios": {c: faces_da_mascara(a, esc, larg, alt) for c, a in apoios.items()},
        "furo": faces_da_mascara(furo, esc, larg, alt),
    }


INSERTO = 1.6     # espessura minima dos insertos do escudo (letras e estrela), abaixo da superficie
INSERTO_FOLGA = 0.05   # letras e estrela do escudo entram sob pressao (encaixe, sem cola)


def _svg_poligonos(caminho):
    """{id do grupo: [lista de poligonos de cada <path>]} de um SVG simples (M, H, V, L, Q, Z absolutos).
    Cada poligono e uma lista de (x, y) nas unidades do SVG; uma curva Q vira 8 segmentos."""
    import re
    import xml.etree.ElementTree as ET

    raiz = ET.parse(caminho).getroot()
    ns = "{http://www.w3.org/2000/svg}"
    vb = [float(v) for v in raiz.get("viewBox").split()]
    grupos = {}
    for g in raiz.iter(ns + "g"):
        caminhos = []
        for p in g.iter(ns + "path"):
            toks = re.findall(r"[MHVLQZ]|-?\d+(?:\.\d+)?", p.get("d"))
            polis, atual, x, y, i, cmd = [], [], 0.0, 0.0, 0, None
            while i < len(toks):
                t = toks[i]
                if t in "MHVLQZ":
                    cmd = t
                    i += 1
                    if cmd == "Z":
                        if atual:
                            polis.append(atual)
                        atual = []
                    continue
                if cmd == "M":
                    if atual:
                        polis.append(atual)
                    x, y = float(toks[i]), float(toks[i + 1]); i += 2
                    atual = [(x, y)]
                    cmd = "L"
                elif cmd == "L":
                    x, y = float(toks[i]), float(toks[i + 1]); i += 2
                    atual.append((x, y))
                elif cmd == "H":
                    x = float(toks[i]); i += 1
                    atual.append((x, y))
                elif cmd == "V":
                    y = float(toks[i]); i += 1
                    atual.append((x, y))
                elif cmd == "Q":
                    cx, cy, x1, y1 = (float(v) for v in toks[i:i + 4]); i += 4
                    for k in range(1, 9):
                        t_ = k / 8
                        atual.append(((1 - t_) ** 2 * x + 2 * (1 - t_) * t_ * cx + t_ ** 2 * x1,
                                      (1 - t_) ** 2 * y + 2 * (1 - t_) * t_ * cy + t_ ** 2 * y1))
                    x, y = x1, y1
            if atual:
                polis.append(atual)
            caminhos.append(polis)
        grupos[g.get("id")] = caminhos
    return grupos, vb


def _face(pontos):
    pts = []
    for p in pontos:
        if not pts or (abs(p[0] - pts[-1][0]) > 1e-6 or abs(p[1] - pts[-1][1]) > 1e-6):
            pts.append(p)
    if abs(pts[0][0] - pts[-1][0]) < 1e-6 and abs(pts[0][1] - pts[-1][1]) < 1e-6:
        pts.pop()
    return bd.Face(bd.Wire.make_polygon([bd.Vector(px, py, 0) for px, py in pts], close=True))


@memo
def desenho_svg(arquivo, largura):
    """Escudo em vetor: {"verde": face, "azul": face, "branco": [faces], "amarelo": [faces]}, em mm,
    centrado. As metades ficam a 2 x LOGO_FOLGA uma da outra, na linha do meio do escudo."""
    caminho = os.path.normpath(os.path.join(AQUI, arquivo))
    grupos, vb = _svg_poligonos(caminho)
    esc = largura / vb[2]
    cx, cy = vb[0] + vb[2] / 2, vb[1] + vb[3] / 2

    def mm(poli):
        return [((px - cx) * esc, (cy - py) * esc) for px, py in poli]

    verde = _face(mm(grupos["verde"][0][0]))
    azul = _face(mm(grupos["azul"][0][0]))
    meio = (249.0 - cx) * esc
    grande = 4 * largura
    esq = bd.Pos(meio - LOGO_FOLGA - grande / 2, 0) * bd.Rectangle(grande, grande)
    dir_ = bd.Pos(meio + LOGO_FOLGA + grande / 2, 0) * bd.Rectangle(grande, grande)
    branco = [_face(mm(p)) for p in grupos["branco"][0]]        # o 2o caminho ("MT") fica de fora
    amarelo = [_face(mm(p)) for p in grupos["amarelo"][0]]
    return {"verde": (verde & esq).faces()[0], "azul": (azul & dir_).faces()[0],
            "branco": branco, "amarelo": amarelo, "inteiras": [verde, azul], "meio": meio}


def escudo(w, h):
    pts = [(-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 8), (0, -h / 2), (-w / 2, -h / 8)]
    f = bd.Face(bd.Wire.make_polygon([bd.Vector(x, y, 0) for x, y in pts], close=True))
    return bd.fillet(f.vertices(), 3.0)


# ------------------------------------------------------------------ LOGOS DE ENCAIXAR
# Cada logo e montado no plano lateral dele (z local = para fora da bola). A parede da bola tem um
# reforco por dentro com face plana a d_in do centro; as formas do logo atravessam a parede (furos) e
# as pecas do logo sao: colunas com o topo rente a esfera + uma plaquinha de apoio por tras.
def plano_lateral(azimute, dz):
    az = math.radians(azimute)
    u = bd.Vector(-math.sin(az), -math.cos(az), 0)     # para fora da bola
    tx = bd.Vector(0, 0, 1).cross(u)                    # da esquerda para a direita de quem olha
    return bd.Plane(origin=C + bd.Vector(0, 0, dz), x_dir=tx, z_dir=u)


def camadas_do_logo(lg):
    """{"formas": {cor: faces}, "apoios": {cor: faces}, "furo": faces} no plano do logo."""
    if "svg" in lg:
        d = desenho_svg(lg["svg"], lg["largura"])
        meio, grande = d["meio"], 4 * lg["largura"]
        esq = bd.Pos(meio - 2 * LOGO_FOLGA - grande / 2, 0) * bd.Rectangle(grande, grande)
        dir_ = bd.Pos(meio + 2 * LOGO_FOLGA + grande / 2, 0) * bd.Rectangle(grande, grande)
        return {"formas": {"verde": [d["verde"]], "azul": [d["azul"]]},
                "apoios": {"verde": (bd.offset(d["verde"], LOGO_APOIO) & esq).faces(),
                           "azul": (bd.offset(d["azul"], LOGO_APOIO) & dir_).faces()},
                "furo": [bd.offset(f, LOGO_FOLGA) for f in d["inteiras"]]}
    if "escudo" in lg:
        e = escudo(*lg["escudo"])
        return {"formas": {"escudo": [e]}, "apoios": {"escudo": [bd.offset(e, LOGO_APOIO)]},
                "furo": [bd.offset(e, LOGO_FOLGA)]}
    return desenho_do_logo(lg["arquivo"], lg["largura"], lg.get("faixas", ()), lg.get("faixas_geo"))


def caixa_2d(faces, mais=0.0):
    bb = bd.Compound(faces).bounding_box()
    return (bd.Pos(bb.center().X, bb.center().Y) *
            bd.RectangleRounded(bb.size.X + 2 * mais, bb.size.Y + 2 * mais, 2.0 + mais))


def _ext(face_ou_sketch, z0, z1):
    # direcao fixa (+z): a normal de uma face depende do sentido do contorno
    return bd.extrude(bd.Pos(0, 0, z0) * face_ou_sketch, z1 - z0, dir=(0, 0, 1))


@memo
def geometria_logo(i):
    """(pecas locais por cor, furos locais, reforco local, area a evitar local, d_in)."""
    lg = LOGOS[i]
    camadas = camadas_do_logo(lg)
    formas = camadas["formas"]
    todas = [f for fs in formas.values() for f in fs]
    bb = bd.Compound(todas).bounding_box()
    # canto mais longe do centro da bola (o desenho pode nao estar centrado: as faixas ficam embaixo)
    x2 = max(bb.min.X ** 2, bb.max.X ** 2) + 8 * max(abs(bb.min.X), abs(bb.max.X)) + 16
    y2 = max((bb.min.Y + lg["dz"] - 4) ** 2, (bb.max.Y + lg["dz"] + 4) ** 2)
    d_in = math.sqrt(R ** 2 - x2 - y2) - 4.0
    esf = bd.Pos(0, -lg["dz"], 0) * bd.Sphere(R)       # a esfera da bola, no plano do logo
    pecas = {}
    for cor, fs in formas.items():
        apoio = _une([_ext(a, d_in - LOGO_APOIO, d_in) for a in camadas["apoios"][cor]])
        colunas = _une([_ext(f, d_in - LOGO_APOIO, R + 2) for f in fs]) & esf
        pecas[cor] = apoio + colunas
    if lg.get("insertos"):
        # letras e estrela: insertos de fundo reto num rebaixo na frente das metades (cola)
        d = desenho_svg(lg["svg"], lg["largura"])
        todas_ins = [f for c in lg["insertos"] for f in d[c]]
        bi = bd.Compound(todas_ins).bounding_box()
        mais_longe = max((bi.min.X ** 2 + max((bi.min.Y + lg["dz"]) ** 2, (bi.max.Y + lg["dz"]) ** 2)),
                         (bi.max.X ** 2 + max((bi.min.Y + lg["dz"]) ** 2, (bi.max.Y + lg["dz"]) ** 2)))
        z_fundo = math.sqrt(R ** 2 - mais_longe) - INSERTO
        assert z_fundo > d_in + 1.0, (z_fundo, d_in)
        rebaixo = _une([_ext(bd.offset(f, INSERTO_FOLGA), z_fundo, R + 5) for f in todas_ins])
        for cor in list(pecas):
            pecas[cor] = pecas[cor] - rebaixo
        for cor in lg["insertos"]:
            pecas[cor] = _une([_ext(f, z_fundo, R + 2) for f in d[cor]]) & esf
    furos = _une([_ext(f, d_in - 0.5, R + 5) for f in camadas["furo"]])
    reforco = bd.extrude(bd.Pos(0, 0, d_in) * caixa_2d(todas, LOGO_APOIO + 2.5), R - d_in, taper=-44)
    evitar = _ext(caixa_2d(todas, 6.0), 0, R + 5)
    return pecas, furos, reforco, evitar, d_in


def no_lugar(i, shape_local):
    lg = LOGOS[i]
    return plano_lateral(lg["azimute"], lg["dz"]).location * shape_local


def logo_peca(i, cor):
    lg = LOGOS[i]
    s = no_lugar(i, geometria_logo(i)[0][cor])
    s.label = f"logo_{lg['nome']}_{cor}" if cor != "escudo" else f"logo_{lg['nome']}"
    s.color = lg["cores"][cor]
    return s


@model
def logo_rio_novo_azul():
    return logo_peca(0, "azul")


@model
def logo_rio_novo_verde():
    return logo_peca(0, "verde")


@model
def logo_rio_novo_faixa_verde():
    return logo_peca(0, "faixa_verde")


@model
def logo_rio_novo_faixa_amarela():
    return logo_peca(0, "faixa_amarela")


@model
def logo_fmf_verde():
    """Escudo FMF: metade verde."""
    return logo_peca(1, "verde")


@model
def logo_fmf_azul():
    """Escudo FMF: metade azul."""
    return logo_peca(1, "azul")


@model
def logo_fmf_branco():
    """Escudo FMF: letras brancas (insertos)."""
    return logo_peca(1, "branco")


@model
def logo_fmf_amarelo():
    """Escudo FMF: estrela (inserto)."""
    return logo_peca(1, "amarelo")


# ------------------------------------------------------------------ ENCOSTO (placa verde)
def forma_encosto_local(folga=0.0):
    """Placa verde no plano do fundo do rebaixo (z local de 0 a ENC_ESP): o contorno do rebaixo menos a
    folga, topo levemente curvo com cantos arredondados, e dois pinos atras (encaixe no fundo do rebaixo)."""
    f = folga
    y_baixo, y_topo = y_local(Z_PRAT - PRAT_ESP), y_local(ENC_TOPO_Z)
    faixa = bd.Pos(0, (y_baixo + y_topo) / 2 - 150) * bd.Rectangle(300, y_topo - y_baixo + 300)
    arco = bd.Pos(0, y_topo - 400) * bd.Circle(400)                    # topo levemente curvo
    placa = (perfil_canal(f - FOLGA) & faixa & arco).faces()[0]
    cantos = [v for v in placa.vertices() if v.Y > y_topo - 5 and abs(v.X) > 5]   # os dois cantos do topo
    placa = bd.fillet(cantos, 8.0)
    # em cima a placa fica dentro do circulo em que a face da frente corta a bola (embutida, espessura cheia)
    r_frente = math.sqrt((R - 1.0 + f) ** 2 - (D_APOIO + ENC_ESP + f) ** 2)
    y_canto = y_local(Z_OMBRO + 2.0)
    de_cima = bd.Pos(0, y_canto + 150) * bd.Rectangle(300, 300)
    de_baixo = bd.Pos(0, y_canto - 150) * bd.Rectangle(300, 300)
    placa = (placa & de_baixo) + (placa & de_cima & bd.Circle(r_frente))
    placa = placa.faces()[0] if len(placa.faces()) == 1 else bd.Compound(placa.faces()).fuse().faces()[0]
    p = bd.extrude(bd.Pos(0, 0, -f) * placa, ENC_ESP + 2 * f, dir=(0, 0, 1))
    y_pino = y_local(Z_CINTURA + 4.0)
    for sx in (-1, 1):
        p = p + bd.Pos(sx * 18.0, y_pino, -PAREDE - 0.5 - f) * bd.Cylinder(2.5 + f, PAREDE + 0.6 + f, align=CIMA)
    return p


def medidas_prateleira():
    """(y da frente da placa na prateleira, y das costas da aba, y da frente da aba)."""
    y_pf = y_no_encosto(Z_PRAT)
    y_aba = y_pf - LABIO - CELULAR_ESP              # cabe celular com capinha, mesmo o que apoia na borda
    return y_pf, y_aba, y_aba - ABA_ESP


def prateleira(folga=0.0):
    """Base do celular presa embaixo da placa verde: prateleira + aba da frente (vao do cabo no meio) + parede
    que desce ate a base verde (nada em balanco). Frente curva, acompanhando a bola; 2 pinos embaixo."""
    f = folga
    y_pf, y_aba, y_frente = medidas_prateleira()
    z0 = Z_PRAT - PRAT_ESP
    w = PRAT_W + f
    curva = _frente_curva(y_frente, f)                      # tudo atras da frente curva
    dentro_aba = _frente_curva(y_frente + ABA_ESP, -f)      # o que fica atras da aba
    piso = caixa(-w, w, y_frente - 20, y_pf + 6.0, z0 - f, Z_PRAT + f) & curva
    aba = (caixa(-w, w, y_frente - 20, y_pf, BASE_H, Z_PRAT + ABA_H + f) & curva) - dentro_aba
    if not f:
        aba = aba - caixa(-VAO_CABO / 2, VAO_CABO / 2, y_frente - 25, y_pf, Z_PRAT + 2.0, Z_PRAT + ABA_H + 5)
    pinos = _une([caixa(sx * 26.0 - 4.0 - f, sx * 26.0 + 4.0 + f, y_frente + 0.6 - f, y_frente + ABA_ESP - 0.6 + f,
                        BASE_H - 3.0 - f, BASE_H + 0.5) for sx in (-1, 1)])
    return piso + aba + pinos


def forma_encosto(folga=0.0):
    e = plano_apoio().location * forma_encosto_local(folga)
    return acima(e, Z_PRAT - PRAT_ESP - folga) + prateleira(folga)


def forma_encosto_local_recortada():
    """A placa como ela e de fato (recortada pela bola), de volta ao plano dela: para imprimir."""
    return plano_apoio().location.inverse() * forma_encosto()


@model
def encosto():
    """2) Placa verde do celular com a prateleira e a aba presas embaixo; dois pinos atras."""
    e = forma_encosto()
    loc = emblema_plano().location                       # rebaixo e furo do pino do emblema
    e = e - loc * bd.Cylinder(EMBLEMA_R + FOLGA, 2 * EMBLEMA_ESP)
    e = _maior(e - loc * bd.Cylinder(EMBLEMA_PINO + FOLGA, 2 * EMBLEMA_ESP + 2 * EMBLEMA_PINO_H))
    e.label = "encosto"
    return e


# ------------------------------------------------------------------ CORPO
def cavidade():
    z_c, r_c, r_top = boca()
    teto = cone(r_c, r_top - 1.0, z_c, Z_TOPO + 1)
    z_f = BASE_H + PAREDE
    r_b = r_esfera_em(R - PAREDE, Z_FUNDO_CONE)
    r_v = r_b - (Z_FUNDO_CONE - z_f)
    # fundo em "V": parede a 45 graus por fora e um cone (45 graus) no meio; nenhum teto plano
    # quando a metade de baixo imprime de boca para baixo; as canetas apoiam no anel do V
    fundo = cone(r_v, r_b, z_f, Z_FUNDO_CONE + 0.01)
    meio = abaixo(acima(esfera(R - PAREDE), Z_FUNDO_CONE), z_c)
    centro = cone(r_v, 0.0, z_f - 0.01, z_f + r_v)       # o cone do meio inteiro, com ponta
    return fundo + meio + teto - centro - canal(PAREDE, PAREDE)


def oco_do_pe():
    """Por baixo do cone do meio a bola e oca (cone aberto para baixo): menos plastico."""
    z_f = BASE_H + PAREDE
    r_b = r_esfera_em(R - PAREDE, Z_FUNDO_CONE)
    r_v = r_b - (Z_FUNDO_CONE - z_f)
    z_a = z_f + r_v - PAREDE * math.sqrt(2)
    z_0 = BASE_H - PE_H - 0.01
    return cone(z_a - z_0, 0.0, z_0, z_a)


def ressalto(folga=0.0):
    """Anel que desce da metade de cima e entra na de baixo."""
    r0 = r_esfera_em(R - PAREDE, Z_CORTE) - 0.6
    a = anel(r0 - (3.0 if folga else 0.0), r0 + RESSALTO_ESP + folga, Z_CORTE - RESSALTO_H - folga,
             Z_CORTE + (1.0 if folga else 0.0))
    return a - canal(PAREDE + 1.0 - folga, PAREDE + 1.0 - folga)


def _evitar_gomos():
    """Onde nao vai gomo: em volta dos logos e na emenda das metades (o encaixe por dentro deixaria
    a parede fina demais atras do gomo)."""
    evitar = [no_lugar(i, geometria_logo(i)[3]) for i in range(len(LOGOS))]
    evitar.append(cilindro(R + 2, Z_CORTE - RESSALTO_H - 1.5, Z_CORTE + 1.5))
    evitar.append(cilindro(R + 2, Z_TOPO - 10.0, Z_TOPO + 5.0))   # na boca o gomo viraria lasca
    return evitar


@memo
def corpo_inteiro():
    """A bola inteira, com canal, cavidade, logos, gomos e fenda (antes de dividir)."""
    bola = abaixo(acima(esfera(R), BASE_H), Z_TOPO) - canal(FOLGA)
    bola = bola - cavidade()
    for i in range(len(LOGOS)):
        bola = bola + acima(no_lugar(i, geometria_logo(i)[2]) & esfera(R - 0.5), Z_CORTE) - canal(FOLGA)
    bola = bola + cilindro(PE_R, BASE_H - PE_H, BASE_H + 0.5) - oco_do_pe()
    gomos = gomos_escolhidos()
    for v, cantos in gomos:                      # rebaixo de fundo reto para a placa preta de colar
        bola = bola + reforco_gomo(v, cantos)
    bola = bola - canal(FOLGA)
    for v, cantos in gomos:
        bola = bola - rebaixo_gomo(v, cantos)
        if _gomo_inteiro(v, cantos):
            bola = bola + pino_gomo(v, cantos)             # pino de encaixe da placa preta
    for i in range(len(LOGOS)):
        bola = bola - no_lugar(i, geometria_logo(i)[1])
    return bola - costuras() - forma_encosto(FOLGA)      # rasgo da prateleira e furos dos pinos


@model
def corpo_inferior():
    """1a) Metade de baixo da bola."""
    c = _maior(abaixo(corpo_inteiro(), Z_CORTE) - ressalto(FOLGA))
    c.label = "corpo_inferior"
    return c


@model
def corpo_superior():
    """1b) Metade de cima, com o ressalto de encaixe e os furos dos logos."""
    c = _maior(acima(corpo_inteiro(), Z_CORTE) + ressalto())
    c.label = "corpo_superior"
    return c


# ------------------------------------------------------------------ GOMOS PRETOS
@memo
def gomos_na_bola():
    """As placas pretas dos gomos, coladas nos rebaixos (fundo reto, topo rente a bola).
    Impressao: todas juntas, so em preto, sem troca de filamento."""
    fora = abaixo(acima(esfera(R), BASE_H), Z_TOPO) - canal(FOLGA)
    placas = [placa_gomo(v, c) & fora for v, c in gomos_escolhidos()]
    return bd.Compound([s for p in placas if p is not None for s in p.solids() if s.volume > 1.0])


def _gomos(metade, nome):
    g = metade(gomos_na_bola(), Z_CORTE)
    solidos = [x for x in g.solids() if x.volume > 1.0]
    c = bd.Compound(solidos)
    c.label = nome
    c.color = CORES[nome]
    return c


@model
def gomos_inferior():
    """Gomos pretos da metade de baixo."""
    return _gomos(abaixo, "gomos_inferior")


@model
def gomos_superior():
    """Gomos pretos da metade de cima."""
    return _gomos(acima, "gomos_superior")


def placas_gomos_no_prato():
    """Cada placa de gomo deitada pelo fundo reto, lado a lado (para imprimir)."""
    fora = abaixo(acima(esfera(R), BASE_H), Z_TOPO) - canal(FOLGA)
    deitadas, x = [], 0.0
    for v, cantos in gomos_escolhidos():
        p = placa_gomo(v, cantos) & fora
        if p is None or p.volume < 1.0:
            continue
        f, d_b = _pentagono_plano(v, cantos)
        plano = bd.Plane(origin=C + v * d_b, z_dir=v)
        p = plano.location.inverse() * p
        bb = p.bounding_box()
        deitadas.append(bd.Pos(x - bb.min.X, -bb.center().Y, -bb.min.Z) * p)
        x += bb.size.X + 4.0
    return bd.Compound(deitadas)


# ------------------------------------------------------------------ SUPORTE (bandeja em U)
def envoltoria_bola(f):
    """O volume da bola por fora (sem a cavidade), alargado de `f`."""
    return acima(esfera(R + f), BASE_H - PE_H - f) - canal(-f, -f)


def y_no_encosto(z, frente=True):
    """y da face da frente (ou de tras) do encosto na altura z."""
    return (plano_apoio().location * bd.Pos(0, y_local(z), ENC_ESP if frente else 0.0)).position.Y


def pinos_bandeja(folga=0.0):
    """Dois pinos retangulares embaixo da bandeja que entram nos dois encaixes da base (sem cola)."""
    y_bloco, _, y_frente = medidas_suporte()
    y = (y_frente + y_bloco) / 2 + 4.0
    return _une([caixa(sx * 28.0 - 5.0 - folga, sx * 28.0 + 5.0 + folga, y - 2.5 - folga, y + 2.5 + folga,
                       BASE_H - 4.0 - folga, BASE_H + 0.5) for sx in (-1, 1)])


def medidas_suporte():
    """(y das costas dos blocos verdes, y da frente dos blocos, y da frente da bandeja)."""
    y_cel = y_no_encosto(PISO_Z)                # costas de um celular apoiado na placa verde
    y_bloco = y_cel - CELULAR_ESP
    y_bfrente = y_bloco - BLOCO_P
    return y_bloco, y_bfrente, y_bfrente - FRENTE_ESP


def _frente_curva(y_frente, folga=0.0):
    """Frente da bandeja levemente curva (convexa), vista de cima."""
    ra = 110.0
    return bd.Pos(0, y_frente - folga + ra, -50) * bd.Cylinder(ra + folga, 300, align=CIMA)


def bloco_verde(sx, folga=0.0):
    y_bloco, y_bfrente, _ = medidas_suporte()
    x0, x1 = BLOCO_X0 - folga, BANDEJA_W - PONTA_W + folga
    b = caixa(x0, x1, y_bfrente - 12.0, y_bloco + folga, PISO_Z - 2.0 - folga, PISO_Z + BLOCO_H + folga)
    _, _, y_frente = medidas_suporte()
    b = b & _frente_curva(y_frente + FRENTE_ESP, folga)   # frente do bloco na mesma curva da bandeja
    if not folga:
        b = bd.fillet(b.edges().filter_by(bd.Axis.X).group_by(bd.Axis.Z)[-1], 2.0)
    return bd.mirror(b, bd.Plane.YZ) if sx < 0 else b


def emblema_plano():
    """Na frente da parede da base do celular, abaixo da prateleira, no meio."""
    _, _, y_frente = medidas_prateleira()
    return bd.Plane(origin=(0, y_frente, (BASE_H + Z_PRAT - PRAT_ESP) / 2), x_dir=(1, 0, 0), z_dir=(0, -1, 0))


@model
def suporte():
    """3) Bandeja branca em U: piso, pontas levantadas, frente curva com o emblema; por tras ela se curva
    para dentro, acompanhando a bola. Os blocos verdes encaixam em rebaixos do piso."""
    y_bloco, y_bfrente, y_frente = medidas_suporte()
    y_tras = y_no_encosto(PISO_Z, frente=False) + 6.0     # so ate logo atras da placa verde
    y_cel = y_bloco + CELULAR_ESP
    w = BANDEJA_W
    piso = caixa(-w, w, y_frente, y_tras, BASE_H, PISO_Z)
    # pontas baixas nas laterais, da frente ate o celular
    pontas = [caixa(s * w - (PONTA_W if s > 0 else 0), s * w + (PONTA_W if s < 0 else 0),
                    y_frente, y_cel + 2.0, BASE_H, PISO_Z + PONTA_H) for s in (-1, 1)]
    s = piso + pontas[0] + pontas[1]
    s = s & _frente_curva(y_frente)                     # frente curva
    s = s + pinos_bandeja()
    s = s - envoltoria_bola(FOLGA) - forma_encosto(FOLGA) - bloco_verde(1, FOLGA) - bloco_verde(-1, FOLGA)
    s = s - emblema_plano().location * bd.Cylinder(EMBLEMA_R + FOLGA, 2 * EMBLEMA_ESP)
    s = s - emblema_plano().location * bd.Cylinder(EMBLEMA_PINO + FOLGA, 2 * EMBLEMA_ESP + 2 * EMBLEMA_PINO_H)
    s = _maior(s)
    s.label = "suporte"
    return s


@model
def apoios_celular():
    """3b) Os dois blocos verdes da bandeja (o celular apoia atras deles; vao do cabo no meio)."""
    a = bd.Compound(children=[bloco_verde(1), bloco_verde(-1)])
    a.label = "apoios_celular"
    a.color = CORES["apoios_celular"]
    return a


def emblema_local():
    """Disco branco + desenho de bola em relevo (pentagono do meio e cinco gomos cortados na borda)."""
    disco = bd.Pos(0, 0, -EMBLEMA_ESP) * bd.Cylinder(EMBLEMA_R, EMBLEMA_ESP, align=CIMA)
    disco = disco + bd.Pos(0, 0, -EMBLEMA_ESP - EMBLEMA_PINO_H) * bd.Cylinder(EMBLEMA_PINO, EMBLEMA_PINO_H + 0.1, align=CIMA)
    pent = bd.RegularPolygon(2.5, 5)
    borda = bd.Circle(EMBLEMA_R - 0.4)
    for k in range(5):
        a = math.radians(90 + 36 + 72 * k)
        pent = pent + (bd.Pos(5.3 * math.cos(a), 5.3 * math.sin(a)) * bd.Rot(0, 0, 36) * bd.RegularPolygon(2.3, 5))
    desenho = pent & borda
    return disco, bd.extrude(desenho, 0.8)


@model
def emblema_bola():
    """Disco de bola da frente da bandeja: branco com o desenho preto em relevo."""
    disco, pent = emblema_local()
    loc = emblema_plano().location
    d, p = loc * disco, loc * pent
    d.label, d.color = "disco", "#F4F4F2"
    p.label, p.color = "pentagono", "#1A1A1A"
    c = bd.Compound(children=[d, p])
    c.label = "emblema_bola"
    return c


# ------------------------------------------------------------------ ARO E BASE
@model
def aro():
    """4) Anel da boca, com espiga conica; aberto so na frente, onde o celular passa."""
    _, _, r_boca = boca()
    r_int = r_boca - FOLGA - 2.6
    r_ext = r_esfera_em(R, Z_TOPO) + 1.0
    a = cilindro(r_ext, Z_TOPO, ALTURA) - cilindro(r_int, Z_TOPO - 1, ALTURA + 1)
    a = bd.fillet(a.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[-2:], 2.0)
    f = FOLGA * 1.42
    espiga = cone(r_boca + 5.0 - f, r_boca - f, Z_TOPO - 5.0, Z_TOPO) + cilindro(r_boca - f, Z_TOPO - 0.01, Z_TOPO + 0.5)
    espiga = espiga - cilindro(r_int, Z_TOPO - 6, Z_TOPO + 1) - canal(PAREDE + FOLGA, PAREDE + FOLGA)
    a = _maior(a - canal(FOLGA, 0.0) + espiga)
    a.label = "aro"
    return a


def base_centro_y():
    """A base fica um pouco para a frente da bola, para caber a parede da base do celular."""
    _, _, y_frente = medidas_prateleira()
    return min(0.0, y_frente - 3.0 + BASE_R)


@model
def base():
    """5) Disco verde de 120 mm; rebaixo do pe da bola e os dois encaixes retangulares da bandeja."""
    b = cilindro(BASE_R, 0, BASE_H, y=base_centro_y())
    b = bd.fillet(b.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[-1], 3.0)
    b = b - cilindro(PE_R + FOLGA, BASE_H - PE_H - FOLGA, BASE_H + 1)
    b = _maior(b - forma_encosto(FOLGA))           # os 2 encaixes dos pinos da base do celular
    b.label = "base"
    return b


PECAS = [("corpo_inferior", corpo_inferior), ("corpo_superior", corpo_superior),
         ("gomos_inferior", gomos_inferior), ("gomos_superior", gomos_superior), ("encosto", encosto),
         ("aro", aro), ("base", base),
         ("logo_rio_novo_azul", logo_rio_novo_azul), ("logo_rio_novo_verde", logo_rio_novo_verde),
         ("logo_rio_novo_faixa_verde", logo_rio_novo_faixa_verde),
         ("logo_rio_novo_faixa_amarela", logo_rio_novo_faixa_amarela),
         ("logo_fmf_verde", logo_fmf_verde), ("logo_fmf_azul", logo_fmf_azul),
         ("logo_fmf_branco", logo_fmf_branco), ("logo_fmf_amarelo", logo_fmf_amarelo)]


# ------------------------------------------------------------------ MONTAGEM
@model
def bola_5_pecas():
    from bd_materials import plastics
    from bd_materials.processes import fdm

    pla = plastics.pla(process=fdm(layer_height_mm=0.2))
    partes = []
    for nome, m in PECAS:
        s = m().shape
        cor = s.color
        s.label = nome
        s.material = pla            # o material antes da cor: atribuir o material troca a cor
        s.color = CORES.get(nome, cor)
        partes.append(s)
    em = emblema_bola().shape
    for filho in em.children:
        cor = filho.color
        filho.material = pla
        filho.color = cor
    partes.append(em)
    montagem = bd.Compound(children=partes)
    montagem.label = "bola_5_pecas"
    bb = montagem.bounding_box()
    assert abs(bb.max.Z - ALTURA) < 0.5, bb.max.Z
    return montagem


if __name__ == "__main__":
    bola_5_pecas()
