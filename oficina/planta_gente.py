"""planta_gente.py: a mesma pessoa em quatro poses (parada, olhos fechados, um braço para cima, os dois na festa), para a pintura limpar"""
import json, colorsys
import numpy as np
from PIL import Image, ImageDraw
from recorte import recorta
import recorte
K = 6; CW, CH = 40, 40  # a célula, em unidades lógicas; 6 pixels por unidade
g = Image.open('r17/G_73.png').convert('RGB'); a = np.array(g); print(a.shape)
def pega(col, row):
    x0, y0, x1, y1 = col * 192, row * 216, col * 192 + 192, row * 216 + 216
    c = a[y0:y1, x0:x1]; m = recorta(c); lab = np.nonzero(m); y0, y1, x0, x1 = lab[0].min(), lab[0].max() + 1, lab[1].min(), lab[1].max() + 1
    return Image.fromarray(np.dstack([c, m.astype('uint8') * 255])[y0:y1, x0:x1])
G = {'quitanda': (pega(0, 0), '#2f6b55', '#f2c49c'), 'boticario': (pega(0, 1), '#5a2f88', '#f2c49c'), 'atelie': (pega(2, 2), '#4f7fd8', '#f2c49c'), 'ferreiro': (pega(2, 3), '#8a5a38', '#b87a50')}
def pele(im, base):  # a pele do ferreiro no tom de antes
    p = np.array(im).astype(float); rgb = p[..., :3]; out = rgb.copy(); b = np.array([int(base[i:i+2], 16) for i in (1, 3, 5)], float)
    for y, x in np.argwhere(p[..., 3] > 0):
        h, s, v = colorsys.rgb_to_hsv(*(rgb[y, x] / 255))
        if y < im.height * .62 and (h < .09 or h > .97) and s > .3 and .22 < v < .62: out[y, x] = np.clip(b * (v / .45) ** .8, 0, 255)
    return Image.fromarray(np.dstack([out, p[..., 3]]).astype('uint8'))
G['ferreiro'] = (pele(G['ferreiro'][0], '#b87a50'), *G['ferreiro'][1:])
P = {}
quem = {'quitanda': 'a friendly woman greengrocer with brown hair in a bun, light skin, a green dress and a white apron', 'boticario': 'an old apothecary man with a long white beard, a purple pointed wizard hat and a purple robe',
        'atelie': 'a young woman tailor with short black hair, light skin, a pink beret and a blue buttoned blouse', 'ferreiro': 'a strong bald blacksmith with warm brown skin, a thick black moustache, a brown shirt and a dark leather apron'}
for k, (im, roupa, pele_) in G.items():
    cv = Image.new('RGB', (4 * CW * K, CH * K), '#d6d1e4'); d = ImageDraw.Draw(cv); s = 22 * K / im.width if k != 'boticario' else 24 * K / im.width; s = min(s, 28 * K / im.height)
    q = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); print(k, im.size, q.size)
    for i in range(4):
        cx, pe = i * CW * K + CW * K // 2, CH * K - 14; x, y = cx - q.width // 2, pe - q.height; ombro = pe - int(q.height * .34)
        def braco(sx):
            a0 = (cx + sx * q.width * .33, ombro); a1 = (cx + sx * q.width * .62, ombro - q.height * .22); a2 = (cx + sx * q.width * .60, ombro - q.height * .62)
            for w, c in ((30, '#1d1f37'), (20, roupa)): d.line((a0, a1, a2), fill=c, width=w, joint='curve')
            r = 13; d.ellipse((a2[0] - r, a2[1] - r - 6, a2[0] + r, a2[1] + r - 6), fill=pele_, outline='#1d1f37', width=5)
        if i == 2: braco(1)
        if i == 3: braco(1); braco(-1)
        cv.paste(q, (x, y), q)
    cv.save(f'planta/bancas/gente-{k}.png')
    P['G' + k] = dict(cru=1, w=960, h=240, n=6, refs=[f'planta/bancas/gente-{k}.png', 'planta/bancas/estilo.png'], p=f"Repaint image 1 as a clean sprite sheet in exactly the same hand-pixeled art style, brush language and pixel density as the market stalls of image 2: thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, light from the upper left. Image 1 shows the same one person four times in a row, seen from the front, cut at the waist: {quem[k]}. Exactly the same person, the same face, the same clothes, the same size and the same colours in all four poses. From left to right: 1) standing calm, open eyes, small smile, arms down; 2) the same pose with both eyes closed; 3) the right arm raised high with an open hand, looking up; 4) both arms raised high, laughing with an open mouth. Cute big head, simple face with small dark eyes. The background stays one plain flat pale lavender colour, empty, with no floor and no shadows. No other people, no objects, no text, no letters, no user interface.")
json.dump(P, open('p21.json', 'w'), indent=1)
