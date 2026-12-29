"""planta_mapa3.py: o retoque das duas pinturas do mapa antes da última passada. O que sai torto é coberto à mão e o pintor refaz a emenda"""
import numpy as np, random
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
def mancha(d, pts, cor): d.polygon(pts, fill=cor)
def vale():
    im = Image.open('r22/valeP_74.png').convert('RGB'); lim = Image.open('r22/valeP_73.png').convert('RGB')
    im.paste(lim.crop((14, 236, 116, 352)), (14, 236))  # a placa certa
    d = ImageDraw.Draw(im); r = random.Random(3)
    # o pé do vulcão entra na rocha roxa em degraus
    pts = [(752, 336)]; x = 752
    while x < 976: pts.append((x, 342 + r.randint(-4, 34))); x += r.randint(9, 20); pts.append((x, pts[-1][1]))
    pts += [(976, 336)]; mancha(d, pts, (43, 33, 58))
    for _ in range(16):
        x, y = r.randint(760, 970), r.randint(338, 392); w = r.randint(8, 20); d.ellipse((x, y, x + w, y + w * .6), fill=(74, 56, 96), outline=(20, 16, 44)); d.ellipse((x + 2, y + 1, x + w * .55, y + w * .3), fill=(104, 82, 128))
    g = im.getpixel((250, 676)); 
    for y in range(636, 668):
        for x in range(236, 304):
            p = im.getpixel((x, y))
            if sum(p) < 330: im.putpixel((x, y), g)
    mar = im.getpixel((480, 820)); d.polygon([(484, 770), (512, 770), (520, 812), (476, 812)], fill=(96, 190, 196))
    im.save('planta/mapa/vale-v3.png')
def fronteira():
    im = Image.open('r22/fronteiraP_73.png').convert('RGB'); a = np.array(im).astype(int); H, W = a.shape[:2]
    # os arcos claros soltos na areia (a crista da duna que virou osso): cobertos pela cor em volta
    d = ImageDraw.Draw(im)
    lum = a.sum(2); claro = (a[..., 0] > 236) & (a[..., 1] > 205) & (a[..., 2] > 160) & (a[..., 2] < 215); claro[:330] = False; claro[:, :520] = False
    m = ndi.binary_dilation(claro, iterations=5); lab, n = ndi.label(m)
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) < 260 or (xs.max() - xs.min()) < 40: m[lab == i] = False
    idx = ndi.distance_transform_edt(ndi.binary_dilation(m, iterations=3), return_distances=False, return_indices=True); b = a.copy(); b[m] = a[idx[0], idx[1]][m]
    im = Image.fromarray(b.astype('uint8')); d = ImageDraw.Draw(im); r = random.Random(5)
    for x in range(738, 920):
        for y in range(358, 392):
            p = im.getpixel((x, y))
            if p[0] > 214 and p[1] > 170: im.putpixel((x, y), im.getpixel((x, 352)))
    # o Abismo: uma cratera só, com as costelas por cima e os cristais na beira
    o = np.array(im); costela = np.zeros((H, W), bool); q = o.astype(int); osso = (q.min(2) > 128) & (q.max(2) - q.min(2) < 70); osso[:655] = False; osso[772:] = False; osso[:, :395] = False; osso[:, 640:] = False; costela = ndi.binary_dilation(osso, iterations=2)
    cx = 517
    for rx, ry, cor in ((172, 92, (58, 38, 92)), (160, 82, (40, 24, 70)), (146, 70, (22, 12, 46)), (112, 48, (12, 6, 28))): d.ellipse((cx - rx, 772 - ry, cx + rx, 772 + ry), fill=cor)
    for x, y, s in ((-150, 806, 1), (-128, 822, 1.3), (-96, 838, 1), (150, 800, 1), (124, 822, 1.4), (92, 838, 1), (30, 846, .9), (-40, 848, .9)):
        for dx, h in ((-9, 26), (0, 42), (9, 30)): X = cx + x + dx * s; d.polygon([(X - 5 * s, y), (X - 5 * s, y - h * s * .7), (X, y - h * s), (X + 5 * s, y - h * s * .7), (X + 5 * s, y)], fill=(168, 60, 240), outline=(40, 16, 80)); d.line((X - 2 * s, y - 2, X - 2 * s, y - h * s * .7), fill=(236, 170, 255), width=2)
    f = np.array(im); f[costela] = o[costela]; im = Image.fromarray(f); d = ImageDraw.Draw(im)
    im.save('planta/mapa/fronteira-v3.png')
vale(); fronteira()
