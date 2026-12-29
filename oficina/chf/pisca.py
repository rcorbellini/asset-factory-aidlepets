"""pisca.py: a cor de cada pose contra a parada, por chefão (quem muda de cor entre o parado e o passo pisca andando)"""
import json, os, numpy as np
from PIL import Image
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); rec = json.load(open(R + '/receita.json'))['bichos']; N = 'a e b c d r fa fe fb fc fd x'.split()
def lab(rgb):
    c = rgb / 255.; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92); M = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]); x = c @ M.T / np.array([.9505, 1, 1.089]); g = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116); return np.stack([116 * g[..., 1] - 16, 500 * (g[..., 0] - g[..., 1]), 200 * (g[..., 1] - g[..., 2])], -1)
for k, r in rec.items():
    w, h = r['celula']; im = np.array(Image.open(f'{R}/{k}.png').convert('RGBA')); S = {}
    for i, n in enumerate(N):
        c = im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w]; p = c[c[..., 3] > 0][:, :3]
        if len(p): S[n] = np.array([np.median(lab(p.astype(float)), 0), lab(p.astype(float)).mean(0)]).mean(0)
    print('%-13s' % k, '  '.join('%s %4.1f' % (n, np.linalg.norm(S[n] - S['fa' if n[0] == 'f' else 'a'])) for n in ('e', 'b', 'c', 'd', 'fe', 'fb', 'fc', 'fd') if n in S))
