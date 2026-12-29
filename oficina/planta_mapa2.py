"""planta_mapa2.py: a segunda planta dos mapas: o melhor de cada semente da primeira pintura, sem as molduras ovais, com o terreno contínuo"""
import numpy as np, json
from PIL import Image, ImageDraw, ImageFilter
from planta_mapa import curva, copas, W, H
def abre(n): return Image.open(n).convert('RGB').resize((W, H), Image.LANCZOS)
def leva(t, src, pts, solta=1.2):
    """traz um pedaço (polígono) de outra semente"""
    m = Image.new('L', (W * 4, H * 4)); ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in pts], fill=255); m = m.resize((W, H), Image.LANCZOS)
    t.paste(src, (0, 0), m.filter(ImageFilter.GaussianBlur(solta)))
def solo(t, pts, cores, seed, n=26, r=(3, 9), borda=3):
    """uma mancha de chão de beira rasgada: o polígono e bolas nas beiras, com manchas de tom por dentro"""
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); d.polygon(pts, fill=255); g = np.random.default_rng(seed)
    P = np.array(pts + pts[:1], float)
    for a, b in zip(P[:-1], P[1:]):
        k = max(1, int(np.hypot(*(b - a)) / 4))
        for i in range(k): x, y = a + (b - a) * i / k; s = g.integers(1, borda + 2); d.ellipse((x - s * 1.6, y - s, x + s * 1.6, y + s), fill=255)
    t.paste(Image.new('RGB', (W, H), cores[0]), (0, 0), m); q = Image.new('RGB', (W, H)); e = Image.new('L', (W, H)); dq, de = ImageDraw.Draw(q), ImageDraw.Draw(e)
    x0, y0 = P.min(0); x1, y1 = P.max(0)
    for i in range(n): x, y, s = g.uniform(x0, x1), g.uniform(y0, y1), g.integers(*r); c = cores[1 + i % (len(cores) - 1)]; dq.ellipse((x - s, y - s * .4, x + s, y + s * .4), fill=c); de.ellipse((x - s, y - s * .4, x + s, y + s * .4), fill=255)
    t.paste(q, (0, 0), Image.fromarray(np.minimum(np.array(m), np.array(e))))
def trilha(t, pts, w=4, cores=('#d9bd8f', '#c9a97c', '#e6cda0'), seed=1):
    """a estrada de terra: a largura varia e a beira é rasgada, sem contorno"""
    d = ImageDraw.Draw(t); g = np.random.default_rng(seed)
    for i, (x, y) in enumerate(pts): s = w / 2 + g.uniform(-.6, .8); d.ellipse((x - s * 1.25, y - s * .8, x + s * 1.25, y + s * .8), fill=cores[0])
    for i, (x, y) in enumerate(pts):
        if i % 3 == 0: d.point((x + g.integers(-1, 2), y + g.integers(-1, 1)), fill=cores[1 + i % 2])
def rio(t, pts, larg, seed=2):
    d = ImageDraw.Draw(t); g = np.random.default_rng(seed)
    for cor, e in (('#6d8f63', 2.2), ('#cfe3cf', 1.0), ('#4c9fb0', 0), ('#6fbcc4', -1.6)):
        for i, (x, y) in enumerate(pts): s = max(.6, larg(i / len(pts)) / 2 + e * .8 + (g.uniform(-.4, .4) if e >= 0 else 0)); d.ellipse((x - s * 1.2, y - s * .7, x + s * 1.2, y + s * .7), fill=cor)
def nuvem(t, x, y, w, cores=('#d9c8d2', '#f6e9dd', '#fff8ea')):
    d = ImageDraw.Draw(t); g = np.random.default_rng(int(x * 7 + y))
    for c, dy, k in ((cores[0], 1, 1), (cores[1], 0, .96), (cores[2], -1, .7)):
        for i in range(6): u = i / 5 - .5; s = w * (.22 - .22 * abs(u)) * k + 1; d.ellipse((x + u * w - s * 1.4, y + dy - s * .7, x + u * w + s * 1.4, y + dy + s * .5), fill=c)

