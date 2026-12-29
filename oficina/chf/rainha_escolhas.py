"""o que foi escolhido para a Rainha: o corpo de cada humor, as cabeças e os pontos (em pixels do jogo, a partir do pé dela, ou da base do pescoço nos de trás)"""
import sys; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
CALMA = 'r105/rainha4-I_64.png'; BRACOS = 'r105/rainha4-H_64.png'
HUMORES = ['calma', 'furia', 'ferida', 'cansada', 'bate']
CORPO = {'calma': (CALMA, BRACOS), 'furia': ('r113/corpo-furia_2.png', BRACOS), 'ferida': ('r113/corpo-ferida_1.png', BRACOS), 'cansada': ('r113/corpo-cansada_3.png', BRACOS), 'bate': ('r113/corpo-bate_2.png', 'dela')}
RESTOS = ['r113/corpo-ninho_2.png']  # a pele que ela larga, com o ovo de nácar dentro e a roda partida
MAO = [(176, 440), (213, 440), (216, 480), (236, 508), (262, 520), (278, 545), (278, 578), (262, 574), (268, 612), (262, 622), (248, 612), (236, 592), (208, 600), (204, 624), (194, 622), (188, 590), (184, 520)]  # em `bate`, a mão que crava na frente da enroscada
JOIAS = dict(zip(['devoradorrei', 'grifo', 'sombra', 'ent', 'kraken', 'dragao', 'reigosma', 'golem', 'avetrovao', 'mamute', 'saporei', 'escorpiao'],
                 [(202, 356), (150, 288), (135, 206), (158, 137), (208, 91), (265, 58), (329, 44), (400, 54), (462, 81), (507, 130), (532, 197), (507, 270)]))
GEM = dict(reigosma='#f2b6e6', dragao='#ff6a2a', kraken='#a86ae6', ent='#8ad04a', avetrovao='#f0c820', sombra='#6a58d8', saporei='#3fb46a', mamute='#9cd8f4', escorpiao='#3a5ae8', grifo='#e6deff', devoradorrei='#ffb03a', golem='#3adcc8')
CABECAS = {'dragao': ('r108/pesc-calmo_92.png', 'r108/pesc-bote_92.png', 'r108/pesc-calmo_92.png', 'r108/pesc-caido_91.png')}
for _k, _c, _b, _x in [('kraken', 1, 1, 3), ('ent', 1, 1, 1), ('golem', 1, 1, 3), ('mamute', 1, 2, 1), ('grifo', 1, 1, 3), ('avetrovao', 1, 1, 1), ('escorpiao', 1, 1, 1), ('devoradorrei', 3, 3, 1), ('saporei', 1, 2, 2), ('sombra', 2, 2, 3)]:
    CABECAS[_k] = (f'r112/{_k}-calmo_{_c}.png', f'r112/{_k}-bote_{_b}.png', f'r112/{_k}-calmo_{_c}.png', f'r112/{_k}-caido_{_x}.png')
CABECAS['reigosma'] = tuple(f'chf/ref/reigosma-{j}_0.png' for j in ('calmo', 'bote', 'calmo', 'caido'))  # r149, com a cor igualada entre as poses (28/12/2026)
# o olho que se fecha na cabeça que já lutou: o meio, os raios e o ponto de onde sai a cor da pálpebra
FECHA = {'reigosma': [(471, 341, 31, 23, 471, 313), (542, 328, 19, 21, 541, 307)], 'pesc': [(469, 364, 9, 17, 450, 372)], 'kraken': [(422, 290, 37, 27, 437, 254)], 'ent': [(444, 327, 17, 10, 432, 345), (518, 333, 11, 9, 508, 350)], 'golem': [(472, 344, 24, 12, 440, 352), (541, 353, 13, 11, 500, 360)], 'grifo': [(474, 326, 21, 17, 500, 300)],
         'avetrovao': [(490, 297, 17, 18, 520, 280)], 'devoradorrei': [(477, 270, 17, 12, 470, 252)], 'saporei': [(441, 241, 31, 25, 450, 290), (531, 246, 13, 24, 505, 285)]}
