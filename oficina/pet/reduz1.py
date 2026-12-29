"""reduz as pinturas da prova para o pixel do jogo e mostra em 4x, em fundo de grama e escuro. uso: reduz1.py saida.png altura arquivos..."""
import sys, os; sys.path[:0] = [os.path.expanduser('~/gerador-cenarios/mon'), os.path.expanduser('~/gerador-cenarios')]
import numpy as np
from PIL import Image
from corta import fina, pose, paleta, caixa
out, alt = sys.argv[1], int(sys.argv[2]); fs = sys.argv[3:]; qs = []
for f in fs:
    m = fina(Image.open(f).convert('RGB')); ys = np.nonzero(m.any(1))[0]; k = (ys.max() - ys.min() + 1) / alt
    q = pose(f, k); paleta([q], 28, 6); x0, y0, x1, y1 = caixa(q); q = q[y0:y1, x0:x1]; qs.append(q); Image.fromarray(q).save('pet/red-' + os.path.basename(f)); print(os.path.basename(f), q.shape[:2], 'k', round(k, 2))
Z = 4; W = max(q.shape[1] for q in qs) + 6; H = max(q.shape[0] for q in qs) + 6; n = 6
cv = Image.new('RGB', (n * W * Z, -(-len(qs) // n) * H * Z * 2), (111, 156, 72))
for i, q in enumerate(qs):
    for t, bg in enumerate([(178, 176, 140), (78, 68, 92)]):
        im = Image.new('RGBA', (W, H), (*bg, 255)); im.alpha_composite(Image.fromarray(q), ((W - q.shape[1]) // 2, H - 3 - q.shape[0])); cv.paste(im.resize((W * Z, H * Z), 0).convert('RGB'), (i % n * W * Z, (i // n * 2 + t) * H * Z))
cv.save(out); print(cv.size)
