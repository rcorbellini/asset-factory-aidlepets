"""salas5.py: monta as 21 plantas novas (8 das Ruínas e 13 da Ilha) sobre os chãos de planta_salas5"""
from planta_salas5 import *
palm, pf = piece('praia', 'palm'); rock, rf = piece('praia', 'rock'); bould, bf = piece('praia', 'boulder')
P, L, _ = scene('praia'); im = P.convert('RGBA'); im.putalpha(Image.fromarray(((L > 1) * 255).astype('uint8')))
folhas = im.crop((0, 452, 128, 600)); folhas2 = im.crop((236, 470, 376, 600))
def solo(s):  # as cores do chão da pintura de antes, para saber o que é peça
    q = np.concatenate([s[62:128].reshape(-1, 3), s[166:].reshape(-1, 3)]); o = [np.median(q, 0)]
    for k in (-1, 1): m = np.sign((q - o[0]).sum(-1)) == k; o.append(np.median(q[m], 0))
    return ['#%02x%02x%02x' % tuple(int(v) for v in c) for c in o]
def ruina(room, seed, n, boxes, road=True, thr=22, least=170, f=None):
    s = old('ruinas-' + room, seed); a = plateau(n, road, s); g = solo(s)
    if f: f(a, s, g)
    for b in boxes: lift(a, s, b, g, thr, least)
    save('ruinas-' + room, a)
def moita(a, x, left):  # o mato do canto, inteiro: a mesma folhagem dos dois lados
    q, f, y, z = (folhas, (0, 148), 222, .46) if left else (folhas2, (140, 130), 226, .5)
    paste(a, q, f, x, y, z, True); paste(a, q, f, x, y, z)
def praia(room, n, palms=((34, 92, .5, 0), (104, 82, .42, 1), (372, 86, .46, 0), (440, 98, .55, 1)), f=None, seed=71, corner=1, path=True):
    s = old('ilha-' + room, seed); a = beach(n, path)
    for x, y, z, k in palms: paste(a, palm, pf, x, y, z, k, (39 * z, 5))
    r = np.random.default_rng(n * 31)
    for i in range(3): x = r.choice([r.integers(20, 150), r.integers(330, 460)]); paste(a, rock, rf, x, r.integers(100, 124), r.uniform(.22, .36), i % 2, (9, 3))
    if f: f(a, s, solo(s))
    if corner: moita(a, 26 if n % 2 else 18, 1); moita(a, 452, 0)
    save('ilha-' + room, a)
def toda(a, s, m): a[m] = s[m]
def elipse(x, y, rx, ry): return ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 < 1
TUDO = (0, 40, 480, 131); FRENTE = (0, 164, 480, 216)
def seca(a, x, y, n=5):  # as pedrinhas caídas
    r = np.random.default_rng(int(x + y))
    for _ in range(n): u, v = x + r.integers(-20, 20), y + r.integers(-4, 5); m = ((xx - u) / 3.4) ** 2 + ((yy - v) / 2.2) ** 2 < 1; put(a, m, '#6b6680'); put(a, m & (yy < v), '#c9bca6')

ruina('guardiao', 71, 1, [TUDO, (0, 166, 190, 216)])
ruina('portal', 71, 2, [TUDO, (0, 170, 150, 216), (380, 170, 480, 216)])
ruina('cripta', 71, 3, [TUDO, (230, 176, 480, 216), (0, 180, 90, 216)], f=lambda a, s, g: (shadow(a, 262, 122, 52, 9), toda(a, s, elipse(248, 97, 55, 33) & (yy < 130))))
def raizes(a, s, g):
    k = (yy >= 126) & (yy < 180) & poly((206, 124), (282, 124), (312, 160), (300, 180), (206, 180), (184, 160)); lum = s @ np.array([.3, .59, .11]); m = k & (s[..., 0] - s[..., 2] > 10) & (lum < 172) & (lum > 60); m = ndi.binary_closing(m, iterations=1); lab, n = ndi.label(m, np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=n + 1); m = (c[lab] > 60) & (lab > 0); shadow(a, 250, 140, 40, 6, .3); a[m] = s[m]
ruina('figueira', 71, 4, [(0, 40, 480, 126), (0, 160, 60, 216)], f=raizes)
ruina('colunas', 71, 5, [(0, 40, 480, 126)], f=lambda a, s, g: [toda(a, s, sum((xx > x - 11) & (xx < x + 11) & (yy > 110) & (yy < 174) for x in (178, 238, 298)) > 0)] + [shadow(a, x * 2 + 8, y, 15, 4) for x, y in ((74, 126), (89, 172), (104, 126), (119, 172), (134, 126), (149, 172), (164, 126))])
ruina('caida', 71, 6, [(0, 40, 170, 131), (300, 40, 480, 131), (0, 172, 150, 216), (380, 172, 480, 216)], f=lambda a, s, g: (shadow(a, 246, 156, 46, 16, .35), toda(a, s, poly((184, 106), (214, 102), (222, 116), (288, 168), (288, 190), (266, 192), (206, 134), (186, 128)))))
def ponte(a, s, g):
    m = poly((178, 56), (300, 56), (312, 216), (182, 216)); m |= (xx > 172) & (xx < 318) & (yy > 98) & (yy < 168); m[:54] = 0; a[m] = s[m]
