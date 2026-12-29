"""folha.py lugar saida [pasta] [sementes]: a planta e as opções lado a lado"""
import sys, glob
from PIL import Image
k, out = sys.argv[1:3]; d = sys.argv[3] if len(sys.argv) > 3 else 'r7'
fs = [f'planta/{k}-off.png'] + (sorted(glob.glob(f'{d}/{k}_*.png')) if len(sys.argv) < 5 else [f'{d}/{k}_{s}.png' for s in sys.argv[4].split(',')])
o = Image.new('RGB', (380 * len(fs), 600), (20, 20, 30))
for i, f in enumerate(fs):
    im = Image.open(f).convert('RGB'); o.paste(im.resize((376, 600), 0 if im.width < 500 else 4), (i * 380, 0))
o.save(out); print(fs)
