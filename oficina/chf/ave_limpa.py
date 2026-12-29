"""as pintas vermelhas da Ave-trovão ferida viram falha de pena, no azul escuro que está em volta. uso: ave_limpa.py (mexe na folha do projeto)"""
import json, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); r = json.load(open(R + '/receita.json'))['bichos']['avetrovao']; w, h = r['celula']; f = R + '/avetrovao.png'
im = np.array(Image.open(f).convert('RGBA')); N = 'a e b c d r fa fe fb fc fd x'.split(); L = np.array([.3, .59, .11]); n = 0
for p in ('fa', 'fe', 'fb', 'fc', 'fd'):
    i = N.index(p); c = im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w]; v = c[..., 3] > 0; q = c[..., :3].astype(int); R_, G, B = (q[..., j] for j in range(3))
    azul = v & (B > R_ + 14); quente = v & (R_ > 70) & (G < R_ * .66) & (B < R_ * .72); lab, k = ndi.label(quente, np.ones((3, 3)))
    for j in range(1, k + 1):
        m = lab == j; volta = ndi.binary_dilation(m, np.ones((3, 3)), iterations=2) & v & ~m
        if m.sum() > 22 or volta.sum() == 0 or (azul & volta).sum() < .72 * volta.sum(): continue  # a garra, o bico e o raio ficam
        viz = c[azul & volta][:, :3]; viz = viz[np.argsort(viz @ L)]; c[m, :3] = viz[len(viz) // 5]; n += m.sum()
Image.fromarray(im).save(f); print(n, 'pixels')