ruina('ponte', 71, 7, [(0, 40, 176, 131), (320, 40, 480, 131), (326, 164, 480, 216)], f=ponte)
def escada(a, s, g):  # à direita a estrada sobe 24 pixels, com o muro de arrimo embaixo
    up = a.copy(); k = xx >= 262; band = (yy > 104) & (yy < 140); src = np.roll(a, -24, 0); a[k & band] = src[k & band]; g0 = (yy >= 138) & (yy < 162) & k; a[g0] = s[np.clip(yy.astype(int) + 0, 0, 215), xx.astype(int)][g0]
    m = (xx > 198) & (xx < 270) & (yy > 108) & (yy < 164); d = np.min([np.abs(s - hx(c)).sum(-1) for c in g], 0); m &= d > 60; a[m] = s[m]; put(a, k & (yy >= 162) & (yy < 167), '#5d5a86', .4)
ruina('escada', 72, 8, [(0, 40, 196, 131), (276, 40, 480, 104)], f=escada)

def pedra(a, x, y, z, k=0): paste(a, rock, rf, x, y, z, k, (22 * z, 6 * z))
praia('coqueiral', 1, ((30, 90, .5, 0), (188, 112, .74, 0), (306, 116, .66, 1), (404, 88, .46, 0), (456, 98, .55, 1)), lambda a, s, g: (paste(a, palm, pf, 262, 188, .98, 1, (40, 7)), [put(a, ((xx - x) / 4.5) ** 2 + ((yy - y) / 4) ** 2 < 1, c) for x, y in ((212, 164), (232, 172), (222, 158)) for c in ('#4a3450',)]))
def carang(a, s, g):
    pedra(a, 196, 120, .8); pedra(a, 282, 122, 1.25, 1); pedra(a, 244, 116, .45); m = ((xx - 262) / 10) ** 2 + ((yy - 119) / 7) ** 2 < 1; put(a, m, '#23203a'); put(a, ((xx - 262) / 14) ** 2 + ((yy - 125) / 4) ** 2 < 1, '#c7b09c'); pedra(a, 214, 186, .85, 1); pedra(a, 292, 188, 1.05); pedra(a, 140, 178, .35)
praia('caranguejos', 2, f=carang)
def gruta(a, s, g): shadow(a, 268, 122, 50, 9); toda(a, s, poly((192, 90), (206, 68), (230, 56), (258, 58), (284, 74), (304, 92), (284, 108), (262, 122), (218, 122), (194, 110)) | elipse(241, 146, 42, 17) | elipse(241, 116, 20, 22))
praia('gruta', 3, f=gruta, seed=72)
def fogo(a, s, g): shadow(a, 250, 128, 22, 5); lift(a, s, (170, 84, 280, 134), g, 40, 60)
praia('fogueira', 4, f=fogo, seed=72)
def concha(a, s, g): shadow(a, 270, 126, 26, 5); lift(a, s, (222, 88, 312, 130), g, 34, 200)
praia('conchas', 5, f=concha)
praia('cristal', 6, f=lambda a, s, g: (shadow(a, 242, 124, 22, 5), lift(a, s, (196, 76, 284, 128), g, 34, 150)))
def ninho(a, s, g):  # o ninho sobe para trás da trilha, um pouco menor: ele para na frente
    m = elipse(242, 139, 37, 25) & (np.min([np.abs(s - hx(c)).sum(-1) for c in g], 0) > 70); q = np.dstack([s, m * 255.0]).astype('uint8')[112:166, 203:282]; shadow(a, 254, 128, 30, 6); paste(a, Image.fromarray(q, 'RGBA'), (39, 52), 248, 134, .84)
praia('ninho', 7, f=ninho)
def agua(a, m, d):  # a água de um lado, que emenda com a do alto: `d` é a distância da beira
    alto = grad([(0, '#28456b'), (16, '#2b567a'), (32, '#3a7489'), (60, '#3f7f93')], yy); c = grad([(0, '#8fd0c4'), (10, '#5fb3b3'), (28, '#418e9e'), (70, '#2f6f8c'), (240, '#2a5a80')], np.clip(d, 0, 240)); k = np.clip((yy - 26) / 40, 0, 1)[..., None]; k = np.maximum(k, np.clip(1 - d / 30, 0, 1)[..., None])
    a[m] = (alto * (1 - k) + c * k)[m]; w = noise(44, 7, 91); put(a, m & (w > .7) & (d > 14), '#6fb4bd', .5); put(a, m & (w < -.8) & (d > 14), '#27557a', .5); put(a, m & (noise(24, 3, 92) > 1) & (d > 18), '#b5e2e2', .8); put(a, m & (d < 4 + 2 * noise(9, 26, 93)), '#e4e8f6')
