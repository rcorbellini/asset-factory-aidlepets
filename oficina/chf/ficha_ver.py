"""a folha de um chefão: linhas = poses, colunas = sementes. uso: ficha_ver.py CHAVE SAIDA [pasta] [lado]"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
k, out = sys.argv[1], sys.argv[2]; pasta = sys.argv[3] if len(sys.argv) > 3 else 'r110'; L = int(sys.argv[4]) if len(sys.argv) > 4 else 336
fs = sorted(glob.glob(f'{pasta}/{k}-*_*.png')); poses = [p for p in 'aebcdfr' if any(f'-{p}_' in f for f in fs)] or sorted({os.path.basename(f).split('-')[1].split('_')[0] for f in fs}); sem = sorted({int(f.rsplit('_', 1)[1][:-4]) for f in fs})
H = round(L * 576 / 672); cv = Image.new('RGB', (L * len(sem) + 6 * (len(sem) - 1), (H + 6) * len(poses)), (20, 20, 26)); d = ImageDraw.Draw(cv); ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
for j, p in enumerate(poses):
    for i, s in enumerate(sem):
        f = f'{pasta}/{k}-{p}_{s}.png'
        if not os.path.exists(f): continue
        cv.paste(Image.open(f).convert('RGB').resize((L, H), Image.LANCZOS), (i * (L + 6), j * (H + 6))); d.text((i * (L + 6) + 5, j * (H + 6) + 3), f'{p}{s}', font=ft, fill=(30, 10, 50))
cv.save(out); print(cv.size)
