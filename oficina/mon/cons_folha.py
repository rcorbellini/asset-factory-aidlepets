"""os consertos lado a lado: o desenho de referência e as duas sementes de cada pose. uso: cons_folha.py SAIDA pasta semA,semB chave:poses[,chave:poses]"""
import os, sys
from PIL import Image, ImageDraw
saida, pasta, sems, quem = sys.argv[1:5]; sems = sems.split(','); E = .5
linhas = []
for q in quem.split(','):
    k, so = q.split(':'); n = k.replace('.', '_'); fila = [(k, f'mon/ref/{n}.png')]
    for p in so:
        for s in sems: fila.append((f'{p}{s}', f'{pasta}/{n}-{p}_{s}.png'))
    linhas.append(fila)
w, h = int(384 * E), int(320 * E); cols = max(map(len, linhas)); im = Image.new('RGB', (cols * w, len(linhas) * h), (20, 16, 30)); d = ImageDraw.Draw(im)
for y, fila in enumerate(linhas):
    for x, (t, f) in enumerate(fila):
        if os.path.exists(f): im.paste(Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS), (x * w, y * h))
        d.text((x * w + 3, y * h + 2), t, fill=(20, 10, 40))
im.save(saida); print(im.size)
