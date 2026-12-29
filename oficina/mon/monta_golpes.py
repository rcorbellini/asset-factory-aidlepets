"""a mordida e a garra montadas com as peças pintadas: um dente repetido no arco das duas mandíbulas e o risco repetido três vezes. saída: r91m/"""
import sys; sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
BG = (112, 146, 166)
def corta(path, box, tol=26):
    im = Image.open(path).convert('RGB').crop(box); a = np.array(im).astype(int); bg = np.median(np.concatenate([a[:2].reshape(-1, 3), a[-2:].reshape(-1, 3)]), 0); m = np.abs(a - bg).max(2) > tol
    lab, n = ndi.label(m); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; m &= np.isin(lab, np.nonzero(t > 20)[0]); return Image.fromarray(np.dstack([a.astype('uint8'), m.astype('uint8') * 255]))
def poe(cv, im, x, y, ang=0, z=1.0, pivo=None):
    w, h = round(im.width * z), round(im.height * z); q = im.resize((w, h), Image.NEAREST); s = 2 * max(w, h); t = Image.new('RGBA', (s, s)); px, py = pivo or (w / 2, h / 2); t.paste(q, (round(s / 2 - px), round(s / 2 - py))); t = t.rotate(-ang, Image.BICUBIC); a = np.array(t); a[..., 3] = (a[..., 3] > 128) * 255; cv.alpha_composite(Image.fromarray(a), (round(x - s / 2), round(y - s / 2)))
def mordida():
    dente = corta('r91/g_mordida_91.png', (525, 176, 554, 237)); f = 480; cv = Image.new('RGBA', (f * 4, f), BG + (255,)); Z = 1.75
    def boca(q, abre, baixo_u=0):
        cx, cy = f * q + f / 2, f / 2
        for cima in (0, 1):
            n = 5 if cima else 4; us = [(i - (n - 1) / 2) / 2 for i in range(n)]
            for u in sorted(us, key=lambda v: -abs(v)):
                z = Z * (1.06 - .3 * abs(u)); x = cx + u * 118; y = (cy - abre + 42 * u * u) if cima else (cy + abre - 42 * u * u); poe(cv, dente, x, y, (180 if cima else 0) + (24 * u if cima else -24 * u), z, (dente.width * z / 2, dente.height * z * .96))
    boca(0, 112); boca(1, 62); boca(2, 58)
    est = corta('r91/g_mordida_91.png', (784, 146, 814, 178), 60); poe(cv, est, f * 1 + f / 2, f / 2, 0, 3.0); poe(cv, est, f * 2 + f / 2 + 70, f / 2 - 40, 0, 1.8)
    cac = corta('r91/g_mordida_91.png', (1030, 110, 1184, 250)); poe(cv, cac, f * 3 + f / 2, f / 2, 0, 1.6); cv.convert('RGB').save('r91m/g_mordida_1.png'); return cv
def garra():
    f = 480; cv = Image.new('RGBA', (f * 4, f), BG + (255,)); p = 'r91/g_garra_92.png'; ims = [corta(p, (70, 30, 352, 300)), corta(p, (346, 24, 640, 300)), None, corta(p, (950, 80, 1150, 270))]
    for i, off in enumerate((-1, 0, 1)):
        z = (.86, 1.06, .8)[i]; ox, oy = off * 52 - (8 if off else 0), off * 58
        for q in range(4):
            x, y = f * q + f / 2 + ox, f / 2 + oy; im = ims[1] if q in (0, 1) else ims[0] if q == 2 else ims[3]
            if q == 0: im = im.crop((round(im.width * (.42 + .16 * i)), 0, im.width, im.height)); x += (.21 + .08 * i) * ims[1].width * z
            poe(cv, im, x, y, 0, z)
    cv.convert('RGB').save('r91m/g_garra_1.png'); return cv
a, b = mordida(), garra(); o = Image.new('RGB', (a.width, a.height * 2)); o.paste(a.convert('RGB'), (0, 0)); o.paste(b.convert('RGB'), (0, a.height)); o.resize((o.width * 2 // 3, o.height * 2 // 3), Image.LANCZOS).save('/tmp/claude-1000/s/905935378736/scratchpad/fum/gm.png')
