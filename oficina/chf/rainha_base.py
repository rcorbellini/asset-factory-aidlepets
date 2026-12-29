"""a base da Rainha com doze joias certas na roda: tira as que a pintura pôs e devolve doze, à mesma distância, com a haste de ouro de cada uma. uso: rainha_base.py PINTURA SAIDA"""
import sys; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
CX, CY, RX, RY = 333, 215, 185, 163  # o aro da roda
ANG = [-110 + 20 * i for i in range(12)]
def ponto(g, k=1.0): a = np.radians(g); return CX + RX * k * np.sin(a), CY - RY * k * np.cos(a)
JOIA = [ponto(g, 1.075) for g in ANG]
def raio(shape): yy, xx = np.mgrid[:shape[0], :shape[1]]; return ((xx - CX) / RX) ** 2 + ((yy - CY) / RY) ** 2
def base(f, corpo):  # `corpo`: o polígono do que fica na frente da roda (a cabeça, o peito, os braços)
    im = Image.open(f).convert('RGB'); a = np.array(im); bg = np.median(a[:10].reshape(-1, 3), 0).astype('uint8'); r = raio(a.shape); g = Image.new('L', im.size); ImageDraw.Draw(g).polygon(corpo, fill=255); frente = np.array(g) > 0
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    joia = a[14:78, 306:354].copy(); jm = (np.abs(joia.astype(int) - bg).sum(2) > 60); jm = ndi.binary_fill_holes(jm); jm[50:] = False  # a joia do alto, com a ponta de ouro
    fora = (r > 1.075) & (yy < 330) & ~frente; a[fora] = bg  # some tudo o que passa do aro
    return a, bg, frente, joia, jm
if __name__ == '__main__':
    im = Image.open(sys.argv[1]).convert('RGB'); g = ImageDraw.Draw(im)
    for k in (.93, 1.0, 1.075, 1.2): g.ellipse((CX - RX * k, CY - RY * k, CX + RX * k, CY + RY * k), outline=(0, 255, 0))
    for x, y in JOIA: g.ellipse((x - 14, y - 14, x + 14, y + 14), outline=(255, 255, 0), width=2)
    im.resize((1280, 1280), 0).crop((0, 0, 1280, 900)).save(sys.argv[2])
