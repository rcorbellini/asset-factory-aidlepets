"""salas6.py: as oito plantas das Ruínas, em 960 x 432: o fundo e as moitas de r62, a estrada rente ao chão e as peças de r60"""
import numpy as np, json, os, sys
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from samx import SamX
W, H = 960, 432; O = 'planta/salas6/'
yy, xx = np.mgrid[0:H, 0:W].astype(float); lo = lambda m: np.repeat(np.repeat(m, 2, 0), 2, 1)
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
load = lambda f: np.array(Image.open(f).convert('RGB')).astype(float)
def noise(cx, cy, seed):  # ruído liso em blocos de dois pixels
    r = np.random.default_rng(seed); h, w = H // 2, W // 2; a = r.random((int(h / cy) + 4, int(w / cx) + 4)); z = ndi.zoom(a, (cy, cx), order=3)[:h, :w]; return lo((z - z.mean()) / z.std() / 2)
def ragged(cx, cy, seed): return noise(cx, cy, seed) + .45 * noise(cx / 3, cy / 3, seed + 1) + .25 * noise(5, 3, seed + 2)
def put(a, m, col, k=1.0): a[m] = a[m] * (1 - k) + hx(col) * k
def poly(*p): im = Image.new('L', (W, H)); ImageDraw.Draw(im).polygon(p, fill=1); return np.array(im) > 0
_s = {}
def sam(f, pts, neg=(), box=None, pick=None, clip=None):
    s = _s.setdefault(f, SamX(f)); m = s(pts, neg, box, pick); m = ndi.binary_fill_holes(ndi.binary_opening(m, iterations=1))
    if clip: x0, y0, x1, y1 = clip; q = np.zeros_like(m); q[y0:y1, x0:x1] = True; m &= q
    return m
def shadow(a, x, y, rx, ry, k=.36):
    m = ((xx - x - rx * .4) / rx) ** 2 + ((yy - y) / ry) ** 2 < 1 + .25 * noise(9, 5, int(x * 7 + y)); a[m] = a[m] * (1 - k) + hx('#4d4a70') * k
def road(a, seed, y0=268, y1=314, x0=0, x1=W, dy=0):
    """a estrada: placas largas em duas fileiras, rentes ao chão, com a junta fina e placas que faltam"""
    r = np.random.default_rng(seed); rows = [y0, (y0 + y1) // 2 + 1, y1]; im = Image.new('L', (W // 2, H // 2)); d = ImageDraw.Draw(im); n = 1; tone = {}
    for j in range(2):
        x = -20 - j * 25
        while x < W + 40:
            w = r.integers(58, 104); ya, yb = rows[j] + 2, rows[j + 1] - 1; k = r.uniform(-8, 8, 4); u = r.uniform(-3, 3, 4)
            if r.random() > .13:
                p = [(x + 12 - 8 * j + k[0] * .4, ya + u[0]), (x + w - 3 + 4 - 8 * j + k[1] * .4, ya + u[1]), (x + w - 3 - 8 * j, yb + u[2]), (x - 8 * j, yb + u[3])]
                d.polygon([(px / 2, py / 2) for px, py in p], fill=n); tone[n] = r.integers(0, 4); n += 1
            x += w
    q = lo(np.array(im)); q[:, :int(x0)] = 0; q[:, int(x1):] = 0; cols = ['#c4b6b8', '#b8a9b2', '#cdc1bd', '#bcb0b4']
    if dy: q = np.roll(q, dy, 0)
    soil = (yy > y0 + dy - 3) & (yy < y1 + dy + 3) & (xx >= x0) & (xx < x1) & (ragged(26, 8, seed + 3) > -.1); put(a, soil & (q == 0), '#8b7568', .55)
    for k, t in tone.items(): put(a, q == k, cols[t])
    s = q > 0; edge = s & ~np.roll(s, -2, 0); put(a, np.roll(edge, 2, 0) & ~s, '#5d5670', .9); put(a, s & (ragged(20, 6, seed + 5) > .85), '#a798a6', .7)
    crack = s & (np.abs(noise(16, 16, seed + 6)) < .025); put(a, crack, '#7d7088', .8)
    g = np.random.default_rng(seed + 9)  # a grama que passa por cima da beira
    for _ in range(90):
        x, y = g.integers(int(x0), int(x1)) // 2 * 2, (y0 if g.random() < .5 else y1) + dy + g.integers(-3, 4) // 2 * 2
        for k in range(3): xx0 = x + (k - 1) * 4; a[y - 4 - 2 * (k == 1):y + 2, xx0:xx0 + 2] = hx('#5f7a45' if k % 2 else '#7f9455')
def chao(seed, fundo, top):  # a grama da pintura de r62, com as manchas de terra
    a = np.zeros((H, W, 3)); a[:] = hx('#868a63'); n = ragged(60, 18, seed); put(a, n > .5, '#929468'); put(a, n < -.7, '#7a7f5e'); e = ragged(44, 10, seed + 7); put(a, (e > 1.05) & (np.abs(yy - 291) > 40), '#8f6f5f', .8); put(a, (e > .9) & (e <= 1.05) & (np.abs(yy - 291) > 40), '#7d6a58', .5)
    b = load(fundo); edge = top + 8 * noise(30, 40, seed + 9); m = yy < edge; a[m] = b[m]; return a
def cola(a, f, m, dx=0, dy=0):
    s = load(f); ys, xs = np.nonzero(m); y2, x2 = ys + dy, xs + dx; k = (y2 >= 0) & (y2 < H) & (x2 >= 0) & (x2 < W); a[y2[k], x2[k]] = s[ys[k], xs[k]]
def save(n, a): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(O + n + '.png'); print(n, flush=True)
R = lambda k: f'r62/{k}.png'; Z = lambda k, s: f'r60/ruinas-{k}_{s}.png'
SOLTA = {('A-cd_91', 1): (178, 352), ('B-cd_91', 1): (180, 356), ('A-cd_92', 1): (65, 397), ('B-cc_92', 1): (69, 397), ('C-cd_92', 1): (133, 356), ('A-cd_92', 0): (776, 407), ('B-cc_92', 0): (783, 407), ('C-cd_92', 0): (776, 408)}
def canto(a, k, left, dx=0, dy=0, corte=0):  # a moita do canto, da pintura de r62: as folhas pela cor, e a pedra caída com ela
    f = R(k); s = load(f); r, g, b = s[..., 0], s[..., 1], s[..., 2]; lum = s @ np.array([.3, .59, .11])
    z = (xx < 235) & (yy > 236) if left else (xx > 745) & (yy > 236); m = z & (((b > r + 6) & (lum < 118)) | (lum < 40) | ((g > r + 10) & (b > r - 14) & (lum < 112)))
    m = ndi.binary_closing(m, iterations=2); o = ndi.binary_opening(m, np.ones((5, 5))); m = ndi.binary_dilation(o, iterations=4, mask=m); lab, n = ndi.label(m, np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=n + 1); c[0] = 0; m = lab == c.argmax(); m = ndi.binary_fill_holes(m)
    if (k, left) in SOLTA: x, y = SOLTA[k, left]; m |= sam(f, [(x, y)], box=(x - 62, y - 62, x + 62, min(431, y + 62)), clip=(max(0, x - 70), y - 70, x + 70, 432))
    cola(a, f, m, dx, dy)
