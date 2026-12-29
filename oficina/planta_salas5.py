"""planta_salas5.py [salas]: plantas novas das Ruínas e da Ilha: o chão no tom do Campo e da Praia, com as peças de antes (r26) e as palmeiras e pedras da Praia aprovada"""
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
W, H = 480, 216; O = 'planta/salas5/'; R = '/home/rcorbellini/aidlepets-bosque/docs/cenas/'
yy, xx = np.mgrid[0:H, 0:W].astype(float)
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
def noise(cx, cy, seed):  # ruído liso, de -1 a 1
    r = np.random.default_rng(seed); a = r.random((int(H / cy) + 4, int(W / cx) + 4)); z = ndi.zoom(a, (cy, cx), order=3)[:H, :W]; return (z - z.mean()) / z.std() / 2
def ragged(cx, cy, seed): return noise(cx, cy, seed) + .45 * noise(cx / 3, cy / 3, seed + 1) + .22 * noise(5, 3, seed + 2)
def put(a, m, col, k=1.0): a[m] = a[m] * (1 - k) + hx(col) * k
def grad(stops, y): ys, cs = zip(*stops); return np.stack([np.interp(y, ys, [hx(c)[i] for c in cs]) for i in range(3)], -1)
def cut(im, box, keep=None):  # a peça recortada de uma pintura pela máscara das camadas dela
    x0, y0, x1, y1 = box; return im.crop(box)
def scene(place):
    p = Image.open(R + place + '/pintura.png').convert('RGB'); l = np.array(Image.open(R + place + '/camadas.png')); rec = json.load(open(R + place + '/receita.json')); return p, l, rec
def piece(place, name):
    p, l, rec = scene(place); q = rec['pieces'][name]; ks = q['body'] + q.get('leaves', [])
    ks = [k for v in ks for k in (v if isinstance(v, list) else [v])]; m = np.isin(l, ks); ys, xs = np.nonzero(m); b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    im = p.convert('RGBA'); im.putalpha(Image.fromarray((m * 255).astype('uint8'))); return im.crop(b), (q['foot'][0] - b[0], q['foot'][1] - b[1]) if 'foot' in q else None
def shadow(a, x, y, rx, ry, k=.42):  # a sombra lilás, para a direita e para baixo
    m = ((xx - x - rx * .45) / rx) ** 2 + ((yy - y) / ry) ** 2 < 1 + .25 * noise(9, 5, int(x * 7 + y)); a[m] = a[m] * (1 - k) + hx('#5d5a86') * k
def paste(a, im, foot, x, y, z=1.0, flip=False, sh=None):
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT); foot = (im.width - foot[0], foot[1])
    if z != 1: im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS); foot = (foot[0] * z, foot[1] * z)
    if sh: shadow(a, x, y, *sh)
    x0, y0 = round(x - foot[0]), round(y - foot[1]); b = np.array(im).astype(float); al = (b[..., 3:] > 110)
    for j in range(max(0, -y0), min(im.height, H - y0)):
        i0, i1 = max(0, -x0), min(im.width, W - x0)
        if i0 < i1: s = slice(x0 + i0, x0 + i1); a[y0 + j, s] = np.where(al[j, i0:i1], b[j, i0:i1, :3], a[y0 + j, s])
def old(room, seed): return np.array(Image.open(f'r26/{room}_{seed}.png').convert('RGB').resize((W, H), Image.LANCZOS)).astype(float)
def lift(a, src, box, ground, thr=26, least=90, extra=None, dy=0, dx=0):  # traz da pintura de antes o que não é chão, dentro da caixa
    x0, y0, x1, y1 = box; s = src[y0:y1, x0:x1]; d = np.min([np.abs(s - hx(g)).sum(-1) for g in ground], 0); m = d > thr * 3
    m = ndi.binary_fill_holes(ndi.binary_closing(m, iterations=1)); lab, n = ndi.label(m, np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=n + 1); m = (c[lab] >= least) & (lab > 0)
    if extra is not None: m &= extra[y0:y1, x0:x1]
    t = a[y0 + dy:y1 + dy, x0 + dx:x1 + dx]; t[m] = s[m]; return m
def poly(*pts): im = Image.new('L', (W, H)); ImageDraw.Draw(im).polygon(pts, fill=1); return np.array(im) > 0

