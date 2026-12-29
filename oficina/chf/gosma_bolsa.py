"""a Gosmatriz ferida: a bolsa pequena estourada em todas as poses (só uma tinha: andando, ela enchia e esvaziava), o furo preto do bote volta a ser geleia e as pintas vermelhas viram lilás. uso: gosma_bolsa.py (mexe na folha do projeto)"""
import json, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); r = json.load(open(R + '/receita.json'))['bichos']['reigosma']; w, h = r['celula']; f = R + '/reigosma.png'; N = 'a e b c d r fa fe fb fc fd x'.split(); L = np.array([.3, .59, .11]); U = np.ones((3, 3))
im = np.array(Image.open(f).convert('RGBA')); C = {n: im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w] for i, n in enumerate(N)}; cor = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], 'uint8'); yy, xx = np.mgrid[0:h, 0:w]
C['fe'][34:53, 36:55] = C['fa'][34:53, 36:55]  # o mesmo lugar nas duas
for n, (cx, cy, raio) in {'fb': (45, 50, 9.2), 'fc': (48, 51, 9.2), 'fd': (46.5, 49, 8.8)}.items():
    c = C[n]; d = np.hypot(xx - cx, yy - cy); a = np.radians(-38); u = (xx - cx + 1) * np.cos(a) + (yy - cy + 1) * np.sin(a); v = -(xx - cx + 1) * np.sin(a) + (yy - cy + 1) * np.cos(a); q = (u / 6.4) ** 2 + (v / 4.7) ** 2
    c[d < raio, :3] = cor('cbc3dc'); c[(d < raio) & (d > raio - 1.7) & (xx - cx + yy - cy > 2), :3] = cor('b3a6cc'); c[(d < raio) & (d > raio - 1.7) & (xx - cx + yy - cy < -4), :3] = cor('e6e2f2')
    c[(q < 1.55) & (d < raio) & (v > 0), :3] = cor('e6e2f2'); c[q < 1, :3] = cor('6d6b95'); c[(q < 1) & (v < -2.2), :3] = cor('53517c')
    c[(np.abs(xx - cx - 5) < 1.2) & (np.abs(yy - cy - 3) < 2.2) & (d < raio - 1), :3] = cor('d3f0ee')
def cola(n, fonte, x, y, raio):  # o trecho são da mesma pose, na cor desta
    c, s = C[n], C[fonte]; d = np.hypot(xx - x, yy - y); m = d < raio; anel = (d >= raio) & (d < raio + 4) & (c[..., :3] @ L > 120) & (s[..., :3] @ L > 120); dif = np.median(c[anel][:, :3].astype(int), 0) - np.median(s[anel][:, :3].astype(int), 0)
    pal = np.array([t for t in np.unique(c[c[..., 3] > 0][:, :3], axis=0) if '%02x%02x%02x' % tuple(t) not in {x.lstrip('#') for x in r['furia']}]).astype(int); q = s[m][:, :3].astype(int) + dif; c[m, :3] = pal[((q[:, None] - pal[None]) ** 2).sum(-1).argmin(1)]; print('cola', n, (x, y), dif)
cola('fc', 'c', 102.5, 61, 10); cola('fc', 'c', 118, 82, 9)
for n in ('fa', 'fe', 'fb', 'fc', 'fd'):
    c = C[n]; q = c[..., :3].astype(int); s = C[n[-1]][..., :3].astype(int); rosa = lambda q: (q[..., 0] - q[..., 1] > 62) & (q[..., 0] > 120); sao = ndi.binary_dilation(rosa(s) & (C[n[-1]][..., 3] > 0), U, iterations=2)
    b = r['pontos']['bolsa']; g = (b.get(n[-1]) or b['a'])[1]; px, py = r['pe']; grande = np.hypot(xx - px - g[0], yy - py - g[1]) < g[2] + 3; m = rosa(q) & (c[..., 3] > 0) & ~sao & ~grande; l = q @ L; t = np.clip((l[m] - 60) / 130, 0, .999)
    c[m, :3] = np.array([cor(x) for x in ('6d6b95', '8f86ad', 'a99bc4')])[(t * 3).astype(int)]; print(n, int(m.sum()))
Image.fromarray(im).save(f)
