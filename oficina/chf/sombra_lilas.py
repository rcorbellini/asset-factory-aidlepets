"""a Sombra ferida volta a ser ela: o esverdeado do manto vira o anil da inteira, o fio lilás volta ao alto, e o vermelho dos braços vira a luz que escapa. uso: sombra_lilas.py (mexe na folha do projeto)"""
import json, os, numpy as np
from PIL import Image
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); r = json.load(open(R + '/receita.json'))['bichos']['sombra']; w, h = r['celula']; f = R + '/sombra.png'
im = np.array(Image.open(f).convert('RGBA')); N = 'a e b c d r fa fe fb fc fd x'.split(); cor = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], 'uint8')
def cel(n): i = N.index(n); return im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w]  # é uma vista: o que muda aqui muda na folha
def e(c, s): return (c[..., :3] == cor(s)).all(-1) & (c[..., 3] > 0)
ANIL = {'020516': '02041e', '010718': '02041e', '02091a': '040720', '060b1d': '070925', '090f20': '0c0e2e', '0d1426': '111233', '11182b': '151637', '121f2f': '1e1d3d', '142633': '1e1d3d', '1a2d39': '252143', '202236': '252143'}
LUZ = {'9d152a': '5e467e', 'ba3b39': '9a6ca5', 'ee3021': '9a6ca5', 'eb797a': 'e09ff2', 'eb7a7b': 'e09ff2', '330b12': '252143'}
yy, xx = np.mgrid[0:h, 0:w]; rosto = ((xx - 121) / 26) ** 2 + ((yy - 58) / 24) ** 2 < 1; a, fa = cel('a').copy(), cel('fa').copy(); FIO = ('5e467e', '9a6ca5', 'e09ff2', '41375d')
for n in ('fa', 'fe', 'fb', 'fc', 'fd'):
    c = cel(n)
    if n in ('fe', 'fb', 'fc'):  # o rosto da ferida parada, sem os riscos
        m = rosto & (fa[..., 3] > 0) & (c[..., 3] > 0); c[m] = fa[m]
    for de, para in ANIL.items(): c[e(c, de), :3] = cor(para)
    for de, para in LUZ.items(): c[e(c, de) & ~rosto, :3] = cor(para)
    if n == 'fd': continue
    for x in range(36, 134):
        ya, yc = (np.nonzero(q[:, x, 3])[0] for q in (a, c)); y0, y1 = ya.min(), yc.min()
        if abs(int(y0) - int(y1)) > 1: continue  # ali passa um braço
        for j in range(1, 7):
            if any((a[y0 + j, x, :3] == cor(s)).all() for s in FIO): c[y1 + j, x, :3] = a[y0 + j, x, :3]
Image.fromarray(im).save(f); print(len(np.unique(im[im[..., 3] > 0][:, :3], axis=0)), 'cores')
