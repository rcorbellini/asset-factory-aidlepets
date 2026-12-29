"""prancha de propostas: uma fileira por bicho, com as sementes lado a lado. uso: prancha.py PASTA saida.png chave1,chave2 [escala]"""
import sys, glob, os
from PIL import Image, ImageDraw
pasta, saida, ks = sys.argv[1], sys.argv[2], sys.argv[3].split(','); e = float(sys.argv[4]) if len(sys.argv) > 4 else .55
rows = []
for k in ks:
    fs = sorted(glob.glob(f'{pasta}/{k}_[0-9]*.png')); rows.append((k, [Image.open(f).convert('RGB') for f in fs]))
rows = [(k, [i.resize((round(i.width * e), round(i.height * e)), Image.LANCZOS) for i in r]) for k, r in rows if r]
W = max(sum(i.width + 4 for i in r) for _, r in rows); H = sum(max(i.height for i in r) + 4 for _, r in rows)
q = Image.new('RGB', (W, H), (20, 20, 24)); d = ImageDraw.Draw(q); y = 0
for k, r in rows:
    x = 0
    for i in r: q.paste(i, (x, y)); x += i.width + 4
    d.text((4, y + 2), k, fill=(20, 20, 40)); y += max(i.height for i in r) + 4
q.save(saida); print(q.size)
