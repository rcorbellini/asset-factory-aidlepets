"""o olho do Kraken ferido: a pálpebra a meio e a pupila deitada, que é marca dele; e os cortes vermelhos viram costura escura, como as outras. uso: kraken_olho.py (mexe na folha do projeto)"""
import json, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); r = json.load(open(R + '/receita.json'))['bichos']['kraken']; w, h = r['celula']; f = R + '/kraken.png'
im = np.array(Image.open(f).convert('RGBA')); N = 'a e b c d r fa fe fb fc fd x'.split(); cor = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], 'uint8'); X0, Y0, X1, Y1 = 92, 42, 136, 82
OURO = ('c2873c', 'e3b064', 'f1b860', 'e7b876', 'ab7362', 'c39788', 'ede5c8', '98182b'); lum = lambda c: c[..., :3].astype(float) @ np.array([.3, .59, .11])
for n in ('fa', 'fe', 'fb', 'fc', 'fd'):
    i = N.index(n); cel = im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w]; c = cel[Y0:Y1, X0:X1]; e = lambda s: (c[..., :3] == cor(s)).all(-1)
    g = np.any([e(s) for s in OURO], 0); g[:12] = 0; g[:, :13] = 0; g = ndi.binary_closing(g, np.ones((4, 3))); lab, k = ndi.label(g); m = lab == 1 + np.argmax([(lab == j).sum() for j in range(1, k + 1)]); m = ndi.binary_fill_holes(m)
    escuro = lum(c) < 62; linha = {}
    for x in np.nonzero(m.any(0))[0]:
        ys = np.nonzero(m[:, x])[0]; meio = [y for y in range(ys.min() + 1, min(ys.max() - 3, ys.min() + 9)) if escuro[y, x]]
        if meio: linha[x] = max(meio)
    xs = sorted(linha); a, b = np.polyfit(xs, [linha[x] for x in xs], 1); L = lambda x: a * x + b  # a beira da pálpebra
    for y, x in zip(*np.nonzero(m)):
        d = y - L(x)
        if d < -1.2: c[y, x, :3] = cor('918297' if d > -2.4 else 'a28ca0')  # a pálpebra cai por cima do ouro
        elif d < .8: c[y, x, :3] = cor('1a1331')
        elif lum(c[y, x]) < 62 or e('98182b')[y, x] or e('ede5c8')[y, x]: c[y, x, :3] = cor('f1b860' if d < 6 else 'c2873c')
    baixo = m & (np.fromfunction(lambda y, x: y - L(x), m.shape) >= .8); ys, xs = np.nonzero(baixo); cx = round(xs.mean() + .5); cy = round(L(cx) + 4)
    for j in (-1, 0, 1):
        s = 4 if j else 5
        for x in range(cx - s, cx + s + 1):
            if baixo[cy + j, x]: c[cy + j, x, :3] = cor('1a1331')
    for x in range(cx - 5, cx - 1):
        if baixo[cy - 2, x]: c[cy - 2, x, :3] = cor('ede5c8')
    for x in (cx - 6, cx - 7):
        if baixo[cy - 1, x]: c[cy - 1, x, :3] = cor('ede5c8')
    verm = (cel[..., :3] == cor('98182b')).all(-1) & (cel[..., 3] > 0); cel[verm, :3] = cor('3f3d63'); print(n, int(verm.sum()), (cx, cy))
Image.fromarray(im).save(f)
