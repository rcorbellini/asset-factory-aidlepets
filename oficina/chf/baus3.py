"""os baús escolhidos: tira o fundo e a sombra e põe cada um no pé de uma tela mais alta (a tampa aberta precisa do espaço de cima). uso: baus3.py -> chf/baus/<dono>-0.png"""
import sys, os; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from corta import fina
LISO = (224, 214, 250); W, H, PE = 448, 512, 476
ESC = dict(reigosma=3, dragao=4, kraken=3, ent=3, avetrovao=1, sombra=3, saporei=3, mamute=4, escorpiao=3, grifo=3, devoradorrei=3, golem=3, rainha=4, reuniao=3, hora=3, ruptura=3)
def corta(f):
    im = Image.open(f).convert('RGB'); a = np.array(im); m = fina(im, 400); bg = np.median(a[:10].reshape(-1, 3), 0); L = a @ [.3, .59, .11]
    # a sombra no chão, lisa e sem linha: o que passa do contorno escuro para fora
    s = (np.abs(a.astype(int) / bg - (L / (bg @ [.3, .59, .11]))[..., None]).max(2) < .2) & (L > 70) & m; fora = ndi.binary_propagation(ndi.binary_dilation(~m, iterations=2) & s, mask=s & ~ndi.binary_dilation(L < 62, iterations=1)); fora = ndi.binary_opening(fora, iterations=2); fora = ndi.binary_dilation(fora, iterations=3) & s; ys = np.nonzero(m.any(1))[0]; fora[:ys.min() + round((ys.max() - ys.min()) * .55)] = False; m &= ~fora  # só embaixo: a pele e a coroa cinza de cima ficam
    lab, n = ndi.label(m); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; m = lab == t.argmax(); return a, ndi.binary_fill_holes(m)
def poe(a, m):
    y, x = np.nonzero(m); y0, y1, x0, x1 = y.min(), y.max() + 1, x.min(), x.max() + 1; cv = np.zeros((H, W, 3), 'uint8'); cv[:] = LISO; px = W // 2 - (x1 - x0) // 2; py = PE - (y1 - y0); cv[py:PE, px:px + x1 - x0][m[y0:y1, x0:x1]] = a[y0:y1, x0:x1][m[y0:y1, x0:x1]]; return cv
if __name__ == '__main__':
    os.makedirs('chf/baus', exist_ok=True)
    for k, n in ESC.items():
        a, m = corta(f'r117/bau-{k}_{n}.png'); cv = poe(a, m); Image.fromarray(cv).save(f'chf/baus/{k}-0.png')
    ks = list(ESC); o = Image.new('RGB', (W * 6, (H - 120) * 3))
    for i, k in enumerate(ks): o.paste(Image.open(f'chf/baus/{k}-0.png').crop((0, 120, W, H)), (i % 6 * W, i // 6 * (H - 120)))
    o.resize((o.width * 2 // 3, o.height * 2 // 3), Image.LANCZOS).save('chf/baus/ver.png'); print(o.size)
