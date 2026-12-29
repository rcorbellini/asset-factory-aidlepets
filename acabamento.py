"""Da pintura à entrega: tira o fundo, reduz à medida do jogo e monta a folha com as propostas lado a lado.

O recorte e a redução são os mesmos que fizeram os itens do jogo (`oficina/itens/icone.py`)."""

import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OFICINA = ROOT / "oficina"
CREME, TINTA = "#f1e4c4", "#2b2620"


def _icone():
    aqui = os.getcwd()
    sys.path.insert(0, str(OFICINA / "itens"))
    try:
        import icone  # ele entra na oficina para achar os vizinhos

        return icone
    finally:
        os.chdir(aqui)


def recorta(path):
    """a pintura sem o fundo, no tamanho dela"""
    a = np.asarray(Image.open(path).convert("RGB")).copy()
    m = _icone().mascara(a)
    return Image.fromarray(np.dstack([a, (m * 255).astype("uint8")]))


def do_jogo(path, lado):
    """no tamanho em que o jogo mostra, com a linha de fora fechada em um pixel"""
    return _icone().icone(str(path), lado, pedra=False)


def letra(n):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", n)
    except OSError:
        return ImageFont.load_default(n)


def folha(itens, chao=None):
    """itens: [(semente, pintura, no jogo ou None)]. Em cima a pintura; embaixo, a peça no chão da Praça, em três vezes o tamanho do jogo."""
    w0, h0 = itens[0][1].size
    W = {True: 760, False: 420}[w0 > 2 * h0]
    H = round(h0 * W / w0)
    pes = [p.resize((p.width * 3, p.height * 3), Image.NEAREST) for _, _, p in itens if p]
    B = max((p.height for p in pes), default=0) + (36 if pes else 0)
    colunas = 1 if W == 760 else len(itens)
    linhas = -(-len(itens) // colunas)
    tela = Image.new("RGB", (colunas * (W + 14) + 14, linhas * (H + B + 48) + 8), CREME)
    d = ImageDraw.Draw(tela)
    for i, (semente, pintura, peca) in enumerate(itens):
        x, y = 14 + i % colunas * (W + 14), 8 + i // colunas * (H + B + 48)
        d.text((x, y + 4), f"semente {semente}", fill=TINTA, font=letra(24))
        tela.paste(pintura.convert("RGB").resize((W, H), Image.LANCZOS), (x, y + 38))
        if peca:
            g = peca.convert("RGBA").resize((peca.width * 3, peca.height * 3), Image.NEAREST)
            q = (chao or Image.new("RGB", (160, 160), "#b9b38c")).resize((480, 480), Image.NEAREST).resize((max(W, 480), max(B, 480)), Image.NEAREST)
            q = q.crop((0, 0, W, B)).convert("RGBA")
            q.alpha_composite(g, ((W - g.width) // 2, max(0, (B - g.height) // 2)))
            tela.paste(q.convert("RGB"), (x, y + 38 + H))
    return tela
