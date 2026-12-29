"""furos.py: os vãos fechados de cada pose (o fundo aparecendo por dentro do corpo), para separar o que é vão de verdade do que é furo da máscara"""
import json, os, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); rec = json.load(open(R + '/receita.json'))['bichos']; N = 'a e b c d r fa fe fb fc fd x'.split(); T = []
for k, r in rec.items():
    w, h = r['celula']; im = np.array(Image.open(f'{R}/{k}.png').convert('RGBA'))
    for i, n in enumerate(N):
        c = im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w]; a = c[..., 3] > 0; v = ndi.binary_fill_holes(a) & ~a; lab, m = ndi.label(v)
        for j, s in enumerate(ndi.find_objects(lab)):
            q = int((lab[s] == j + 1).sum())
            if q >= 3: T.append((k, n, q, s[1].start, s[0].start, c))
print(len(T)); Z = 5; o = Image.new('RGB', (14 * 176, -(-len(T) // 14) * 190), (255, 0, 255)); d = ImageDraw.Draw(o)
for i, (k, n, q, x, y, c) in enumerate(T):
    t = Image.fromarray(c).crop((x - 12, y - 12, x + 22, y + 22)).resize((170, 170), Image.NEAREST); o.paste((255, 0, 255), (i % 14 * 176, i // 14 * 190 + 14, i % 14 * 176 + 170, i // 14 * 190 + 184)); o.paste(t, (i % 14 * 176, i // 14 * 190 + 14), t); d.text((i % 14 * 176 + 2, i // 14 * 190 + 1), f'{k[:8]} {n} {q} {x},{y}', fill=(255, 255, 255))
o.save(sys.argv[1]); print(o.size)
