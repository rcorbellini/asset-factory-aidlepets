"""a última passada nos feridos: o que lia como sangue vira a matéria de cada um. Golem: a ferrugem solta na pedra vira lasca escura; Devorador: o vinho dos riscos vira rachadura de casca;
Ent: o vermelho da casca vira seiva de âmbar, a ponta quebrada vira madeira clara (parecia osso) e os claros da copa viram vão de folha. uso: feridas5.py (mexe na folha do projeto)"""
import json, os, sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); rec = json.load(open(R + '/receita.json'))['bichos']; N = 'a e b c d r fa fe fb fc fd x'.split(); L = np.array([.3, .59, .11]); F = ('fa', 'fe', 'fb', 'fc', 'fd')
cor = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], 'uint8'); U = np.ones((3, 3))
def abre(k): r = rec[k]; w, h = r['celula']; im = np.array(Image.open(f'{R}/{k}.png').convert('RGBA')); return r, im, {n: im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w] for i, n in enumerate(N)}
def grande(m, n): return ndi.binary_dilation(ndi.binary_opening(m, U, iterations=n), U, iterations=n + 1)
def tons(c, m, rampa):  # de escuro para claro, pela luz de cada pixel
    l = c[..., :3] @ L; q = np.clip((l[m] - 30) / 110, 0, .999); c[m, :3] = np.array([cor(s) for s in rampa])[(q * len(rampa)).astype(int)]
def golem():
    r, im, C = abre('golem')
    for n in F:
        c = C[n]; q = c[..., :3].astype(int); v = c[..., 3] > 0; quente = v & (q[..., 0] > q[..., 1] * 1.2) & (q[..., 0] > q[..., 2] * 1.02) & (q[..., 0] > 48); ferro = ndi.binary_dilation(grande(quente & (q[..., 0] > q[..., 1] * 1.4), 2), U, iterations=3); m = quente & ~ferro
        lab, k = ndi.label(m, U); t = ndi.sum(m, lab, range(1, k + 1)) if k else []; m &= np.isin(lab, [i + 1 for i, a in enumerate(t) if a <= 90]); print('golem', n, int(m.sum())); tons(c, m, ('2a3050', '3d4566', '565e7c', '6f7590'))
    Image.fromarray(im).save(f'{R}/golem.png')
def devorador():  # a boca é a da pose sã: o vermelho fora dela é risco na casca, não carne
    r, im, C = abre('devoradorrei'); px, py = r['pe']
    vinho = lambda c: (c[..., 3] > 0) & (c[..., 0] > c[..., 1].astype(int) * 1.45) & (c[..., 0] > c[..., 2].astype(int) * .92) & (c[..., 0] > 36)
    for n in F:
        c = C[n]; q = c[..., :3].astype(int); s = vinho(C[n[-1]]) | vinho(c); b = ndi.binary_opening(s, U, iterations=1); lab, k = ndi.label(b, U); b = np.isin(lab, [j for j in range(1, k + 1) if (lab == j).sum() > 110])
        boca = ndi.binary_dilation(ndi.binary_fill_holes(ndi.binary_closing(np.pad(b, 14), U, iterations=9)[14:-14, 14:-14]), U, iterations=1); h, w = s.shape; yy, xx = np.mgrid[0:h, 0:w]
        o = r['pontos']['olhos']; o = o.get(n) or o.get(n[-1]) or o['a']; o = o if isinstance(o[0], list) else [o]; olho = np.any([np.hypot(xx - px - e[0], yy - py - e[1]) < 11 for e in o], 0)
        m = vinho(c) & ~boca & ~olho & (q[..., 0] < 216); l = q @ L; claro = m & (l > 100); print('devorador', n, int(m.sum()), int(claro.sum())); tons(c, m & ~claro, ('14182e', '1f2742', '32405e')); c[claro, :3] = cor('8f7468')
    Image.fromarray(im).save(f'{R}/devoradorrei.png')
def ent():
    r, im, C = abre('ent'); px, py = r['pe']
    for n in F:
        c = C[n]; q = c[..., :3].astype(int); v = c[..., 3] > 0; h, w = v.shape; yy, xx = np.mgrid[0:h, 0:w]; x, y = xx - px, yy - py
        rosto = np.hypot(x - 24, y + 62) < 20; casca = (y > -78) & ~rosto | (np.abs(x + 15) < 26) & (y > -88)
        verm = v & casca & (q[..., 0] > 95) & (q[..., 0] > q[..., 1] * 1.75) & (q[..., 0] > q[..., 2] * 1.7); tons(c, verm, ('a8641c', 'd8922a', 'f0b840'))
        frio = v & (q.min(-1) > 118) & (q.max(-1) - q.min(-1) < 52); copa = frio & (y < -74) & (x < 60); galho = frio & (x >= 34) & ~copa; resto = frio & ~copa & ~galho
        tons(c, copa, ('4a2a1a', '4a2a1a', '5e371f')); tons(c, resto, ('8a5a34', 'b07c48', 'c8965a')); tons(c, galho, ('8a5a34', 'b98a52', 'e0bd84')); print('ent', n, int(verm.sum()), int(copa.sum()), int(galho.sum()), int(resto.sum()))
        if n == 'fb':  # o verde que sobrou na copa de outono
            verde = v & (y < -66) & ~rosto & (q[..., 1] > q[..., 0]) & (x < 60); tons(c, verde, ('4a2a1a', '6b3f22', '8a5426', 'a8691f')); print('verde', int(verde.sum()))
    Image.fromarray(im).save(f'{R}/ent.png')
for q in sys.argv[1:] or ('golem', 'devorador', 'ent'): globals()[q]()
