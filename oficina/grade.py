"""grade.py SAIDA COLUNAS arquivos...: folha das pinturas em 1x com a grade de 50 px, para achar as coordenadas"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
out, cols = sys.argv[1], int(sys.argv[2]); fs = [Path(f) for f in sys.argv[3:]]; ims = []
for f in fs:
    i = Image.open(f).convert('RGB'); d = ImageDraw.Draw(i, 'RGBA')
    for x in range(0, i.width, 50): d.line([x, 0, x, i.height], fill=(255, 255, 255, 90 if x % 100 else 170)); d.text((x + 1, 0), str(x), fill='#ff0')
    for y in range(0, i.height, 50): d.line([0, y, i.width, y], fill=(255, 255, 255, 90 if y % 100 else 170)); d.text((1, y), str(y), fill='#ff0')
    ims.append(i)
w, h = max(i.width for i in ims) + 6, max(i.height for i in ims) + 14; s = Image.new('RGB', (w * cols, h * -(-len(ims) // cols)), '#222'); d = ImageDraw.Draw(s)
for n, (i, f) in enumerate(zip(ims, fs)): x, y = n % cols * w, n // cols * h; s.paste(i, (x, y + 12)); d.text((x + 2, y), f.parent.name if f.stem == 'pintura' else f.stem, fill='#fff')
s.save(out); print(s.size)
