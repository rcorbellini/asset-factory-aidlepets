"""folha.py SAIDA pasta lado colunas arquivos...: as opções lado a lado, com o nome"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
out, d, lado, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); fs = sys.argv[5:] or sorted(f for f in os.listdir(d) if f.endswith('.png') and f != 'folha.png')
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16); ims = [Image.open(f'{d}/{f}').convert('RGB') for f in fs]; h = round(lado * ims[0].height / ims[0].width)
q = Image.new('RGB', (cols * (lado + 6), -(-len(ims) // cols) * (h + 6)), (20, 20, 26)); dr = ImageDraw.Draw(q)
for i, (f, im) in enumerate(zip(fs, ims)): x, y = i % cols * (lado + 6), i // cols * (h + 6); q.paste(im.resize((lado, h), Image.LANCZOS if lado < im.width else 0), (x, y)); dr.text((x + 6, y + 4), f[:-4], font=F, fill=(30, 16, 50))
q.save(out); print(q.size)
