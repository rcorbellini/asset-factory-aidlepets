import sys; sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from mon.corta import fina, pose
from mon.escolhas import fontes
out = []
for item in sys.argv[2:]:
    k, p = item.split(':'); im = Image.open(fontes(k)[p]).convert('RGB'); m = fina(im); a = np.array(im); b = a.copy(); b[~m] = (255, 0, 255); q = pose(fontes(k)[p], 6); s = Image.new('RGBA', (q.shape[1], q.shape[0]), (190, 180, 140, 255)); s.alpha_composite(Image.fromarray(q))
    y0 = 150; out.append((Image.fromarray(a).crop((40, y0, 344, 320)), Image.fromarray(b).crop((40, y0, 344, 320)), s.crop((6, y0 // 6, 58, 53)).resize((52 * 6, (53 - y0 // 6) * 6), Image.NEAREST).convert('RGB')))
W = sum(i.width + 6 for i in out[0]); H = sum(max(i.height for i in r) + 6 for r in out); q = Image.new('RGB', (W, H)); y = 0
for r in out:
    x = 0
    for i in r: q.paste(i, (x, y)); x += i.width + 6
    y += max(i.height for i in r) + 6
q.save(sys.argv[1]); print(q.size)
