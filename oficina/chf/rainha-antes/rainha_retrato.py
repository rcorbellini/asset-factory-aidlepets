"""os retratos da Rainha: `rainha-<filho>` (96 x 96, ela com a cabeça dele na frente, tirado da pintura grande) e `rainha` (ela inteira, com duas cabeças atrás, montada das folhas).
uso: rainha_retrato.py FILHOS [atras,atras]"""
import sys, os, json; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
from corta import fina, paleta
from monta import reduz
from rainha_jogo import *
import rainha_escolhas as E
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); L = 640
def cola(base, mb, im, m, ox=0, oy=0):  # uma camada por cima da outra, ainda na pintura grande
    H, W = mb.shape; h, w = m.shape; ya, xa = max(0, -oy), max(0, -ox); yb, xb = min(h, H - oy), min(w, W - ox); a = np.array(im); q = m[ya:yb, xa:xb]
    base[oy + ya:oy + yb, ox + xa:ox + xb][q] = a[ya:yb, xa:xb][q]; mb[oy + ya:oy + yb, ox + xa:ox + xb] |= q
def busto(k):
    X, Y = 90, 30; H, W = 670, 670; base = np.full((H, W, 3), 230, 'uint8'); mb = np.zeros((H, W), bool); im = abre(E.CALMA); m = fina(im, 40); bi, bm = bracos(); p = abre(E.CABECAS[k][0]); pm = fina(p, 70); A = arco(m.shape); yy = np.mgrid[:m.shape[0], :m.shape[1]][0]; O = (-X + 20, -Y + 60)
    cola(base, mb, im, m, *O); cola(base, mb, bi, bm, *O); cola(base, mb, p, pm, O[0] + DX, O[1] + DY); cola(base, mb, im, m & A, *O); cola(base, mb, bi, bm & (yy > 455), *O)
    ys, xs = np.nonzero(mb); l = max(np.ptp(xs), np.ptp(ys)) + 16; x0, y0 = (xs.min() + xs.max() - l) // 2, ys.max() + 8 - l; g = np.full((l, l, 3), 230, 'uint8'); mm = np.zeros((l, l), bool)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + l), min(H, y0 + l); g[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] = base[Y0:Y1, X0:X1]; mm[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] = mb[Y0:Y1, X0:X1]
    q = reduz(Image.fromarray(g), mm, l / 96)[:96, :96]; paleta([q], 48, 10); return Image.fromarray(q)
def inteira(frente, atras):
    r = json.load(open(f'{R}/receita.json'))['rainha']; cv = Image.new('RGBA', (400, 260)); P = (200, 252)
    def pega(folha, e, c, l=0, vira=False):
        W, H = e['celula']; q = Image.open(f'{R}/rainha/{folha}.png').crop((c * W, l * H, (c + 1) * W, (l + 1) * H)); px, py = e['pe']; return (q.transpose(Image.FLIP_LEFT_RIGHT), W - px, py) if vira else (q, px, py)
    def poe(q, x=0, y=0): cv.alpha_composite(q[0], (P[0] + x - q[1], P[1] + y - q[2]))
    for i, k in enumerate(atras): poe(pega(k, r['filhos'][k], 2, vira=not i), *r['trono']['tras'][i])
    poe(pega('corpo', r['corpo'], 0)); poe(pega(frente, r['filhos'][frente], 0)); poe(pega('corpo', r['corpo'], 1)); b = cv.getbbox(); m = max(P[0] - b[0], b[2] - P[0]); print('inteira', b, m); return cv.crop((P[0] - 150, P[1] - 224, P[0] + 150, P[1] + 8))
if __name__ == '__main__':
    ks = sys.argv[1].split(',')
    for k in ks:
        if k in E.CABECAS: busto(k).save(f'{R}/retratos/rainha-{k}.png')
    if len(sys.argv) > 2: inteira(ks[0], sys.argv[2].split(',')).save(f'{R}/retratos/rainha.png')
