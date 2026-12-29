"""as folhas exportadas em cima de três chãos: ver.py SAIDA zoom folha.png..."""
import sys, os
from PIL import Image
SAI = os.path.expanduser('~/aidlepets-bichinhos/docs/cenas/magias/'); out, z, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
F = ['#dccbb4', '#5f8a52', '#8a93a8', '#2a3048']; ims = [Image.open(SAI + f if '/' not in f else f).convert('RGBA') for f in fs]; W = sum(i.width * z + 8 for i in ims); H = max(i.height for i in ims) * z; S = Image.new('RGB', (W, H), '#000'); x = 0
for i in ims:
    n = 4; w = i.width // n; bg = Image.new('RGB', i.size, F[0])
    for k in range(n): bg.paste(Image.new('RGB', (w, i.height), F[k]), (k * w, 0))
    bg.paste(i, (0, 0), i); S.paste(bg.resize((i.width * z, i.height * z), 0), (x, 0)); x += i.width * z + 8
S.save(out); print(S.size)