def canto(k): return 60 * np.exp(-np.clip(yy - 46, 0, 200) / 9) * k + np.where(yy < 46, 400 * k, 0)
def pier(a, s, g):
    b = 186 + 5 * np.sin(yy / 15) + 3 * np.sin(yy / 6 + 1) - canto(1); m = (xx > b) & ((yy > 46) | (xx > 126)); d = np.where(yy < 46, 60, xx - b); w = (yy > 50) & (d <= 0) & (d > -9 - 3 * noise(20, 24, 94)); put(a, w, '#c2aca9'); agua(a, m, d)
    put(a, (xx > 184) & (xx < 418) & (yy > 156) & (yy < 172) & m, '#234a6c', .55)
    t = s; q = (xx > 178) & (xx < 414) & (yy > 126) & (yy < 170); e = np.abs(t - np.array([84, 60, 68])).sum(-1) < 130; e = ndi.binary_fill_holes(ndi.binary_closing(e & q, iterations=2)); a[e] = t[e]
praia('pier', 8, ((44, 92, .5, 0), (120, 84, .44, 1)), pier, seed=72, corner=0)
def chegada(a, s, g):
    b = 146 + 5 * np.sin(yy / 15) + 3 * np.sin(yy / 6 + 1) + canto(1); m = (xx < b) & ((yy > 46) | (xx < 206)); d = np.where(yy < 46, 60, b - xx); w = (yy > 50) & (d <= 0) & (d > -9 - 3 * noise(20, 24, 95)); put(a, w, '#c2aca9'); agua(a, m, d); moita(a, 452, 0)
praia('chegada', 9, ((214, 90, .46, 0), (296, 84, .42, 1), (372, 92, .5, 0), (440, 100, .56, 1)), chegada, corner=0)
save('ilha-mar', sea(1))
def ondas():  # os vagalhões: cada um com a face escura, a crista clara e a espuma
    a = sea(2); r = np.random.default_rng(5)
    for j, (y0, h) in enumerate(((44, 9), (70, 13), (102, 17), (142, 21), (186, 25))):
        c = y0 + (h * .5) * np.sin(xx / (44 + j * 9) + j * 1.9) + 2 * noise(30, 90, 60 + j); d = yy - c
        put(a, (d > 0) & (d < h * .9), '#22426a', .72); put(a, (d > 0) & (d < h * .4), '#2f6488', .8); put(a, (d <= 0) & (d > -h * .42), '#6aa9ba', .85); t = 1.6 + h * .16 * (1 + noise(16, 60, 70 + j)); put(a, (np.abs(d + 1) < t), '#e4e8f6'); put(a, (d > t) & (d < t + 3) & (noise(9, 5, 80 + j) > .3), '#a9c6de')
    return a
save('ilha-ondas', ondas())
a = sea(3); s = old('ilha-rochedo', 71); toda(a, s, ndi.binary_opening(poly((258, 30), (286, 30), (290, 44), (300, 62), (302, 96), (314, 102), (312, 118), (250, 120), (243, 104), (245, 74), (257, 50)) & ~((s[..., 2] - s[..., 0] > 34) & (s.mean(-1) > 104)), iterations=1)); put(a, (np.abs(((xx - 278) / 48) ** 2 + ((yy - 118) / 9) ** 2 - 1) < .4) & (yy > 113), '#e4e8f6', .9); save('ilha-rochedo', a)
def noite():
    a = sea(4); y = (a @ np.array([.3, .59, .11]))[..., None]; a = y * np.array([.27, .33, .6]) + np.array([10, 12, 34]); k = yy < 24; a[k] = grad([(0, '#14163a'), (23, '#2b2f63')], yy)[k]; r = np.random.default_rng(8)
    for i in range(46): x, yv = r.integers(0, W), r.integers(1, 20); a[yv, x] = hx('#dfe4ff') * r.uniform(.5, 1)
    m = ((xx - 122) / 8) ** 2 + ((yy - 12) / 8) ** 2 < 1; put(a, m, '#fbf3d8'); put(a, m & (((xx - 125) / 7) ** 2 + ((yy - 10) / 7) ** 2 > 1), '#d9cfc0')
    for yv in range(26, 210, 3): w_ = int(4 + (yv - 24) / 11 + r.integers(-3, 6)); x = 122 + r.integers(-4, 5); a[yv:yv + 1 + (yv > 90), max(0, x - w_ // 2):x + w_ // 2] = hx('#b9bfe8') * (.95 - yv / 420)
    return a
save('ilha-noite', noite())
ks = sorted(f[:-4] for f in __import__('os').listdir(O) if not f.endswith('-teste.png')); q = Image.new('RGB', (3 * 484, (len(ks) + 2) // 3 * 220))
for i, k in enumerate(ks): q.paste(Image.open(O + k + '.png').resize((480, 216), Image.NEAREST), (i % 3 * 484, i // 3 * 220))
q.save('/tmp/claude-1000/s/905935378736/scratchpad/planta5.png'); print(ks)
