"""da pintura ao mestre: o bichinho no pixel do jogo, sem a linha de fora (a página refaz a linha em cada quadro) e com a régua para marcar as juntas.
uso: mestre.py arquivo altura chave → pet/m/<chave>.png (RGBA aparado, com 2 px de folga) e pet/m/<chave>-regua.png"""
import sys, os; sys.path[:0] = [os.path.expanduser('~/gerador-cenarios/mon'), os.path.expanduser('~/gerador-cenarios')]
import numpy as np
from PIL import Image, ImageDraw
from corta import fina, pose, paleta, caixa
def mestre(f, alt, cores=26):
    m = fina(Image.open(f).convert('RGB')); ys = np.nonzero(m.any(1))[0]; k = (ys.max() - ys.min() + 1) / alt
    q = pose(f, k); paleta([q], cores, 6); x0, y0, x1, y1 = caixa(q); q = q[y0:y1, x0:x1]; return np.pad(q, ((2, 2), (2, 2), (0, 0)))
def regua(q, z=14):
    h, w = q.shape[:2]; cv = Image.new('RGBA', (w * z + 30, h * z + 20), (120, 124, 110, 255)); im = Image.fromarray(q).resize((w * z, h * z), 0); cv.alpha_composite(im, (30, 20)); d = ImageDraw.Draw(cv)
    for x in range(0, w, 5): d.line([(30 + x * z, 14), (30 + x * z, h * z + 20)], fill=(255, 255, 255, 90 if x % 10 else 200), width=1); d.text((32 + x * z, 2), str(x), fill=(255, 255, 0))
    for y in range(0, h, 5): d.line([(24, 20 + y * z), (w * z + 30, 20 + y * z)], fill=(255, 255, 255, 90 if y % 10 else 200), width=1); d.text((4, 21 + y * z), str(y), fill=(255, 255, 0))
    return cv.convert('RGB')
if __name__ == '__main__':
    os.makedirs('pet/m', exist_ok=True); f, alt, k = sys.argv[1], int(sys.argv[2]), sys.argv[3]; q = mestre(f, alt); Image.fromarray(q).save(f'pet/m/{k}.png'); regua(q).save(f'pet/m/{k}-regua.png'); print(k, q.shape)
