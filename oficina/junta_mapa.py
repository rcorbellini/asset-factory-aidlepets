"""junta_mapa.py: a pintura final de cada mapa, juntando o melhor de duas passadas (as duas têm o mesmo desenho, só a cor muda)"""
import numpy as np, os
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from reduz import reduz
def le(f): return np.array(Image.open(f).convert('RGB')).astype(float)
def casa(src, dst):  # leva as cores de src para as de dst: um ajuste só, medido nos pixels em que as duas concordam no desenho
    a = src.reshape(-1, 3); b = dst.reshape(-1, 3); la, lb = a.mean(1), b.mean(1); ok = np.abs((la - la.mean()) / la.std() - (lb - lb.mean()) / lb.std()) < .5
    A = np.c_[a, a ** 2 / 255, np.ones(len(a))]; M = np.linalg.lstsq(A[ok][::7], b[ok][::7], rcond=None)[0]; return np.clip(A @ M, 0, 255).reshape(src.shape)
def cola(base, src, poly, borda=3):
    H, W = base.shape[:2]; m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(poly, fill=255); m = np.array(m) > 0
    k = np.clip(ndi.distance_transform_edt(m) / borda, 0, 1)[..., None]; return base * (1 - k) + src * k
def vale():
    b = le('r25/valeQ_72.png'); s = casa(le('r25/valeQ_73.png'), b)
    b = cola(b, s, [(318, 628), (420, 628), (438, 622), (486, 622), (486, 640), (478, 660), (484, 700), (488, 764), (318, 766), (308, 720), (308, 690)])
    b = cola(b, s, [(786, 420), (836, 420), (836, 500), (786, 500)], 6)  # o cristal roxo da gruta
    return b
def fronteira():
    b = le('r25/fronteiraQ_72.png'); s = casa(le('r25/fronteiraQ_73.png'), b)
    b = cola(b, s, [(664, 398), (770, 392), (880, 440), (892, 560), (862, 604), (790, 604), (664, 540)], 5)
    return b
def limpa_vale(im):  # à mão, na grade final: o risco solto na grama, embaixo da moita, e a areia na frente da feira
    px = im.load()
    for y in range(209, 219):
        for x in range(86, 91 + round((y - 209) * 1.7)):
            r, g, b = px[x, y]
            if g < 125 or b > g: px[x, y] = (101, 160, 122) if (x * 3 + y) % 5 else (96, 153, 118)
    for y in range(254, 270):
        for x in range(82, 164):
            r, g, b = px[x, y]
            if max(r, g, b) < 178 and not (y < 257 and x < 158 and r > 90): px[x, y] = (222, 171, 150) if (x * 7 + y * 5) % 37 else (204, 150, 136)
    toldos(im)
def toldos(im):  # cada toldo da feira do mapa na cor da banca dele
    px = im.load()
    def troca(x0, y0, x1, y1, listra, clara):
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, b = px[x, y]; l = (r * .3 + g * .59 + b * .11) / 255
                if r > 130 and r - g > 60: k = r / 235; px[x, y] = tuple(min(255, round(v * k)) for v in listra)
                elif min(r, g, b) > 150 and clara: k = l / .96; px[x, y] = tuple(min(255, round(v * k)) for v in clara)
    troca(133, 216, 156, 227, (112, 66, 176), (246, 196, 82)); troca(108, 234, 131, 244, (196, 66, 62), (88, 92, 110)); troca(133, 234, 156, 244, (240, 98, 146), None)
def limpa_fronteira(im):  # os riscos da crista, em cima do templo, e a racha solta na areia
    px = im.load()
    for y in range(121, 130):
        for x in range(246, 300):
            if abs(px[x, y][0] - px[x, y][1]) > 14 or px[x, y][1] < 140: px[x, y] = (161, 166, 100) if x < 290 - (y % 3) else (168, 174, 106)
    for x0, y0, x1, y1 in ((176, 178, 200, 184), (192, 164, 202, 169), (156, 180, 168, 184)):
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, b = px[x, y]
                if r + g + b < 430: px[x, y] = px[x, y1 + 1]
for nome, f, l in (('vale', vale, limpa_vale), ('fronteira', fronteira, limpa_fronteira)):
    im = Image.fromarray(f().round().astype('uint8')); im.save(f'corte/mapa-{nome}.png'); q = reduz(im, 324, 288).convert('RGB'); l(q); q.save(f'corte/mapa-{nome}-324.png')
    os.makedirs(f'/home/rcorbellini/aidlepets-bosque/docs/cenas/mapas/{nome}', exist_ok=True); q.save(f'/home/rcorbellini/aidlepets-bosque/docs/cenas/mapas/{nome}/pintura.png')
