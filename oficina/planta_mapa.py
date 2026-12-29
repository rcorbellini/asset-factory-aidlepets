"""planta_mapa.py: a planta nova dos dois mapas (324x288): o terreno em manchas e, em cada ponto, um pedaço reduzido da pintura do próprio lugar"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
C = '/home/rcorbellini/aidlepets-bosque/docs/cenas/'; W, H = 324, 288
P = {}
def pintura(k):
    if k not in P: P[k] = Image.open(C + k + '/pintura.png').convert('RGB')
    return P[k]
def cola(t, k, box, at, w, h=None, forma='oval', src=None):
    a = (src or pintura(k)).crop(box); h = h or round(a.height * w / a.width); a = a.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w * 4, h * 4)); d = ImageDraw.Draw(m)
    d.ellipse((0, 0, w * 4 - 1, h * 4 - 1), fill=255) if forma == 'oval' else d.rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), 20 if forma == 'caixa' else 60, fill=255)
    t.paste(a, (round(at[0] - w / 2), round(at[1] - h / 2)), m.resize((w, h), Image.LANCZOS))
def manchas(t, box, cores, n, r, seed):
    g = np.random.default_rng(seed); d = ImageDraw.Draw(t)
    for i in range(n):
        x, y = g.integers(box[0], box[2]), g.integers(box[1], box[3]); s = g.integers(r[0], r[1]); d.ellipse((x - s, y - s * .45, x + s, y + s * .45), fill=cores[i % len(cores)])
def copas(t, box, n, seed, cores=(('#2c4a4a', '#47704f', '#6f9a58'),), r=(5, 9)):
    g = np.random.default_rng(seed); d = ImageDraw.Draw(t); pts = sorted([(g.integers(box[1], box[3]), g.integers(box[0], box[2]), g.integers(*r), int(g.integers(0, len(cores)))) for _ in range(n)])
    for y, x, s, k in pts:
        a, b, c = cores[k]; d.ellipse((x - s, y - s, x + s, y + s * .8), fill=a); d.ellipse((x - s + 1, y - s, x + s - 2, y + s * .4), fill=b); d.ellipse((x - s * .6, y - s * .9, x + s * .2, y - s * .1), fill=c)
def estrada(t, pts, w=5, cor='#d8bc8c', borda='#9a7d6a'):
    d = ImageDraw.Draw(t)
    for c, k in ((borda, w + 2), (cor, w)):
        d.line(pts, fill=c, width=k, joint='curve')
        for x, y in pts: d.ellipse((x - k / 2, y - k / 2, x + k / 2, y + k / 2), fill=c)
def curva(*p, n=12):  # Catmull-Rom pelos pontos
    p = [p[0], *p, p[-1]]; out = []
    for i in range(1, len(p) - 2):
        a, b, c, e = [np.array(q, float) for q in p[i - 1:i + 3]]
        for k in range(n): u = k / n; out.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3)))
    return out + [tuple(p[-1])]
def serra(t, base, picos, neve='#e6ecf6', luz='#a9bad2', sombra='#7485a8'):
    d = ImageDraw.Draw(t)
    for x, topo, w in picos:
        d.polygon([(x - w, base), (x, topo), (x + w, base)], fill=luz); d.polygon([(x, topo), (x + w, base), (x + w * .1, base)], fill=sombra)
        h = (base - topo) * .42; d.polygon([(x - w * .42, topo + h), (x, topo), (x + w * .42, topo + h), (x + w * .15, topo + h * .8), (x - w * .1, topo + h * 1.15)], fill=neve)

def vale():
    t = Image.new('RGB', (W, H), '#a9b87e'); d = ImageDraw.Draw(t)
    for y in range(0, 90): d.line([0, y, W, y], fill=['#e8d9c0', '#d9cfca', '#c5c6d4', '#b3bfd6'][min(3, y // 14)])
    serra(t, 92, [(18, 34, 34), (92, 26, 36), (206, 30, 34), (60, 48, 26), (176, 44, 26), (236, 46, 28), (140, 14, 46), (118, 56, 22), (12, 58, 20), (196, 62, 22)])
    manchas(t, (0, 100, W, 250), ['#9dae74', '#b6c288', '#a3b57c', '#8fa56e'], 70, (8, 26), 3)
    copas(t, (0, 88, 215, 96), 34, 5, (('#25424c', '#3a6152', '#567c56'),), (4, 7))
    # o mar, a praia
    costa = curva((-10, 252), (40, 256), (90, 258), (150, 250), (200, 252), (250, 240), (300, 232), (340, 228))
    d.polygon([*costa, (W + 9, H + 9), (-9, H + 9)], fill='#e3cda2'); d.polygon([*[(x, y + 14) for x, y in costa], (W + 9, H + 9), (-9, H + 9)], fill='#dff0ee'); d.polygon([*[(x, y + 17) for x, y in costa], (W + 9, H + 9), (-9, H + 9)], fill='#3f93a0'); d.polygon([*[(x, y + 27) for x, y in costa], (W + 9, H + 9), (-9, H + 9)], fill='#2c6f8c')
    # o vulcão e o paredão da gruta
    d.polygon([(205, 118), (262, 42), (296, 42), (345, 118)], fill='#4b3f5e'); d.polygon([(280, 42), (296, 42), (345, 118), (270, 118)], fill='#38304e'); d.ellipse((260, 36, 298, 48), fill='#ff9a3c')
    for p in (((272, 46), (268, 62), (262, 80)), ((288, 46), (292, 66), (300, 88)), ((279, 47), (280, 58), (278, 70))): d.line(p, fill='#ff7a2c', width=3)
    d.polygon([(248, 116), (330, 112), (330, 226), (292, 226), (262, 196), (250, 160)], fill='#5d4a80'); d.polygon([(248, 116), (330, 112), (330, 128), (252, 130)], fill='#75619c')
    cola(t, 'gruta', (28, 8, 112, 84), (292, 160), 46, 42); cola(t, 'gruta', (195, 8, 300, 98), (314, 196), 30, 26); cola(t, 'gruta', (275, 460, 350, 560), (266, 150), 16, 20)
    # o rio, do pé da serra ao mar
    rio = curva((166, 88), (170, 108), (160, 130), (166, 152), (150, 172), (156, 200), (168, 226), (166, 262)); estrada(t, rio, 7, '#4fa3b4', '#3d6b78')
    # as estradas
    for r in ([(176, 180), (158, 156), (118, 176), (84, 172)], [(118, 176), (112, 140), (114, 122)], [(114, 104), (120, 90), (140, 72)], [(140, 74), (100, 70), (56, 66)], [(176, 180), (196, 150), (212, 132)], [(212, 122), (240, 116), (262, 100)],
              [(176, 184), (214, 196), (244, 212)], [(178, 184), (188, 216), (194, 250)], [(174, 188), (150, 206), (132, 224)], [(128, 228), (96, 226), (62, 236)], [(14, 118), (44, 122), (78, 112), (100, 116)], [(236, 150), (262, 170), (284, 176)], [(212, 132), (236, 150)]): estrada(t, curva(*r))
    # a mata
    copas(t, (0, 136, 74, 206), 60, 8, (('#25424c', '#3f6b52', '#6f9a58'), ('#2c4a4a', '#4d7a55', '#86a95c')), (6, 11))
    # cada lugar, reduzido da pintura dele
    cola(t, 'bosque', (0, 0, 175, 205), (36, 168), 50, 58); cola(t, 'pico', (5, 42, 148, 182), (142, 62), 38, 36); cola(t, 'arena', (0, 5, 376, 432), (112, 122), 70, 58)
    cola(t, 'rancho', (14, 4, 172, 160), (100, 182), 40, 38); cola(t, 'rancho', (0, 395, 120, 525), (128, 194), 22, 18, 'caixa'); cola(t, 'praca', (62, 240, 312, 400), (184, 184), 60, 38); cola(t, 'praca', (52, 115, 150, 215), (184, 178), 22, 22); cola(t, 'praca', (270, 95, 376, 190), (214, 168), 20, 18)
    cola(t, 'campo', (60, 12, 330, 108), (214, 116), 54, 20, 'caixa'); d.ellipse((186, 122, 244, 146), fill='#d9bb8a'); cola(t, 'campo', (328, 170, 362, 320), (238, 132), 6, 24, 'caixa')
    cola(t, 'pedreira', (5, 5, 130, 205), (46, 230), 26, 40, 'caixa'); d.polygon([(24, 246), (30, 226), (92, 222), (98, 250), (60, 256)], fill='#b9a68c'); cola(t, 'pedreira', (5, 5, 130, 205), (48, 228), 26, 42); cola(t, 'pedreira', (240, 212, 316, 275), (78, 240), 24, 20)
    for k, b, at in (('feira', (38, 112, 152, 218), (120, 226)), ('feira', (226, 112, 342, 218), (144, 226)), ('feira', (38, 286, 152, 402), (120, 245)), ('feira', (226, 286, 342, 402), (144, 245))): cola(t, k, b, at, 22, 21, 'caixa')
    cola(t, 'forte', (85, 180, 292, 392), (246, 226), 44, 26); cola(t, 'forte', (52, 0, 328, 192), (246, 206), 58, 36, 'caixa')
    cola(t, 'praia', (4, 120, 102, 292), (206, 252), 20, 34); cola(t, 'praia', (288, 340, 372, 442), (184, 262), 16, 18)
    d.ellipse((268, 256, 322, 282), fill='#dff0ee'); d.ellipse((271, 257, 319, 279), fill='#e3cda2'); d.ellipse((280, 256, 310, 272), fill='#8fae62'); cola(t, 'praia', (4, 120, 102, 292), (290, 252), 20, 34); cola(t, 'praia', (4, 120, 102, 292), (304, 256), 14, 26)
    # as ruínas e a placa da trilha
    v = Image.open('r16/valeC_72.png').convert('RGB'); cola(t, None, (96, 18, 230, 124), (50, 56), 48, 38, 'oval', v); d.rectangle((18, 100, 20, 118), fill='#5c3a2a'); d.rectangle((9, 100, 29, 108), fill='#b8875a')
    copas(t, (76, 150, 86, 208), 6, 21); copas(t, (222, 164, 250, 186), 5, 22); copas(t, (60, 100, 84, 112), 4, 23); copas(t, (150, 104, 156, 130), 3, 24); copas(t, (92, 206, 112, 212), 3, 25)
    return t

def fronteira():
    t = Image.new('RGB', (W, H), '#8f9a6c'); d = ImageDraw.Draw(t)
    for y in range(0, 110): d.line([0, y, W, y], fill=['#4b4474', '#5d5286', '#7a6596', '#9c7ba2', '#c398a8', '#e0b5a8'][min(5, y // 17)])
    g = np.random.default_rng(4)
    for _ in range(40): x, y = g.integers(0, W), g.integers(0, 50); d.point((x, y), fill='#f0e6ff')
    serra(t, 112, [(170, 74, 30), (216, 84, 26), (260, 78, 34), (308, 70, 36)], '#b7a3c4', '#8d7ea6', '#746890')
    d.polygon([*curva((-5, 110), (60, 104), (130, 108), (200, 104), (270, 106), (330, 102)), (W, H), (0, H)], fill='#8f9a6c'); manchas(t, (0, 112, W, H), ['#84906286'[:7], '#9da878', '#7d8a5e'], 60, (8, 24), 9)
    # a neve, o brejo, a areia e a rocha roxa, com a beira rasgada
    def regiao(box, cor, cores, n, seed):
        d.ellipse(box, fill=cor); r = np.random.default_rng(seed); cx, cy, rx, ry = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
        for k in range(46): a = k / 46 * 6.283; s = r.integers(5, 14); x, y = cx + rx * np.cos(a), cy + ry * np.sin(a); d.ellipse((x - s, y - s * .6, x + s, y + s * .6), fill=cor)
        for i in range(n): a, q = r.random() * 6.283, r.random() ** .5 * .9; x, y, s = cx + rx * q * np.cos(a), cy + ry * q * np.sin(a), r.integers(5, 18); d.ellipse((x - s, y - s * .4, x + s, y + s * .4), fill=cores[i % len(cores)])
    regiao((-30, 86, 126, 150), '#d6e0ee', ['#c2d0e6', '#e6eef8', '#b6c6e0'], 26, 1); regiao((-30, 176, 120, 268), '#6f8a68', ['#5f7c62', '#7f9a70', '#557260'], 26, 2)
    regiao((196, 128, 350, 246), '#dcbc88', ['#cfab7c', '#e8cc9c', '#c59d78'], 28, 3); regiao((112, 226, 232, 300), '#5c4c78', ['#4d4068', '#6c5a88', '#443860'], 22, 4)
    serra(t, 116, [(24, 44, 34), (92, 50, 32), (58, 24, 42)], '#f2f7ff', '#bcd2ea', '#8aa6cc'); cola(t, 'geleira', (78, 8, 312, 135), (60, 104), 84, 46)
    # os caminhos que saem do portão
    for r in ([(160, 160), (130, 140), (96, 128), (66, 124)], [(160, 164), (130, 182), (100, 192), (78, 200)], [(164, 164), (196, 170), (226, 172), (250, 176)], [(162, 168), (166, 200), (170, 226), (172, 244)], [(166, 158), (190, 136), (212, 120)]): estrada(t, curva(*r), 6, '#c9ad84', '#8d7566')
    cola(t, 'pantano', (0, 440, 120, 600), (30, 232), 56, 46); cola(t, 'pantano', (120, 478, 205, 600), (74, 226), 30, 42); cola(t, 'pantano', (0, 0, 180, 110), (48, 200), 78, 36, 'oval'); cola(t, 'pantano', (300, 110, 370, 170), (100, 226), 20, 16)
    cola(t, 'dunas', (200, 0, 376, 160), (262, 168), 66, 58); cola(t, 'dunas', (2, 95, 80, 185), (214, 196), 24, 26); cola(t, 'dunas', (200, 400, 376, 600), (290, 216), 54, 46)
    cola(t, 'cidadela', (0, 430, 110, 600), (228, 74), 60, 46); cola(t, 'cidadela', (95, 0, 275, 130), (232, 48), 70, 50); cola(t, 'cidadela', (115, 440, 265, 600), (226, 88), 26, 34)
    for x, y, r in ((196, 78, 13), (268, 78, 14), (210, 88, 9), (250, 90, 10)): d.ellipse((x - r, y - r * .5, x + r, y + r * .5), fill='#e6d6ea')
    cola(t, 'abismo', (85, 0, 310, 130), (172, 244), 78, 44); cola(t, 'abismo', (60, 490, 310, 600), (172, 272), 88, 34)
    # o portão de volta ao vale
    f = Image.open('r16/fronteiraC_72.png').convert('RGB'); cola(t, None, (408, 226, 556, 388), (162, 142), 36, 42, 'caixa', f)
    copas(t, (4, 186, 26, 200), 4, 31, (('#2c4a4a', '#47704f', '#6f9a58'),)); copas(t, (120, 196, 150, 214), 4, 32, (('#3c4a44', '#5f7a52', '#8a9c5c'),)); copas(t, (186, 206, 204, 220), 3, 33, (('#3c4a44', '#5f7a52', '#8a9c5c'),))
    return t
if __name__ == "__main__":
  for n, f in (("vale", vale), ("fronteira", fronteira)):
      t = f(); t.save(f"planta/mapa/{n}-nova.png"); t.resize((W * 3, H * 3), Image.BICUBIC).save(f'planta/mapa/{n}-nova-3x.png'); t.resize((W * 2, H * 2), Image.NEAREST).save(f'planta/mapa/{n}-nova-2x.png')
