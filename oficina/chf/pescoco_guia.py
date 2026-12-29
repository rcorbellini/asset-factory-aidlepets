"""o guia do pescoço curvo da Rainha: um rascunho em cor chapada, do mesmo começo e com a mesma gola e cabeça do reto, para a pintura seguir. uso: pescoco_guia.py SAIDA calmo|bote"""
import sys; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image, ImageDraw
from corta import fina
VINHO, VINHO2, NACAR, NACAR2, OURO, TINTA = (122, 36, 58), (84, 22, 48), (214, 216, 232), (168, 168, 196), (232, 176, 48), (26, 18, 44)
RETO = {'calmo': 'r108/pesc-calmo_92.png', 'bote': 'r108/pesc-bote_92.png'}
CORTE = {'calmo': [(280, 165), (330, 320)], 'bote': [(290, 165), (330, 320)]}
def bezier(ps, n=400):
    ps = np.array(ps, float); t = np.linspace(0, 1, n)[:, None]; from math import comb
    k = len(ps) - 1; return sum(comb(k, i) * (1 - t) ** (k - i) * t ** i * ps[i] for i in range(k + 1))
def catmull(ps, n=60):
    ps = [np.array(p, float) for p in ps]; ps = [2 * ps[0] - ps[1]] + ps + [2 * ps[-1] - ps[-2]]; out = []
    for a, b, c, d in zip(ps, ps[1:], ps[2:], ps[3:]):
        for u in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    return np.array(out + [ps[-2]])
def tubo(im, pontos, raios, barriga=1):  # o tubo pela linha do meio, com a barriga clara de um lado, as placas e o contorno
    c = catmull(pontos); r = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(raios)), raios); d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; nrm = np.stack([-d[:, 1], d[:, 0]], 1) * barriga
    g = ImageDraw.Draw(im); L = c + nrm * r[:, None]; R = c - nrm * r[:, None]; meio = c + nrm * (r * .12)[:, None]; g.polygon([tuple(p) for p in L] + [tuple(p) for p in R[::-1]], fill=VINHO, outline=TINTA)
    g.polygon([tuple(p) for p in L] + [tuple(p) for p in meio[::-1]], fill=NACAR); esc = c - nrm * (r * .55)[:, None]; g.polygon([tuple(p) for p in esc] + [tuple(p) for p in R[::-1]], fill=VINHO2)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    for v in np.arange(18, s[-1], 26):  # as placas da barriga
        i = int(np.searchsorted(s, v)); g.line([tuple(L[i]), tuple(meio[max(0, i - 6)])], fill=NACAR2, width=4)
    g.line([tuple(p) for p in meio], fill=TINTA, width=4); g.line([tuple(p) for p in L], fill=TINTA, width=6); g.line([tuple(p) for p in R], fill=TINTA, width=6); return c, r, nrm
def anel(im, c, r, nrm, u, larg=16, sobra=9):
    i = int(u * (len(c) - 1)); g = ImageDraw.Draw(im); a, b = c[i] + nrm[i] * (r[i] + sobra), c[i] - nrm[i] * (r[i] + sobra); g.line([tuple(a), tuple(b)], fill=TINTA, width=larg + 10); g.line([tuple(a), tuple(b)], fill=OURO, width=larg)
GOLA = {'calmo': (306, 188, 372, 326), 'bote': (312, 190, 380, 328), 'caido': (425, 178, 392, 345)}  # a linha da gola em cada pose da pintura antiga: à direita dela é a cabeça
RETO['caido'] = 'r108/pesc-caido_91.png'
LINHA = {'calmo': [(300, 676), (336, 566), (326, 466), (270, 390), (252, 324), (282, 272), (342, 256)],
         'bote': [(300, 676), (338, 566), (336, 474), (296, 400), (290, 338), (324, 288), (380, 272)],
         'caido': [(104, 676), (88, 560), (98, 440), (150, 346), (232, 314), (300, 342), (336, 398)]}
RAIO = {'calmo': [70, 66, 60, 54, 49, 46, 44], 'bote': [70, 66, 59, 52, 47, 45, 44], 'caido': [62, 60, 56, 52, 49, 47, 46]}
MUDA = {'calmo': (0, 0, 0), 'bote': (30, 14, 0), 'caido': (-68, 146, -24)}  # quanto a cabeça anda e gira (graus, em volta do meio da gola)
def cabeca(im, m, j):  # a cabeça com a gola, no lugar novo: a imagem RGBA na tela de 640
    x0, y0, x1, y1 = GOLA[j]; yy, xx = np.mgrid[:im.height, :im.width]; lado = (xx - x0) * (y1 - y0) - (yy - y0) * (x1 - x0); d = lado / np.hypot(x1 - x0, y1 - y0)
    q = np.dstack([np.array(im), (m & (d > (-30 if j != 'caido' else -34))).astype('uint8') * 255]); dx, dy, g = MUDA[j]; r = Image.fromarray(q)
    return r.rotate(g, Image.BICUBIC, center=((x0 + x1) / 2, (y0 + y1) / 2), translate=(dx, dy)) if dx or dy or g else r
def guia(j, reto=None):  # a cabeça e a gola do reto por cima do tubo curvo
    im = Image.open(reto or RETO[j]).convert('RGB'); bg = im.getpixel((8, 8)); m = fina(im, 70); q = Image.new('RGB', im.size, bg); c, r, nrm = tubo(q, LINHA[j], RAIO[j], 1); anel(q, c, r, nrm, .16 if j != 'caido' else .2)
    k = cabeca(im, m, j); a = np.array(k); a[..., 3] = (a[..., 3] > 127) * 255; q.paste(Image.fromarray(a), (0, 0), Image.fromarray(a)); return q
if __name__ == '__main__':
    j = sys.argv[2]; guia(j).save(sys.argv[1])
