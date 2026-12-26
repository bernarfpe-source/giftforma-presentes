# /// script
# dependencies = ["opencv-python-headless>=4.8", "numpy"]
# ///
"""Animacao da montagem (GLB): as pecas chegam na ordem do LEIA-ME e terminam na bola completa.

Rodar:     cad run src/animacao.py
Exportar:  cad model export <id> GLB/montagem_animada.glb
O visualizador do text-to-cad toca a animacao do GLB (cad viewer GLB/montagem_animada.glb).
"""
import math

from cad import model
from cad.build123d import animation

import bola

DURACAO = 14.0
ZERO = (0.0, 0.0, 0.0)


def _lado(azimute, dist, dz=0.0):
    """Deslocamento para fora da bola, do lado de um logo."""
    az = math.radians(azimute)
    return (-math.sin(az) * dist, -math.cos(az) * dist, dz)


def _soma(a, b):
    return tuple(x + y for x, y in zip(a, b))


def entra(anim, peca, caminho):
    """`caminho`: [(t, deslocamento), ...]; a peca fica no primeiro deslocamento ate o primeiro t."""
    t0, d0 = caminho[0]
    keys = [(0.0, d0)] if t0 > 0 else []
    anim.channel(peca, path="translation", keys=keys + list(caminho))


def aparece(anim, peca, t):
    """A peca fica invisivel (escala 0) ate a sua vez de entrar."""
    anim.channel(peca, path="scale", keys=[(0.0, 0.0), (t, 1.0)], interpolation="STEP")


@model
def bola_montagem_animada():
    montagem = bola.bola_5_pecas().shape
    montagem.label = "bola_montagem_animada"
    a = math.radians(bola.ANG_APOIO)
    subida_fenda = (0.0, math.cos(a), math.sin(a))      # para cima, ao longo da face de apoio

    alto_bola = (0.0, 0.0, 70.0)   # metade de cima esperando no alto
    meio = (0.0, 0.0, 35.0)        # bola fechada, antes de descer na base
    anim = animation(montagem, "montagem", duration=DURACAO)

    sup = _soma(alto_bola, meio)
    # 2) a metade de cima fecha a bola e a bola desce na base
    for peca in ("corpo_superior", "gomos_superior"):
        entra(anim, peca, [(3.6, sup), (5.0, meio), (6.4, ZERO)])
    for peca in ("corpo_inferior", "gomos_inferior"):
        entra(anim, peca, [(5.0, meio), (6.4, ZERO)])
    # 3) suporte pela frente, encosto descendo pela fenda
    entra(anim, "suporte", [(6.6, (0.0, -90.0, 0.0)), (7.8, ZERO)])
    entra(anim, "apoios_celular", [(7.8, (0.0, 0.0, 40.0)), (8.6, ZERO)])
    entra(anim, "encosto", [(8.6, tuple(100.0 * v for v in subida_fenda)), (9.6, ZERO)])
    # 4) logos Rio Novo e FMF encaixam na frente da bandeja; aro trava o encosto
    logos = [("logo_rio_novo_azul", 9.6), ("logo_rio_novo_verde", 9.9), ("logo_fmf_verde", 10.2),
             ("logo_fmf_azul", 10.4), ("logo_fmf_amarelo", 10.6)]
    for nome, t in logos:
        entra(anim, nome, [(t, (0.0, -45.0, 0.0)), (t + 0.6, ZERO)])
    entra(anim, "aro", [(11.3, (0.0, 0.0, 60.0)), (12.3, ZERO)])
    entra(anim, "organizador", [(12.4, (0.0, 0.0, 70.0)), (13.4, ZERO)])
    for peca, t in [("suporte", 6.5), ("apoios_celular", 7.8), ("encosto", 8.6), ("aro", 11.2),
                    ("organizador", 12.3)] + \
            [(n, t - 0.1) for n, t in logos]:
        aparece(anim, peca, t)
    return montagem


if __name__ == "__main__":
    bola_montagem_animada()
