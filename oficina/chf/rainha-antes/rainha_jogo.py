"""a Rainha das Doze em camadas, no pixel do jogo: o corpo com a roda, o arco da frente da enroscada, os braços e os pescoços dos filhos (o da frente e os de trás).
A tela de tudo é a do corpo (640 x 640): o pescoço r108/r112 entra deslocado de (180, -86)"""
import sys, os, json; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from corta import fina, paleta, TINTA
from monta import reduz
K = 2.9; DX, DY = 180, -86
CORPO = 'r105/rainha4-I_64.png'
def abre(f): return Image.open(f).convert('RGB')
def curva(x, cx=333, cy=478, a=166, b=50): t = np.clip(1 - ((x - cx) / a) ** 2, 0, 1); return cy + b * np.sqrt(t)
def arco(shape):  # o que fica na frente de tudo: a metade de cá da enroscada
    yy, xx = np.mgrid[:shape[0], :shape[1]]; return (yy > curva(xx) - 2) & (yy > 470)
def tela(m, im, ox=0, oy=0, W=900, H=820, X0=130, Y0=150):  # a pintura na tela grande (a margem serve aos pescoços), com o canto do corpo em (X0, Y0)
    a = np.array(im); bg = np.median(a[:10].reshape(-1, 3), 0); g = np.empty((H, W, 3), 'uint8'); g[:] = bg; mm = np.zeros((H, W), bool); x, y = X0 + ox, Y0 + oy; h, w = m.shape
    ya, xa = max(0, -y), max(0, -x); yb, xb = min(h, H - y), min(w, W - x); g[y + ya:y + yb, x + xa:x + xb] = a[ya:yb, xa:xb]; mm[y + ya:y + yb, x + xa:x + xb] = m[ya:yb, xa:xb]; return Image.fromarray(g), mm
def camada(im, m, k=K, ox=0, oy=0): g, mm = tela(m, im, ox, oy); return reduz(g, mm, k)
def corpo(f=CORPO): im = abre(f); return im, fina(im, 40)
BRACO = [[(250, 248), (282, 262), (284, 300), (262, 345), (243, 372), (244, 402), (230, 440), (224, 470), (240, 486), (262, 512), (264, 528), (246, 540), (246, 578), (206, 576), (176, 520), (180, 492), (192, 470), (190, 380), (214, 345), (240, 305), (240, 262)],
         [(414, 338), (432, 334), (447, 362), (466, 382), (468, 468), (480, 486), (500, 532), (476, 540), (470, 560), (430, 570), (420, 545), (398, 530), (396, 512), (424, 488), (432, 440), (416, 398)]]
def bracos(com='r105/rainha4-H_64.png'):  # os dois braços da pintura que os tem: o contorno de cada um, marcado à mão
    from PIL import ImageDraw
    im = abre(com); g = Image.new('L', im.size); d = ImageDraw.Draw(g); [d.polygon(p, fill=255) for p in BRACO]; return im, (np.array(g) > 0) & fina(im, 40)
if __name__ == '__main__':
    im, m = corpo(); A = arco(m.shape); q = camada(im, m); ar = camada(im, m & A); bi, bm = bracos(); br = camada(bi, bm)
    S = sys.argv[1]; fs = sys.argv[2:] or ['r108/pesc-calmo_92.png', 'r108/pesc-bote_92.png']
    out = []
    for f in fs:
        p = abre(f); pm = fina(p, 70); n = camada(p, pm, K, DX, DY); cv = Image.new('RGBA', (q.shape[1], q.shape[0]), (104, 126, 92, 255))
        for l in (q, n, ar, br): cv.alpha_composite(Image.fromarray(l))
        out.append(cv)
    w, h = out[0].size; z = Image.new('RGB', (w * len(out), h)); [z.paste(o.convert('RGB'), (i * w, 0)) for i, o in enumerate(out)]; z.resize((z.width * 3, z.height * 3), 0).save(S); print(z.size, 'braços', bm.sum())
