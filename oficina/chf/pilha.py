"""pilha.py SAIDA largura arquivos...: folhas uma embaixo da outra, com o nome"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
out, w, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16); ims = [Image.open(f).convert('RGB') for f in fs]; hs = [round(i.height * w / i.width) for i in ims]
q = Image.new('RGB', (w, sum(hs) + 4 * len(hs)), (20, 20, 26)); d = ImageDraw.Draw(q); y = 0
for f, i, h in zip(fs, ims, hs): q.paste(i.resize((w, h), Image.LANCZOS if w < i.width else 0), (0, y)); d.text((6, y + 4), os.path.basename(f)[:-4], font=F, fill=(40, 10, 60)); y += h + 4
q.save(out); print(q.size)
