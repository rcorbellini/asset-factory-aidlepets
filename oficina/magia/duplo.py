"""junta folhas em duas colunas para olhar: duplo.py SAIDA largura arquivos..."""
import sys
from PIL import Image, ImageDraw
out, W, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; w = W // 2 - 4; ims = []
for f in fs:
    try: im = Image.open(f).convert('RGB')
    except Exception: continue
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((4, 3), f.split('/')[-1][:-4], fill='black'); ims.append(im)
hs = [max(i.height for i in ims[j:j + 2]) for j in range(0, len(ims), 2)]; S = Image.new('RGB', (W, sum(hs) + 6 * len(hs))); y = 0
for j, h in enumerate(hs):
    for i, im in enumerate(ims[2 * j:2 * j + 2]): S.paste(im, (i * (w + 8), y))
    y += h + 6
S.save(out); print(S.size)
