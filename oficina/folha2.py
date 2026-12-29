"""folha2.py SAIDA COLUNAS ESCALA arquivos... : folha de contato com o nome embaixo de cada imagem"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
out, cols, esc = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); fs = [Path(f) for f in sys.argv[4:]]
ims = [Image.open(f).convert('RGB') for f in fs]; ims = [i.resize((int(i.width * esc), int(i.height * esc)), Image.NEAREST if esc >= 1 else Image.LANCZOS) for i in ims]
w, h = max(i.width for i in ims) + 6, max(i.height for i in ims) + 16; rows = -(-len(ims) // cols); s = Image.new('RGB', (w * cols, h * rows), '#222'); d = ImageDraw.Draw(s)
for n, (i, f) in enumerate(zip(ims, fs)): x, y = n % cols * w + 3, n // cols * h; s.paste(i, (x, y + 13)); d.text((x, y), f.stem, fill='#fff')
s.save(out); print(s.size)