GR = ('#a3b47c', '#95a870', '#b0c088', '#8a9e6a')
def vale():
    a, b, c = (abre(f'r18/valeN_{s}.png') for s in (73, 72, 71)); t = a.copy(); d = ImageDraw.Draw(t)
    # o céu com nuvens baixas atrás da serra (só onde é céu)
    ceu = np.array(t).astype(int); m = (ceu.min(2) > 205) & (np.arange(H)[:, None] < 62) & (ceu[..., 0] - ceu[..., 2] > 12); s = Image.new('RGB', (W, H)); ds = ImageDraw.Draw(s)
    for y in range(62): ds.line((0, y, W, y), fill=['#f4dcc0', '#f7e5c8', '#fbeed2', '#fff4dc'][min(3, y // 15)])
    for x, y, w in ((34, 30, 60), (96, 14, 50), (200, 22, 66), (240, 40, 48), (312, 20, 40), (170, 46, 40)): nuvem(s, x, y, w)
    t.paste(s, (0, 0), Image.fromarray((m * 255).astype('uint8')))
    # o chão do vale por baixo de tudo: refaço onde estavam as estradas, o rio e as molduras
    solo(t, [(60, 116), (84, 112), (86, 128), (118, 152), (148, 150), (150, 98), (178, 98), (180, 126), (214, 148), (250, 150), (250, 196), (196, 210), (196, 244), (150, 246), (150, 236), (112, 226), (112, 214), (84, 206), (80, 150), (52, 128), (8, 128), (8, 116)], GR, 5, 40)
    copas(t, (0, 90, 74, 97), 26, 41, (('#25424c', '#3a6152', '#567c56'),), (4, 7)); copas(t, (150, 88, 226, 96), 26, 42, (('#25424c', '#3a6152', '#567c56'),), (4, 7)); copas(t, (100, 88, 118, 94), 5, 43, (('#25424c', '#3a6152', '#567c56'),), (4, 6))
    # o rio nasce na serra, passa atrás da praça e abre no mar
    r = curva((166, 90), (170, 104), (163, 120), (170, 138), (160, 156), (150, 172), (150, 192), (160, 212), (170, 232), (168, 254), n=22); rio(t, r, lambda u: 3 + 7 * u)
    # as estradas
    for i, q in enumerate(([(176, 176), (160, 160), (136, 160), (120, 172), (106, 176)], [(120, 172), (112, 160), (112, 146)], [(110, 102), (122, 90), (138, 78)], [(124, 88), (104, 74), (78, 66)], [(184, 168), (194, 152), (206, 140)], [(236, 112), (252, 104), (262, 98)],
                           [(212, 184), (222, 192), (232, 200)], [(184, 200), (188, 220), (196, 244)], [(160, 196), (150, 208), (142, 216)], [(112, 226), (100, 228), (92, 230)], [(16, 120), (40, 124), (62, 118), (78, 114)], [(236, 140), (256, 156), (278, 170)])): trilha(t, curva(*q, n=16), 5, seed=i)
    # as pontes onde a estrada cruza o rio
    for x, y in ((160, 160), (151, 205)): d.rectangle((x - 8, y - 3, x + 8, y + 3), fill='#4a2f2a'); d.rectangle((x - 8, y - 2, x + 8, y + 1), fill='#b98a5c'); [d.line((x + k, y - 2, x + k, y + 1), fill='#8a5f43') for k in range(-6, 8, 4)]
    # cada lugar, do melhor desenho
    leva(t, a, [(78, 100), (112, 92), (148, 104), (150, 128), (134, 146), (94, 148), (76, 130)]); leva(t, a, [(82, 172), (100, 152), (124, 168), (142, 180), (140, 198), (112, 200), (82, 196)]); leva(t, a, [(154, 176), (170, 164), (200, 164), (214, 176), (212, 192), (196, 200), (168, 200), (154, 190)])
    leva(t, a, [(200, 160), (214, 154), (222, 162), (220, 176), (206, 176)]); leva(t, a, [(188, 128), (206, 104), (250, 110), (252, 132), (232, 146), (190, 144)]); leva(t, a, [(214, 192), (218, 178), (278, 178), (282, 214), (268, 236), (230, 236), (212, 216)]); leva(t, a, [(108, 206), (156, 206), (158, 246), (108, 246)])
    leva(t, b, [(22, 244), (28, 218), (36, 202), (60, 206), (98, 218), (98, 246), (70, 258), (36, 256)]); leva(t, a, [(124, 36), (146, 28), (164, 40), (164, 72), (126, 74)])
    # a árvore-mãe ganha a copa: a mata fecha por cima e o tronco com as raízes fica à mostra
    solo(t, [(14, 172), (60, 172), (64, 190), (40, 204), (12, 196)], ('#6d8262', '#5d7358', '#7d926a'), 7, 14); leva(t, a, [(20, 158), (52, 158), (58, 188), (38, 196), (14, 188)], 2)
    copas(t, (0, 128, 78, 152), 46, 8, (('#25424c', '#3f6b52', '#6f9a58'), ('#2c4a4a', '#4d7a55', '#86a95c')), (7, 12)); copas(t, (0, 150, 14, 204), 12, 9, (('#25424c', '#3f6b52', '#6f9a58'),), (6, 9)); copas(t, (62, 148, 80, 200), 10, 10, (('#25424c', '#3f6b52', '#6f9a58'),), (6, 9)); copas(t, (10, 196, 60, 206), 9, 11, (('#25424c', '#3f6b52', '#6f9a58'),), (5, 7))
    # o paredão da gruta: camadas de rocha e a boca sem moldura
    pr = ('#5a4a7e', '#4d3f70', '#6a5a90', '#443864'); m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(250, 124), (258, 116), (288, 118), (324, 112), (324, 228), (300, 228), (280, 212), (282, 190), (266, 176), (252, 164)], fill=255); q = t.copy(); solo(q, [(250, 124), (258, 116), (288, 118), (324, 112), (324, 228), (300, 228), (280, 212), (282, 190), (266, 176), (252, 164)], pr, 12, 60, (4, 14)); dq = ImageDraw.Draw(q)
    for y in range(122, 226, 11): x = 250; g = np.random.default_rng(y); [dq.line((x + k * 12, y + g.integers(-3, 4), x + k * 12 + 9, y + g.integers(-3, 4)), fill='#382d56') for k in range(7)]
    t.paste(q, (0, 0), m); d = ImageDraw.Draw(t); d.polygon([(272, 180), (274, 156), (284, 142), (298, 142), (308, 154), (310, 180), (292, 186)], fill='#2b2246'); leva(t, a, [(276, 178), (278, 158), (286, 146), (296, 146), (305, 156), (306, 176), (292, 184)], .8); leva(t, a, [(262, 150), (268, 142), (276, 148), (274, 160), (264, 162)], .8); leva(t, a, [(302, 196), (308, 184), (322, 186), (323, 206), (308, 208)], .8); trilha(t, curva((252, 162), (268, 176), (284, 182), n=12), 5)
    # o vulcão: as nervuras
    for x0, y0, x1, y1 in ((262, 48, 236, 96), (270, 52, 256, 108), (292, 52, 308, 104), (298, 48, 320, 90)): d.line((x0, y0, (x0 + x1) / 2 + 3, (y0 + y1) / 2, x1, y1), fill='#2b2440', width=2); d.line((x0 - 2, y0, (x0 + x1) / 2 + 1, (y0 + y1) / 2, x1 - 2, y1), fill='#6b5a7c', width=1)
    copas(t, (222, 164, 232, 176), 3, 22); copas(t, (240, 160, 252, 172), 4, 23); copas(t, (146, 104, 156, 126), 4, 24); copas(t, (176, 100, 184, 118), 3, 25); copas(t, (96, 200, 110, 210), 3, 26); copas(t, (56, 100, 80, 108), 4, 27)
    # a praia: o coqueiro e o barco sem a moldura clara
    solo(t, [(172, 250), (180, 240), (222, 236), (226, 248), (212, 254), (190, 262)], ('#e6cfa4', '#d9bf94', '#f0dcb4'), 13, 10); leva(t, a, [(196, 262), (199, 238), (188, 230), (206, 222), (218, 230), (210, 240), (206, 262)], .6); leva(t, a, [(176, 264), (178, 254), (194, 250), (194, 260), (182, 268)], .6)
    solo(t, [(276, 262), (300, 258), (314, 266), (300, 274), (280, 272)], ('#e6cfa4', '#d9bf94', '#f0dcb4'), 14, 8); copas(t, (284, 262, 306, 266), 6, 28, (('#3a6152', '#5f8a58', '#8aac62'),), (3, 5)); leva(t, a, [(286, 268), (290, 250), (280, 242), (296, 236), (314, 246), (306, 256), (302, 268)], .6)
    return t
def fronteira():
    a, b, c = (abre(f'r18/fronteiraN_{s}.png') for s in (73, 72, 71)); t = a.copy(); d = ImageDraw.Draw(t)
    leva(t, c, [(12, 116), (18, 92), (56, 78), (100, 88), (106, 116), (100, 122), (14, 122)]); GF = ('#94a070', '#87935f', '#a3ae7e', '#7a875a')
    solo(t, [(92, 122), (132, 116), (196, 118), (216, 112), (300, 112), (324, 112), (324, 130), (236, 128), (190, 160), (190, 214), (140, 222), (120, 252), (0, 256), (0, 288), (104, 288), (108, 246), (72, 240), (90, 200), (120, 172), (128, 150), (84, 138)], GF, 5, 60); solo(t, [(232, 254), (300, 244), (324, 238), (324, 288), (244, 288)], GF, 6, 24)
    solo(t, [(0, 112), (30, 118), (70, 122), (108, 112), (122, 104), (134, 112), (128, 128), (108, 138), (70, 142), (30, 146), (0, 148)], ('#dfe7f3', '#cbd8ea', '#f0f5fc'), 7, 24); leva(t, c, [(12, 118), (18, 92), (56, 78), (100, 88), (106, 116), (100, 122), (14, 122)])
    # o brejo: a árvore velha, a água de beira rasgada com as vitórias-régias e o passadiço
    solo(t, [(0, 196), (30, 188), (84, 186), (104, 204), (98, 236), (60, 254), (0, 250)], ('#6c8464', '#5c7459', '#7c9470'), 8, 24); solo(t, [(2, 222), (20, 212), (56, 210), (82, 220), (78, 236), (46, 246), (10, 242)], ('#2f5a62', '#284c58', '#3c7072'), 9, 14); solo(t, [(84, 204), (100, 202), (106, 210), (94, 216)], ('#2f5a62', '#284c58', '#3c7072'), 10, 5)
    leva(t, a, [(10, 160), (14, 136), (56, 124), (104, 136), (104, 162), (76, 176), (70, 206), (34, 206), (28, 176)]); g = np.random.default_rng(3)
    for i in range(16): x, y = g.integers(8, 76), g.integers(218, 240); d.ellipse((x - 3, y - 1, x + 3, y + 1), fill=['#6fa268', '#588a5c'][i % 2]); (i % 3 == 0) and d.ellipse((x - 1, y - 3, x + 1, y - 1), fill='#f0a6c4')
    for i, (x, y) in enumerate(curva((78, 200), (86, 208), (84, 220), (76, 230), n=5)): d.line((x - 6, y, x + 6, y), fill='#5a3a30', width=3); d.line((x - 5, y - 1, x + 5, y - 1), fill='#a87a55')
    # as dunas com cristas e o oásis
    for x, y, w in ((236, 214, 34), (276, 128, 30), (210, 180, 20), (300, 232, 28)): d.arc((x - w, y - 7, x + w, y + 9), 190, 350, fill='#f3ddb0', width=2); d.arc((x - w, y - 5, x + w, y + 11), 200, 350, fill='#c79f76', width=2)
    leva(t, a, [(206, 160), (222, 164), (220, 184), (206, 184), (202, 172)], .8)
    # o abismo: a fenda desce até a beira do mapa, sem moldura
    solo(t, [(112, 238), (130, 226), (206, 226), (226, 240), (226, 264), (212, 288), (124, 288), (110, 262)], ('#56466f', '#48395f', '#66567f', '#3d3052'), 11, 40, (4, 12)); solo(t, [(130, 256), (146, 250), (196, 250), (210, 258), (206, 288), (134, 288)], ('#241a38', '#1a1230', '#33264c'), 12, 12); leva(t, a, [(130, 250), (136, 226), (170, 216), (206, 226), (216, 252), (196, 256), (150, 256)]); leva(t, a, [(134, 288), (138, 264), (170, 256), (204, 266), (206, 288)], 2)
    # as estradas
    for i, q in enumerate(([(158, 166), (140, 152), (118, 140), (92, 126)], [(158, 170), (136, 178), (112, 192), (92, 202)], [(168, 168), (194, 170), (222, 176)], [(162, 172), (164, 196), (168, 222)], [(168, 164), (190, 146), (208, 130), (222, 122)])): trilha(t, curva(*q, n=16), 5, ('#cdb088', '#bb9b74', '#dcc49a'), seed=i)
    leva(t, a, [(140, 160), (142, 120), (182, 120), (184, 160)], .6); solo(t, [(140, 116), (184, 116), (184, 128), (176, 120), (148, 120), (140, 130)], GF, 14, 4, borda=1); leva(t, a, [(148, 158), (148, 130), (156, 122), (168, 122), (176, 130), (176, 158)], .5)
    copas(t, (112, 182, 134, 196), 5, 32, (('#3c4a44', '#5f7a52', '#8a9c5c'),)); copas(t, (188, 206, 206, 218), 5, 33, (('#3c4a44', '#5f7a52', '#8a9c5c'),)); copas(t, (0, 150, 12, 176), 4, 34, (('#3c4a44', '#5f7a52', '#8a9c5c'),)); copas(t, (240, 252, 270, 262), 4, 35, (('#3c4a44', '#5f7a52', '#8a9c5c'),))
    # o céu do fim da tarde, com nuvens compridas
    for x, y, w in ((120, 40, 60), (170, 22, 44), (190, 64, 50), (30, 18, 40), (300, 84, 40)): nuvem(t, x, y, w, ('#8d7bb0', '#c4a3c4', '#e8c6d0'))
    leva(t, a, [(182, 92), (196, 34), (232, 14), (290, 30), (318, 60), (316, 84), (262, 118), (212, 110)], 2); leva(t, a, [(0, 110), (0, 70), (28, 34), (44, 44), (60, 18), (96, 60), (124, 112)], 1)
    leva(t, c, [(12, 118), (18, 92), (56, 78), (100, 88), (106, 116), (100, 122), (14, 122)])
    return t
if __name__ == '__main__':
    P = json.load(open('p18.json')); Q = {}
    for n, f in (('vale', vale), ('fronteira', fronteira)):
        t = f(); t.save(f'planta/mapa/{n}-v2.png'); t.resize((976, 864), Image.BICUBIC).save(f'planta/mapa/{n}-v2-3x.png')
        o = dict(P[n + 'N']); o['refs'] = [f'planta/mapa/{n}-v2-3x.png', 'planta/mapa/estilo-3x.png']; Q[n + 'P'] = o
    json.dump(Q, open('p22.json', 'w'), indent=1)
