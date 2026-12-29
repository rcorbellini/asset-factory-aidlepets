"""a prancha das poses: por bicho, a referência e as poses b c d e com as sementes. uso: poses_folha.py saida.png PASTA chaves [escala]"""
import sys, glob, os
from PIL import Image, ImageDraw
sai, pasta, ks = sys.argv[1], sys.argv[2], sys.argv[3].split(','); e = float(sys.argv[4]) if len(sys.argv) > 4 else .42
w, h = round(384 * e), round(320 * e); rows = []
for k in ks:
    n = k.replace('.', '_'); r = [Image.open(f'mon/ref/{n}.png')]
    for p in 'bcde': r += [Image.open(f).convert('RGB') for f in sorted(glob.glob(f'{pasta}/{n}-{p}_*.png'))]
    rows.append((k, [i.resize((w, h), Image.LANCZOS) for i in r]))
W = max(len(r) for _, r in rows) * (w + 2); q = Image.new('RGB', (W, len(rows) * (h + 2)), (20, 20, 24)); d = ImageDraw.Draw(q)
for y, (k, r) in enumerate(rows):
    for x, i in enumerate(r): q.paste(i, (x * (w + 2), y * (h + 2)))
    d.text((3, y * (h + 2) + 2), k, fill=(20, 20, 40))
q.save(sai); print(q.size)
