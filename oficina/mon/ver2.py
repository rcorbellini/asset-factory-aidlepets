import sys; sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from mon.corta import monta
from mon.escolhas import BURACO, fontes, T
from mon.fichas import F
sai, lugar, ks, z = sys.argv[1], sys.argv[2], sys.argv[3].split(','), int(sys.argv[4]) if len(sys.argv) > 4 else 2
B = Image.open(f'/home/rcorbellini/aidlepets-bosque/docs/cenas/{lugar}/pintura.png').convert('RGBA'); y0 = int(sys.argv[5]) if len(sys.argv) > 5 else 250
cw, ch = 72, 62; cv = Image.new('RGBA', (cw * 5, ch * len(ks)))
for j, k in enumerate(ks):
    bg = B.crop((8, y0 + (j % 4) * ch, 8 + cw * 5, y0 + (j % 4 + 1) * ch)); cv.paste(bg, (0, j * ch)); fs = fontes(k); r = monta(fs, T[k], F[k][3] in ('voa', 'flutua'), buraco=BURACO.get(k, 70))
    for i, p in enumerate('abcde'):
        if p not in r: continue
        q, dx, dy, e = r[p]; cv.alpha_composite(Image.fromarray(q), (max(0, i * cw + 34 + dx), max(0, j * ch + 56 + dy)))
    print(k, {p: (v[0].shape[1], v[0].shape[0], v[3]) for p, v in r.items()}, 'cores', len({tuple(c) for v in r.values() for c in v[0][v[0][..., 3] > 0][:, :3]}))
cv.resize((cv.width * z, cv.height * z), Image.NEAREST).convert('RGB').save(sai); print(cv.size)
