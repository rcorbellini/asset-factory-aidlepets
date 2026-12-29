"""poses que saem da própria pintura de referência: o passo de quem rasteja (o corpo que se estica no chão) e a asa que bate. saída: r93m/"""
import sys; sys.path.insert(0, '.')
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from mon.corta import fina
def abre(n): im = Image.open(f'mon/ref/{n}.png').convert('RGB'); a = np.array(im); return im, a, np.median(a[:10].reshape(-1, 3), 0).astype('uint8')
def estica(n, sx=1.12, sy=.91, frente=.35):
    """o corpo se espicha para a frente: a metade de trás alonga menos que a da frente, com o pé no mesmo chão"""
    im, a, bg = abre(n); m = fina(im); ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; q = Image.fromarray(np.dstack([a, m.astype('uint8') * 255])).crop((x0, y0, x1, y1)); w, h = q.size
    W, H = round(w * sx), round(h * sy); u = (np.arange(W) + .5) / W; org = np.clip((u ** (1 + frente * .25) * w).astype(int), 0, w - 1); Y = np.clip(((np.arange(H) + .5) / H * h).astype(int), 0, h - 1); b = np.array(q)[Y][:, org]
    o = Image.new('RGBA', im.size, (*bg.tolist(), 255)); o.alpha_composite(Image.fromarray(b), (max(0, round((x0 + x1) / 2 - W / 2)), y1 - H)); o.convert('RGB').save(f'r93m/{n}-b_1.png')
def asa(n, pol, pivo, ang, z=1.0):
    """a asa gira na junta e o corpo passa na frente dela"""
    im, a, bg = abre(n); m = fina(im, 99999); mk = Image.new('L', im.size); ImageDraw.Draw(mk).polygon(pol, fill=255); w = (np.array(mk) > 0) & m; corpo = m & ~w
    asa_ = Image.fromarray(np.dstack([a, w.astype('uint8') * 255])); q = asa_.rotate(ang, Image.NEAREST, center=pivo)
    if z != 1: q = q.transform(q.size, Image.AFFINE, (1 / z, 0, pivo[0] * (1 - 1 / z), 0, 1 / z, pivo[1] * (1 - 1 / z)), Image.NEAREST)
    o = Image.new('RGBA', im.size, (*bg.tolist(), 255)); o.alpha_composite(q); o.alpha_composite(Image.fromarray(np.dstack([a, corpo.astype('uint8') * 255]))); o.convert('RGB').save(f'r93m/{n}-b_1.png')
for n in ('vulcao_lesma', 'praia_lesma', 'pico_lesma'): estica(n)
asa('bosque_fantasma', [(78, 66), (150, 84), (184, 126), (187, 176), (150, 180), (96, 170), (94, 130), (78, 104)], (186, 168), 34, .94)
ims = [Image.open(f'mon/ref/{n}.png').convert('RGB') for n in ('vulcao_lesma', 'praia_lesma', 'pico_lesma', 'bosque_fantasma')] + [Image.open(f'r93m/{n}-b_1.png') for n in ('vulcao_lesma', 'praia_lesma', 'pico_lesma', 'bosque_fantasma')]
o = Image.new('RGB', (384 * 4, 640)); [o.paste(i, (384 * (j % 4), 320 * (j // 4))) for j, i in enumerate(ims)]; o.save('/tmp/claude-1000/s/905935378736/scratchpad/fum/aj.png')
