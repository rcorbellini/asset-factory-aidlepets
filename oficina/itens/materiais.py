"""o segundo e o terceiro material de cada raridade: a mesma peça, com a cor girada tom a tom. A pedra (o verde puro), os pespontos, a lente e a correia de couro ficam."""
import sys; sys.path.insert(0, 'itens')
from icone import *
import colorsys
def _hsv(c): return np.array([colorsys.rgb_to_hsv(*(x / 255 for x in p)) for p in c.reshape(-1, 3)]).reshape(c.shape)
def _rgb(h): return np.array([[round(x * 255) for x in colorsys.hsv_to_rgb(p[0] % 1, min(1, max(0, p[1])), min(1, max(0, p[2])))] for p in h.reshape(-1, 3)], 'uint8').reshape(h.shape)
G = lambda g: g / 360
# (de qual tinta ele sai, a faixa de matiz da tinta [de, até] em graus, a saturação mínima, a troca de (h, s, v))
def pano(h, s, v): return G(230) + 0 * h, s * .34 + .06, v * 1.06 + .05
def madeira(h, s, v): h = np.where(h > .5, h - 1, h); return G(35) + (h - G(20)) * .3, s * .74, v * 1.22 + .05
def cobre(h, s, v): return np.where(v < .42, G(172), h - G(11)), np.where(v < .42, .5, s * .88), np.where(v < .42, v * 1.0, v * 1.06)
def aco(h, s, v): return G(212) + 0 * h, s * .3 + .1 + .2 * (1 - v), np.clip(np.where(v > .9, .62 + (v - .9) * 3.8, v ** 1.75 * .8 - .03), 0, 1)  # o meio escurece e o brilho fica: metal, e não pedra
def cristal(h, s, v): return h - G(24), s * 1.0, v * 1.02
def ametista(h, s, v): return h + G(27), s * 1.38 + .06, v * .95
def ambar(h, s, v): return h - G(15), s * 1.06 + .03, v * .98
MAT = {'couro': (1, None, None, None), 'pano': (1, (-34, 52), .12, pano), 'madeira': (1, (-34, 52), .12, madeira), 'bronze': (2, None, None, None), 'cobre': (2, (4, 52), .3, cobre),
       'prata': (3, None, None, None), 'aco': (3, (0, 360), 0, aco), 'cristal': (4, (200, 300), .04, cristal), 'ametista': (4, (200, 300), .04, ametista), 'ouro': (5, None, None, None), 'ambar': (5, (8, 70), .25, ambar)}
def veste(im, mat, lente=False):
    _, faixa, smin, f = MAT[mat]
    if not f: return im
    o = im.copy(); c = im[..., :3].astype(float); a = im[..., 3] > 0; h = _hsv(c); r, g, b = (im[..., i].astype(int) for i in range(3)); pedra = (r == b) & (g > r + 20)
    q = a & ~pedra & (h[..., 1] >= smin) & (h[..., 0] * 360 >= faixa[0]) & (h[..., 0] * 360 <= faixa[1])
    if faixa[0] < 0:  # o couro vai do castanho ao vinho da linha: a faixa dá a volta no vermelho. A fita (muito viva) e o pesponto (quase branco) ficam
        H = np.where(h[..., 0] * 360 > 180, h[..., 0] * 360 - 360, h[..., 0] * 360); q = a & ~pedra & (h[..., 1] >= smin) & (H >= faixa[0]) & (H <= faixa[1]) & ~((H < 14) & (((h[..., 1] > .8) & (h[..., 2] > .38)) | ((h[..., 1] > .7) & (h[..., 2] > .66)) | ((h[..., 1] > .62) & (h[..., 2] > .9)))) & ~((h[..., 2] > .74) & (h[..., 1] < .36))
    if mat == 'aco': q = a & ~pedra & (h[..., 1] < .3)  # a prata é quase sem cor; o pano azul, o couro e a lente ficam
    n = np.stack(f(h[..., 0], h[..., 1], h[..., 2]), -1); o[q, :3] = _rgb(n)[q]
    z = (o[..., 0] == o[..., 2]) & (o[..., 1] > o[..., 0]) & a & ~pedra; o[z, 2] = np.minimum(255, o[z, 2].astype(int) + 1); return o
