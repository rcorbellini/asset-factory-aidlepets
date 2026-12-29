"""prova da composição: rainha_prova.py SAIDA frente esq dir [frente esq dir ...]; cada um é um arquivo de pescoço"""
import sys; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
from rainha_jogo import *
def escuro(q, f=.74, tom=(28, 14, 48)): q = q.copy(); c = q[..., :3].astype(float); q[..., :3] = (c * f + np.array(tom) * (1 - f)).round().astype('uint8'); return q
def solto(f, k):  # o pescoço sozinho no pixel do jogo, com a base (o meio do corte de baixo) na origem
    from rainha_escolhas import arruma
    p = arruma(f, abre(f)); m = fina(p, 70); q = reduz(p, m, k); ys, xs = np.nonzero(q[..., 3]); y1 = ys.max(); base = xs[ys > y1 - 6]; return q, (int(base.mean()), int(y1))
def poe(cv, q, b, x, y, vira=False):
    im = Image.fromarray(q); bx = b[0]
    if vira: im = im.transpose(Image.FLIP_LEFT_RIGHT); bx = im.width - 1 - bx
    g = Image.new('RGBA', cv.size); g.paste(im, (x - bx, y - b[1])); cv.alpha_composite(g)
def monta(frente, esq, dirr, kE=3.9, kD=4.1, pE=(-34, -34), pD=(30, -34), f0=.78):
    im, m = corpo(); A = arco(m.shape); q = camada(im, m); ar = camada(im, m & A); bi, bm = bracos(); br = camada(bi, bm); yy = np.mgrid[:m.shape[0], :m.shape[1]][0]; mao = camada(bi, bm & (yy > 455))
    p = abre(frente); n = camada(p, fina(p, 70), K, DX, DY); cv = Image.new('RGBA', (q.shape[1], q.shape[0]), (104, 126, 92, 255)); px, py = round((130 + 333) / K), round((150 + 610) / K)
    for f, k, d, vira in ((dirr, kD, pD, False), (esq, kE, pE, True)):
        if f: s, b = solto(f, k); poe(cv, escuro(s, f0), b, px + d[0], py + d[1], vira)
    for l in (q, br, n, ar, mao): cv.alpha_composite(Image.fromarray(l))
    return cv
if __name__ == '__main__':
    S = sys.argv[1]; a = sys.argv[2:]; out = [monta(*a[i:i + 3]) for i in range(0, len(a), 3)]
    w, h = out[0].size; z = Image.new('RGB', (w * len(out), h)); [z.paste(o.convert('RGB'), (i * w, 0)) for i, o in enumerate(out)]; z.resize((z.width * 2, z.height * 2), 0).save(S); print(z.size)
