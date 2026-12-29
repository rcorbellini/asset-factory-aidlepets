"""o retrato de cada chefão para as listas e os pinos: o corpo inteiro em 96 x 96, tirado da pintura grande. uso: retrato.py CHAVES [saida]"""
import sys, os; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
from corta import paleta
from limpa import mascara
from monta import reduz
REPO = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes/retratos')
def retrato(k):
    im, m = mascara(k, 'a'); ys, xs = np.nonzero(m); l = max(np.ptp(xs), np.ptp(ys)) + 14; x0 = (xs.min() + xs.max() - l) // 2; y0 = ys.max() + 8 - l
    a = np.array(im); H, W = m.shape; bg = np.median(a[:10].reshape(-1, 3), 0); g = np.empty((l, l, 3), 'uint8'); g[:] = bg; mm = np.zeros((l, l), bool)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + l), min(H, y0 + l); g[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] = a[Y0:Y1, X0:X1]; mm[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] = m[Y0:Y1, X0:X1]
    q = reduz(Image.fromarray(g), mm, l / 96); q = q[:96, :96]; paleta([q], 40, 8); return Image.fromarray(q)
if __name__ == '__main__':
    ks = sys.argv[1].split(','); os.makedirs(REPO, exist_ok=True)
    for k in ks: retrato(k).save(f'{REPO}/{k}.png')
