"""a ponta da cauda da Rainha com a garra (de onde sai a relíquia): o rascunho em cor chapada e o pedido. uso: cauda_guia.py pNN.json"""
import sys, json; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image, ImageDraw
from pescoco_guia import catmull, VINHO, VINHO2, OURO, TINTA
def tubo(g, ps, rs, cor, borda=6, som=VINHO2):
    c = catmull(ps); r = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(rs)), rs)
    for k, ink in ((borda, TINTA), (0, cor)):
        for (x, y), q in zip(c, r): g.ellipse([x - q - k, y - q - k, x + q + k, y + q + k], fill=ink)
    for (x, y), q in zip(c, r): g.ellipse([x - q * .5 + q * .32, y - q * .5 + q * .42, x + q * .5 + q * .32, y + q * .5 + q * .42], fill=som)
def guia(nome, ps, rs, garra, anel):
    im = Image.new('RGB', (640, 640), (218, 208, 246)); g = ImageDraw.Draw(im); tubo(g, ps, rs, VINHO); tubo(g, garra, [21, 20, 16, 10, 3], (44, 46, 66), som=(24, 22, 36)); (x0, y0), (x1, y1) = anel; g.line([(x0, y0), (x1, y1)], fill=TINTA, width=34); g.line([(x0, y0), (x1, y1)], fill=OURO, width=24); im.save(f'chf/ref/cauda-{nome}.png')
guia('enrola', [(40, 560), (180, 556), (320, 540), (430, 480), (470, 390), (430, 316)], [74, 70, 62, 50, 38, 27], [(424, 304), (396, 262), (346, 232), (288, 236), (246, 272)], [(396, 330), (458, 288)])
guia('ergue', [(70, 600), (190, 560), (270, 480), (300, 380), (330, 296)], [74, 68, 58, 44, 28], [(336, 282), (352, 226), (398, 180), (462, 172), (520, 204)], [(300, 300), (366, 288)])
TXT = ("Finish the picture of image 1, which is only a flat rough sketch: the tapering end of a giant snake's tail that enters from the left, curves up and ends in one big curved claw like a scythe, held by a golden ring. Follow exactly the same curve, width and position. "
       "Paint it in the same hand-pixeled 16-bit art style, brush language, pixel density and thin dark navy outlines as the snake queen in image 2: the tail has the same dark wine diamond scales with the same crossed black lines and the same soft red light from the upper left, the ring is shiny gold, and the claw is glossy black obsidian with one long pale blue highlight. "
       "Only the tail is in the picture, no body, no head. The background is one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text.")
json.dump({f'cauda-{n}': dict(cru=1, w=640, h=640, n=8, refs=[f'chf/ref/cauda-{n}.png', 'r138/sem-lisa_2.png'], p=TXT) for n in ('enrola', 'ergue')}, open(sys.argv[1], 'w'), indent=1); print(2)
