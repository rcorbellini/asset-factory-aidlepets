"""põe o desenho escolhido de cada filho, sem a sombra, numa tela com folga (672 x 576) e fundo liso: é a referência das poses. uso: refchefe.py chave..."""
import sys, os, numpy as np
sys.path.insert(0, '.')
from PIL import Image
from chf.fichas import ESC
from mon.corta import fina
W, H, PE = 672, 576, 530
os.makedirs('chf/ref', exist_ok=True)
for k in sys.argv[1:] or [k for k in ESC if ESC[k][0]]:
    f, bg, w, voa = ESC[k]; im = Image.open(f).convert('RGB'); m = fina(im, buraco=260); a = np.array(im); ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    cv = np.zeros((H, W, 3), 'uint8'); cv[:] = bg; px = W // 2 - (x1 - x0) // 2 - 10; py = PE - (y1 - y0) - (24 if voa else 0); s = m[y0:y1, x0:x1]; cv[py:py + y1 - y0, px:px + x1 - x0][s] = a[y0:y1, x0:x1][s]
    Image.fromarray(cv).save(f'chf/ref/{k}.png'); print(k, (x1 - x0, y1 - y0), 'k', round((x1 - x0) / w, 2), 'altura no jogo', round((y1 - y0) / ((x1 - x0) / w)))