APAGA = {'golem': [(505, 235, 580, 340)], 'sombra': [(420, 255, 575, 320)], 'escorpiao': [(436, 344, 552, 408)]}  # a luz que se apaga nela: a caixa da runa e dos olhos
# boca e o meio da cabeça com o raio, no calmo e no bote da frente e nos dois de trás; `gola` é a altura em que o pescoço acaba
PONTOS = {'dragao': dict(boca=[[114, -134], [108, -138], [92, -82], [80, -40]], cabeca=[[92, -150, 30], [95, -150, 32], [80, -90, 20], [88, -66, 20]], gola=[-128, -128, -74, -95])}
GOLA = [-128, -128, -74, -90]
for _k, _b, _h, _g in [
    ('kraken', [[109, -152], [123, -137], [90, -102], [78, -62]], [[86, -162, 34], [97, -160, 34], [77, -105, 25], [75, -82, 27]], [-130, -130, -75, -80]),
    ('ent', [[104, -120], [114, -112], [81, -67], [89, -52]], [[94, -139, 34], [99, -144, 35], [74, -89, 25], [86, -67, 24]], [-126, -126, -72, -90]),
    ('golem', [[109, -137], [112, -140], [88, -80], [87, -50]], [[89, -167, 36], [97, -167, 36], [76, -102, 26], [89, -75, 27]], GOLA),
    ('mamute', [[109, -133], [112, -123], [90, -78], [90, -51]], [[91, -168, 36], [92, -168, 36], [72, -103, 26], [80, -88, 27]], [-128, -128, -74, -88]),
    ('grifo', [[126, -138], [123, -143], [104, -78], [106, -46]], [[99, -148, 32], [100, -156, 32], [79, -91, 23], [86, -71, 22]], GOLA),
    ('avetrovao', [[119, -138], [122, -143], [96, -83], [107, -66]], [[101, -156, 32], [107, -158, 32], [83, -93, 23], [92, -83, 23]], GOLA),
    ('escorpiao', [[121, -141], [117, -141], [97, -81], [89, -39]], [[99, -156, 32], [99, -164, 32], [82, -96, 24], [90, -71, 24]], [-128, -128, -72, -90]),
    ('devoradorrei', [[111, -146], [112, -144], [90, -91], [95, -59]], [[91, -151, 36], [97, -146, 36], [75, -91, 26], [88, -71, 25]], GOLA),
    ('saporei', [[119, -147], [119, -142], [97, -87], [103, -67]], [[96, -159, 34], [102, -164, 34], [77, -97, 25], [88, -79, 25]], GOLA),
    ('sombra', [[109, -144], [117, -137], [88, -87], [82, -57]], [[91, -169, 36], [100, -169, 36], [78, -104, 25], [84, -74, 26]], GOLA)]:
    PONTOS[_k] = dict(boca=_b, cabeca=_h, gola=_g)
PONTOS['reigosma'] = dict(boca=[[108, -159], [118, -133], [89, -95], [91, -50]], cabeca=[[93, -166, 35], [101, -160, 35], [78, -100, 26], [81, -77, 26]], gola=GOLA)
PONTOS['devoradorrei']['lanterna'] = [[134, -164], [142, -156]]
TRONO = dict(tras=[[-34, -34], [48, -22]], caido=[[-12, -40], [28, -28]], garra=[34, -16], ovo=[0, -40], cores=GEM)  # onde nascem os pescoços de trás: o da esquerda (espelhado) e o da direita
COROA = [(375, 142), (400, 141), (410, 130), (417, 113), (422, 128), (421, 147), (436, 147), (449, 129), (454, 131), (443, 152), (439, 158), (438, 172), (430, 179), (420, 176), (416, 164), (400, 161), (386, 157), (377, 150)]
def coroa(a):  # a cabeça que dorme perdeu a coroa na pintura: a do corpo calmo, virada com a testa
    from PIL import ImageDraw
    im = Image.open(CALMA).convert('RGB'); g = Image.new('L', im.size); ImageDraw.Draw(g).polygon(COROA, fill=255); c = im.convert('RGBA'); c.putalpha(g)
    c = c.rotate(-33, Image.BICUBIC, center=(405, 152), translate=(9, 21)); m = np.array(c); on = m[..., 3] > 127; a[on] = m[on][:, :3]
