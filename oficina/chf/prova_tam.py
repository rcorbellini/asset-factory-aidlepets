"""prova_tam.py: a prova da Rainha (rainha4-G_64) dentro da cena de hoje, em três tamanhos"""
import sys, numpy as np
sys.path.insert(0, '.')
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from mon.corta import pose, caixa
f = 'r105/rainha4-G_64.png'
im = Image.open(f).convert('RGB'); bg = im.getpixel((8, 8))
lab_src = im.copy(); d = ImageDraw.Draw(lab_src)
for b in ((0, 360, 205, 620), (690, 300, 896, 600), (560, 250, 700, 380)): pass
d.rectangle((0, 362, 212, 640), fill=bg); d.rectangle((768, 284, 896, 620), fill=bg); d.rectangle((690, 306, 800, 620), fill=bg)
lab_src.save('r105/limpa.png')
S = '/tmp/claude-1000/s/905935378736/scratchpad/chef/rainha-hoje.png'
cena = Image.open(S).convert('RGB'); print(cena.size)
W = 758; quadro = cena.crop((0, 0, 752, 1200)).resize((376, 600), 0)
out = []
for k in (3.3, 2.9, 2.5):
    q = pose('r105/limpa.png', k); x0, y0, x1, y1 = caixa(q); s = Image.fromarray(q[y0:y1, x0:x1]); c = quadro.copy(); c.paste(s, (188 - s.width // 2, 330 - s.height), s); out.append(c.resize((752, 1200), 0)); print(k, s.size)
t = Image.new('RGB', (4 * 758, 1200)); t.paste(cena.crop((0, 0, 752, 1200)), (0, 0))
for i, c in enumerate(out): t.paste(c, ((i + 1) * 758, 0))
t.save('r105/tamanhos.png'); print(t.size)
