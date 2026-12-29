"""o retoque à mão de duas das dez pinturas de 29/12/2026, antes do recorte: a mordida na beira da medalha da coleira (a pintura tinha feito um furo) e a luz vermelha
que sobrou na beira da manta. Escreve r250/<peça>_<semente>r.png"""
import numpy as np, colorsys
from PIL import Image
def coleira():
    a = np.asarray(Image.open('r250/coleira_fome_3.png').convert('RGB')).copy(); y, x = np.mgrid[0:512, 0:512]
    medalha = (x - 258) ** 2 + (y - 352) ** 2 <= 61 ** 2
    def bolas(f): return np.any([(x - cx) ** 2 + (y - cy) ** 2 <= (r + f) ** 2 for cx, cy, r in ((314, 360, 17), (306, 380, 15), (291, 396, 12))], 0)
    ouro = medalha & ((x - 258) ** 2 + (y - 352) ** 2 <= 50 ** 2) & (x > 272) & (y > 338); a[ouro] = (196, 142, 60); a[ouro & (y > 372)] = (174, 116, 56)  # o furo da pintura, cheio de ouro
    a[bolas(5) & ~bolas(0) & medalha] = (44, 18, 22); d = bolas(0) & medalha
    a[d & (y < 357)] = (92, 22, 26); a[d & (y >= 357) & (y < 361)] = (26, 8, 14); a[(d | (bolas(3) & ~medalha & (x > 262))) & (y >= 361)] = (202, 189, 238)
    Image.fromarray(a).save('r250/coleira_fome_3r.png')
def manta():
    im = Image.open('r250/manta_mamute_1.png').convert('RGB'); q = np.asarray(im.convert('HSV')).astype(float).copy(); h, s, v = q[..., 0] * 360 / 255, q[..., 1] / 255, q[..., 2] / 255
    x = np.mgrid[0:512, 0:512][1]; verm = ((h > 325) | (h < 12)) & (s > .42) & (v > .2) & (x > 330); q[verm, 0] = 20 * 255 / 360; q[verm, 1] *= .8; q[verm, 2] *= .72
    Image.fromarray(q.round().clip(0, 255).astype('uint8'), 'HSV').convert('RGB').save('r250/manta_mamute_1r.png')
coleira(); manta()
