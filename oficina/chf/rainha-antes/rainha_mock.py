"""prova rápida na pintura grande: o corpo novo e o pescoço da frente. uso: rainha_mock.py SAIDA corpo pescoco modo:dx:dy ..."""
import sys; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image, ImageDraw
from corta import fina
W, H, X0, Y0 = 900, 800, 130, 150
FRENTE = [(100, 640), (100, 500), (190, 478), (212, 520), (250, 560), (330, 524), (395, 524), (420, 500), (440, 455), (505, 455), (585, 480), (590, 640)]  # o arco de cá e as mãos
def camadas(f):
    im = Image.open(f).convert('RGB'); m = fina(im, 40); return np.array(im), m
def poe(cv, a, m, ox, oy, so=None):
    h, w = m.shape; q = m if so is None else m & so; x, y = X0 + ox, Y0 + oy; ya, xa = max(0, -y), max(0, -x); yb, xb = min(h, H - y), min(w, W - x); r = cv[y + ya:y + yb, x + xa:x + xb]; k = q[ya:yb, xa:xb]; r[k] = a[ya:yb, xa:xb][k]
def poli(ps, shape):
    g = Image.new('L', (shape[1], shape[0])); ImageDraw.Draw(g).polygon(ps, fill=255); return np.array(g) > 0
if __name__ == '__main__':
    S, corpo, pesc = sys.argv[1:4]; a, m = camadas(corpo); b, n = camadas(pesc); out = []
    for modo in sys.argv[4:]:
        k, dx, dy = modo.split(':'); dx, dy = int(dx), int(dy); cv = np.empty((H, W, 3), 'uint8'); cv[:] = (112, 134, 100)
        poe(cv, a, m, 0, 0); poe(cv, b, n, dx, dy); poe(cv, a, m, 0, 0, poli(FRENTE, m.shape)); out.append(cv)
    Image.fromarray(np.concatenate(out, 1)).save(S); print(len(out))
