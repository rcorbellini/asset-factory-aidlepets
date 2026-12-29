"""o guia da roda da Rainha: o aro, as doze hastes e as doze joias contadas, para a pintura seguir; e os pedidos. uso: roda_guia.py pNN.json"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
CX, CY, RX, RY = 320, 330, 238, 222
ANG = [-114 + 228 / 11 * i for i in range(12)]
def ponto(g, k=1.0): a = np.radians(g); return CX + RX * k * np.sin(a), CY - RY * k * np.cos(a)
def guia(membrana=(66, 18, 48), brilho=None):
    n = 2; im = Image.new('RGB', (640 * n, 640 * n), (222, 214, 250)); g = ImageDraw.Draw(im); T = (26, 18, 44); E = lambda k, f, w=0, o=None: g.ellipse([v * n for v in (CX - RX * k, CY - RY * k, CX + RX * k, CY + RY * k)], fill=f, outline=o, width=w * n)
    for a in ANG:  # a ponta de ouro e a pedra, viradas para fora
        r = np.radians(a); u = np.array([np.sin(r) * RX, -np.cos(r) * RY]); u /= np.hypot(*u); t = np.array([-u[1], u[0]]); p = np.array(ponto(a, 1.03))
        q = [p + t * 21 + u * 2, p + t * 19 + u * 24, p + u * 58, p - t * 19 + u * 24, p - t * 21 + u * 2]; g.polygon([tuple(v * n) for v in q], fill=(228, 172, 66), outline=T, width=5 * n)
    E(1.05, T); E(1.03, (222, 164, 72)); E(.965, T); E(.945, membrana)
    if brilho:
        for k in range(30): f = 1 - k / 30; E(.94 * f, tuple(int(m + (b - m) * (1 - f) ** 1.3) for m, b in zip(membrana, brilho)))
    for a in ANG: g.line([tuple(np.array(ponto(a, .12)) * n), tuple(np.array(ponto(a, .955)) * n)], fill=T, width=8 * n); g.line([tuple(np.array(ponto(a, .12)) * n), tuple(np.array(ponto(a, .955)) * n)], fill=(222, 164, 72), width=4 * n)
    for i, a in enumerate(ANG):
        r = np.radians(a); u = np.array([np.sin(r) * RX, -np.cos(r) * RY]); u /= np.hypot(*u); x, y = np.array(ponto(a, 1.03)) + u * 17; c = [(214, 52, 74), (66, 132, 214), (86, 178, 74), (236, 146, 44), (146, 70, 186)][i % 5]
        g.ellipse([v * n for v in (x - 14, y - 14, x + 14, y + 14)], fill=c, outline=T, width=4 * n)
    return im.resize((640, 640), Image.LANCZOS)
if __name__ == '__main__':
    guia().save('chf/ref/roda-guia.png'); guia((120, 30, 40), (255, 150, 70)).save('chf/ref/roda-guia-furia.png')
    FUNDO = " Only the wheel is in the picture, no creature, no snake, no hand. The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
    JEITO = "in exactly the same hand-pixeled 16-bit art style, brush language, pixel density and thin dark navy outlines as image 2"
    BASE = f"Finish the picture of image 1, which is only a flat rough sketch, {JEITO}: a big round royal hood of a cobra queen seen from the front, like a peacock wheel. The rim, the twelve ribs and exactly twelve jewels stay in exactly the same places and sizes as in image 1. The rim is a polished golden band with light from the upper left, the ribs are thin golden rods, every jewel is a shiny round faceted gem with a white glint in a pointed golden setting"
    P = {'calma': dict(refs=['chf/ref/roda-guia.png', 'r128/rainha6-K_3.png'], p=f"{BASE}. The membrane between the ribs is dark wine-purple leathery skin with soft folds, darker near the centre and a little lighter plum near the rim, with fine veins."),
         'furia': dict(refs=['chf/ref/roda-guia-furia.png', 'r128/rainha6-K_3.png'], p=f"{BASE}. The membrane between the ribs is wine-red skin glowing from inside with burning coral and orange light, brightest near the centre and dark wine near the rim, with fine glowing veins."),
         'ferida': dict(refs=['chf/ref/roda-guia.png', 'r128/rainha6-K_3.png'], p=f"{BASE}. The membrane between the ribs is dark wine-purple leathery skin, badly torn: three big ragged holes with frayed pink edges where the pale background shows through, long scratches, and dents in the golden rim.")}
    json.dump({f'roda-{k}': dict(cru=1, w=640, h=640, n=8, refs=v['refs'], p=v['p'] + FUNDO) for k, v in P.items()}, open(sys.argv[1], 'w'), indent=1); print(len(P))
