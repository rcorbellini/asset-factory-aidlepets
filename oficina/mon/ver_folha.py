"""a folha exportada por cima da pintura do lugar. uso: ver_folha.py SAIDA folha lugar zoom"""
import sys, json
import numpy as np
from PIL import Image
sai, nome, lugar, z = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); D = '/home/rcorbellini/aidlepets-bosque/docs/cenas/'
im = Image.open(f'{D}monstros/{nome}.png'); B = Image.open(f'{D}{lugar}/pintura.png').convert('RGBA'); cw, ch = 128, 88; corte = 88
rows = im.height // ch; W = corte * 5; H = 66 * rows; bg = Image.new('RGBA', (W, H)); P = B.crop((8, 190, 368, 560)).resize((720, 740), Image.NEAREST)
for y in range(0, H, 740): bg.paste(P.crop((100, 60, 100 + W, 60 + 640)), (0, y))
for j in range(rows):
    for i in range(5): c = im.crop((i * cw + 20, j * ch + 14, i * cw + 20 + corte, j * ch + 80)); bg.alpha_composite(c, (i * corte, j * 66))
bg.resize((W * z, H * z), Image.NEAREST).convert('RGB').save(sai); print(bg.size)
