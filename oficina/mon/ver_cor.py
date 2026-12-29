import sys; sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from mon.corta import monta
from mon.escolhas import BURACO, fontes, T
from mon.fichas import F
from mon.regioes import R
from mon.cores import regiao, pinta, cor, LUZ
sai, lugar, ks, z = sys.argv[1], sys.argv[2], sys.argv[3].split(','), int(sys.argv[4])
B = Image.open(f'/home/rcorbellini/aidlepets-bosque/docs/cenas/{lugar}/pintura.png').convert('RGBA'); y0 = int(sys.argv[5]); els = [None, 'brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha']
cw, ch = 54, 56; cv = Image.new('RGBA', (cw * 7, ch * len(ks)))
def veste(q, k, el, reg, resto):
    if el is None: return q
    q0 = q; q = pinta(q, reg, el, sobe=R[k].get('sobe', 0)); t = R[k].get('tinge', 0)
    if t:
        a = q0[..., 3] > 0
        for c in resto:
            l = np.array(c, float) @ LUZ / 255; n = np.array(c, float) * (1 - t) + cor(el, float(np.clip(l, .06, .95))) * t; q[a & (q0[..., :3] == np.array(c, 'uint8')).all(-1), :3] = n.round()
    return q
for j, k in enumerate(ks):
    bg = B.crop((0, y0 + (j % 4) * ch, cw * 7, y0 + (j % 4 + 1) * ch)).crop((0, 0, min(cw * 7, B.width), ch)); cv.paste(bg.resize((cw * 7, ch)) if bg.width < cw * 7 else bg, (0, j * ch)); fs = fontes(k)
    q, dx, dy, e = monta({'a': fs['a']}, T[k], F[k][3] in ('voa', 'flutua'), buraco=BURACO.get(k, 70))['a']
    pal = np.unique(q[q[..., 3] > 0][:, :3], axis=0); reg = regiao(pal, R[k]['cor']); resto = [tuple(int(x) for x in c) for c in pal if tuple(int(x) for x in c) not in reg]
    for i, el in enumerate(els): cv.alpha_composite(Image.fromarray(veste(q, k, el, reg, resto)), (max(0, i * cw + 27 + dx), max(0, j * ch + 52 + dy)))
    print(k, len(reg), 'de', len(pal))
cv.resize((cv.width * z, cv.height * z), Image.NEAREST).convert('RGB').save(sai); print(cv.size)
