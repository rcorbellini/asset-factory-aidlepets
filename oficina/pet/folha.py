"""junta pinturas numa folha para olhar. uso: folha.py saida.png colunas lado arquivos..."""
import sys; from PIL import Image, ImageDraw; from pathlib import Path
out, n, z = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert('RGB') for f in fs]; h = round(ims[0].height * z / ims[0].width)
cv = Image.new('RGB', (n * (z + 4), -(-len(fs) // n) * (h + 18)), (20, 20, 26)); d = ImageDraw.Draw(cv)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = i % n * (z + 4), i // n * (h + 18); cv.paste(im.resize((z, h), Image.LANCZOS), (x, y + 14)); d.text((x + 3, y + 1), Path(f).stem, fill=(255, 255, 255))
cv.save(out); print(cv.size)
