"""o acabamento das folhas: a ponta do focinho do Dragão no preparo (o corte da chama levou o contorno), a espuma creme da poça do Kraken parado e o corte marrom do braço dele. uso: acabamento.py"""
import json, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); rec = json.load(open(R + '/receita.json'))['bichos']; N = 'a e b c d r fa fe fb fc fd x'.split(); U = np.ones((3, 3)); cor = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], 'uint8')
def abre(k): r = rec[k]; w, h = r['celula']; im = np.array(Image.open(f'{R}/{k}.png').convert('RGBA')); return im, {n: im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w] for i, n in enumerate(N)}
im, C = abre('dragao'); c = C['b']; x = 175; ys = [y for y in range(15, 60) if c[y, x, 3] > 0]; print('focinho', ys[0], ys[-1], len(ys))
if (c[ys, x, :3] @ np.array([.3, .59, .11])).mean() > 60:
    escuro = cor('1a1331')
    for y in ys:
        ponta = y in (ys[0], ys[0] + 1, ys[-1], ys[-1] - 1)
        if ponta: c[y, x] = [*escuro, 255]
        else: c[y, x + 1] = [*escuro, 255]
    boca = [y for y in ys[3:-3] if c[y, x, 0] > 200 and c[y, x, 1] > 150]; print('fogo na boca', boca)
    for y in boca: c[y, x + 1] = [*cor('ffb52a'), 255]
Image.fromarray(im).save(f'{R}/dragao.png')
im, C = abre('kraken'); c = C['a']; h, w = c.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; q = c[..., :3].astype(int); creme = (c[..., 3] > 0) & (q.min(-1) > 165) & (yy > 96) & ((xx < 26) | (xx > 160)); lab, k = ndi.label(creme, U)
for j in range(1, k + 1):
    t = lab == j
    if t.sum() < 6: continue
    ys_, xs_ = np.nonzero(t); print('espuma', int(t.sum()), (xs_.min(), xs_.max(), ys_.min(), ys_.max()))
    azul = (np.abs(q - cor('7fa9dc').astype(int)).sum(-1) < 90); c[t, :3] = cor('80a8da') if not azul.any() else np.array(q[azul].mean(0), 'uint8')
c = C['fb']; q = c[..., :3].astype(int); m = np.zeros((h, w), bool); m[86:110, 100:110] = True; m &= (q[..., 0] > q[..., 2] + 4) | (q @ np.array([.3, .59, .11]) < 95); lab, k = ndi.label(m, U); t = np.array([(lab == j).sum() for j in range(1, k + 1)]); m = lab == 1 + t.argmax(); m = ndi.binary_dilation(m, iterations=1); print('corte', int(m.sum())); limpo = ~m & (q[..., 2] > 180); i = ndi.distance_transform_edt(~limpo, return_indices=True)[1]; c[m, :3] = c[i[0], i[1]][m][:, :3]
Image.fromarray(im).save(f'{R}/kraken.png')