def rabo(m, a):  # em `bate`, saem a sombra pintada no chão e o rabo, que as outras poses não têm
    yy, xx = np.mgrid[:m.shape[0], :m.shape[1]]; r, g, b = (a[..., i].astype(int) for i in range(3)); fora = ((xx - 331) / 229) ** 2 + ((yy - 508) / 84) ** 2 > 1
    som = (abs(r - g) < 22) & (b - r > 26) & (r > 118) & (r < 200) & (yy > 500) & fora; m &= ~som; m[(xx < 168) & (yy > 313) & (yy < 480) & fora] = False; m[(xx > 566) & (yy > 520)] = False
    from scipy import ndimage as ndi
    n, q = ndi.label(m); t = ndi.sum(m, n, range(1, q + 1)); m &= np.isin(n, [i + 1 for i in range(q) if t[i] > 400]); return m
SAI = {}
TROCA = {'r113/corpo-furia_2.png': [(431, 272, 496, 332, 104)]}  # a presa que saiu comprida demais vira a roda de trás: a caixa e o claro que é dela
def arruma(f, im):
    from scipy import ndimage as ndi
    a = np.array(im)
    for x0, y0, x1, y1, claro in TROCA.get(f, []):
        c = a[y0:y1, x0:x1].copy(); yy, xx = np.mgrid[y0:y1, x0:x1]; roda = ((xx - 333) / 185) ** 2 + ((yy - 215) / 163) ** 2; m = ndi.binary_dilation((c.min(2) > claro) & (roda < 1.08), iterations=4) & (roda < 1.08)
        d = ndi.distance_transform_edt(m | (roda >= .84), return_indices=True)[1]; a[y0:y1, x0:x1][m] = c[d[0], d[1]][m]; beira = m & (roda >= .84); a[y0:y1, x0:x1][beira] = np.array(Image.open(CALMA).convert('RGB'))[y0:y1, x0:x1][beira]  # a beira da roda é a do corpo calmo, que está no mesmo lugar
    if 'cansada' in f: coroa(a)
    if '-caido_' in f:
        k = f.split('/')[-1].split('-')[0]; yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
        for x, y, rx, ry, px, py in FECHA.get(k, []):
            c = np.median(a[py - 3:py + 4, px - 3:px + 4].reshape(-1, 3), 0); e = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1; a[e] = c.round(); a[e & (yy < y - ry * .3)] = (c * 1.14).clip(0, 255).round()
            linha = (np.abs(yy - (y + ry * (.1 + .5 * (1 - ((xx - x) / rx) ** 2)))) <= 4) & (np.abs(xx - x) <= rx * 1.05); a[linha] = (30, 24, 52)
        for x0, y0, x1, y1 in APAGA.get(k, []):
            c = a[y0:y1, x0:x1].astype(float); luz = (c.max(2) - c.min(2) > 70) & (c.max(2) > 90); g = (c @ [.3, .59, .11])[..., None]; c[luz] = ((c * .35 + g * .65) * .5)[luz]; a[y0:y1, x0:x1] = c.round()
    return Image.fromarray(a)
def mascara(f, m):
    for x0, y0, x1, y1 in SAI.get(f, []): m[y0:y1, x0:x1] = False
    if 'corpo-bate' in f: m = rabo(m, np.array(Image.open(f).convert('RGB')))
    return m
def pousa(f):  # o que ela deixa no chão, na mesma escala dela: o pé é o meio de baixo da pele
    from rainha_jogo import abre, fina, reduz, K
    from scipy import ndimage as ndi
    im = abre(f); m = ndi.binary_fill_holes(fina(im, 40)); q = reduz(im, m, K); ys, xs = np.nonzero(q[..., 3]); return q, (int(round((xs.min() + xs.max() + 1) / 2)), int(ys.max()) + 1)