# ---- o chão da Ilha: o mar escuro no alto, a espuma, a areia com dunas largas e a trilha pisada
def shore(x, s=0): return 50 + 5 * np.sin(x / 47 + s) + 3 * np.sin(x / 19 + 1 + s * 2)
def beach(seed=1, path=True):
    a = np.zeros((H, W, 3)); sy = shore(xx, seed * 1.7); d = yy - sy
    a[:] = grad([(0, '#28456b'), (16, '#2b567a'), (32, '#3a7489'), (48, '#5aa0a4')], yy)
    w = noise(40, 5, seed + 5); put(a, (w > .55) & (d < -6), '#4d86a0', .45); put(a, (w < -.6) & (d < -10), '#22395f', .5)
    put(a, (noise(22, 3, seed + 9) > .95) & (d < -14), '#8fc3cf', .8)
    sand = d > 0; a[sand] = hx('#e2d1bf'); dune = np.sin((yy * 1.9 + xx * .42) / 21 + noise(120, 60, seed + 2) * 2.4)
    put(a, sand & (dune > .1), '#eadccc'); put(a, sand & (dune < -.75), '#d8c4b4')
    put(a, sand & (d < 9 + 2 * noise(30, 9, seed + 3)), '#cdb8b2'); put(a, sand & (d < 4), '#b3a2ae')
    put(a, (d <= 0) & (d > -3.4 - 1.8 * noise(26, 9, seed + 4)), '#e4e8f6'); put(a, (d <= -3) & (d > -7 - 2.4 * noise(20, 9, seed + 6)) & (noise(12, 4, seed + 7) > -.1), '#a9bfe0')
    if path:  # a areia pisada: só um tom, sem linha
        e = 11 + 2.2 * ragged(26, 40, seed + 11); p = np.abs(yy - 146) < e; put(a, p, '#d5c0ab', .75); put(a, p & (np.abs(yy - 146) < e - 5) & (ragged(18, 6, seed + 12) > .2), '#dccab6', .8)
        r = np.random.default_rng(seed + 13)
        for i in range(26): x, y = r.integers(0, W), 146 + r.integers(-8, 9); m = ((xx - x) / 2.6) ** 2 + ((yy - y) / 1.3) ** 2 < 1; put(a, m, '#bda695', .8)
    return a
# ---- o chão das Ruínas: a grama do Campo e a estrada de lajes vista de cima
def plateau(seed=1, road=True, src=None):
    a = np.zeros((H, W, 3)); a[:] = hx('#8f927b'); n = ragged(34, 12, seed); put(a, n > .35, '#a79c84'); put(a, n > .95, '#b3a68c'); put(a, ragged(46, 16, seed + 20) < -.75, '#7f8574')
    put(a, ragged(70, 30, seed + 30) > 1.05, '#6f7280', .75)
    if road:
        r = np.random.default_rng(seed + 40); pts = []
        for j, y in enumerate((135, 146, 157)):
            x = -10 + j * 9
            while x < W + 20: pts.append((x + r.uniform(-3, 3), y + r.uniform(-1.6, 1.6))); x += r.uniform(15, 26)
        P = np.array(pts); d = np.sqrt((xx[..., None] - P[:, 0]) ** 2 + ((yy[..., None] - P[:, 1]) * 2.3) ** 2); o = np.sort(d, -1); idx = np.argmin(d, -1)
        e = 15.5 + 2.4 * ragged(24, 60, seed + 41); band = np.abs(yy - 146) < e; gone = np.isin(idx, r.choice(len(P), len(P) // 9, replace=False)) & (np.abs(yy - 146) > 5)
        tone = r.integers(0, 4, len(P))[idx]; stone = band & ~gone & (o[..., 1] - o[..., 0] > 2.6)
        put(a, band & ~gone, '#6b6a72'); 
        for k, col in enumerate(('#c3b59d', '#b6a895', '#cdbfa6', '#aba092')): put(a, stone & (tone == k), col)
        up = stone & ~np.roll(stone, 1, 0); put(a, up, '#ddd0b8'); put(a, stone & ~np.roll(stone, -1, 0), '#8f8792')
    if src is not None: top = src[:56]; a[:56] = top
    return a
# ---- o mar aberto: o céu com nuvens, a água funda com o balanço comprido
def sea(seed=1, night=False, waves=False):
    a = np.zeros((H, W, 3)); a[:] = grad([(0, '#c9cfe6'), (14, '#e4dfe6'), (23, '#f0e3d8')], yy); c = ragged(60, 5, seed); put(a, (yy < 20) & (c > .5), '#fbf4ee'); put(a, (yy < 20) & (c > .5) & ~np.roll(c > .5, -2, 0), '#cbbfd8')
    w = yy >= 24; a[w] = grad([(24, '#8fb6c4'), (34, '#5f9bb0'), (70, '#3f7a98'), (130, '#2f5f86'), (216, '#27476f')], yy)[w]
    z = (yy - 24) / 192; k = np.clip(z, .02, 1); u = noise(70, 60, seed + 3)
    s = np.sin(38 * np.sqrt(k) * 2.1 + 1.3 * u + np.sin(xx / 60 + seed)) + .5 * noise(48, 6, seed + 4)
    put(a, w & (s > .82), '#6fa9bb', .5); put(a, w & (s < -.9), '#223d66', .45)
    g = noise(26, 3, seed + 6); put(a, w & (g > 1.05) & (yy > 34), '#a9d6dc', .85)
    return a
def save(name, a): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).resize((960, 432), Image.NEAREST).save(O + name + '.png')
