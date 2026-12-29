"""o Kraken na mesma cor em todas as poses: a parada era mais azul que as outras (piscava andando) e as feridas de golpe eram mais escuras que a parada ferida; a craca furada do passo e o corte marrom do braço do meio também. Vale para o Sapo-rei e o Dragão no preparo. uso: kraken_cor.py"""
import json, os, sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pisca2 import lab, cheias, R, rec, N
U = np.ones((3, 3))
def abre(k): r = rec[k]; w, h = r['celula']; im = np.array(Image.open(f'{R}/{k}.png').convert('RGBA')); return im, {n: im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w] for i, n in enumerate(N)}
def puxa(k, C, n, ref, forca=1.):  # a pose anda o desvio inteiro e cai na cor mais perto da paleta da referência
    v, q = cheias(C, n, ref); c = C[n]; m = c[..., 3] > 0; cores, inv, ct = np.unique(c[m][:, :3], axis=0, return_inverse=True, return_counts=True); s = C[ref]; pal, pc = np.unique(s[s[..., 3] > 0][:, :3], axis=0, return_counts=True); pal = pal[pc > 12]; lc = lab(cores); novo = cores.copy(); f = set() if k == 'kraken' else {x.lstrip('#') for x in rec[k].get('furia') or {}}; hx = lambda t: '%02x%02x%02x' % tuple(t); pal = np.array([t for t in pal if hx(t) not in f]); lp = lab(pal)  # as cores da fúria não entram nem saem
    for i, a in enumerate(lc):
        if a[0] < 13 or hx(cores[i]) in f: continue
        alvo = a + v * forca; d = np.linalg.norm(lp - alvo, axis=1); j = d.argmin()
        if d[j] < 9 and d[j] <= np.linalg.norm(a - alvo) + .5: novo[i] = pal[j]
    c[m, :3] = novo[inv.ravel()]; print(k, n, '->', ref, v.round(1), 'depois', cheias(C, n, ref)[0].round(1), int((novo != cores).any(1).sum()), 'de', len(cores))
im, C = abre('kraken')
puxa('kraken', C, 'a', 'e'); puxa('kraken', C, 'fb', 'fa'); puxa('kraken', C, 'fc', 'fa')
a = C['e'][..., 3] > 0; v = ndi.binary_fill_holes(a) & ~a; lb, k = ndi.label(v)
for j, s in enumerate(ndi.find_objects(lb)):  # a craca furada
    if abs(s[1].start - 57) < 3 and abs(s[0].start - 72) < 3:
        m = lb == j + 1; ys, xs = np.nonzero(m); print('furo', len(ys), (xs.min(), xs.max(), ys.min(), ys.max())); g = {'claro': 'ede5c8', 'meio': 'cfd0d0', 'escuro': 'b5acb5'}
        for y, x in zip(ys, xs): t = (x - xs.mean()) + (y - ys.mean()); s_ = 'claro' if t < -1.5 else 'meio' if t < 2.5 else 'escuro'; C['e'][y, x] = [*[int(g[s_][i:i + 2], 16) for i in (0, 2, 4)], 255]
Image.fromarray(im).save(f'{R}/kraken.png')
for k, n, ref in (('saporei', 'b', 'a'), ('dragao', 'b', 'a')):
    im, C = abre(k); puxa(k, C, n, ref); Image.fromarray(im).save(f'{R}/{k}.png')
