"""o pescoço calmo da Gosmatriz na Rainha no mesmo lilás de pérola do bote: cada luz da gelatina pega a cor que ela tem na outra pintura. uso: gosma_tom.py ENTRADA SAIDA [caida]"""
import sys; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import rainha_nova as R
LUM = np.array([.3, .59, .11]); yy, xx = np.mgrid[:640, :640]
def roda(cx, cy, rx, ry): return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
def tabela():  # a cor da gelatina do bote, por luz
    im = R.abre('r150/tia-reigosma-bote_2.png'); a = np.array(im).astype(float); m = ndi.binary_erosion(R.cheia('reigosma', R.fina(im, 70)), iterations=3); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    on = m & (yy < 420) & (xx > 235) & (b > g + 14) & (b > r - 14) & ~roda(398, 172, 46, 46) & ~roda(382, 234, 28, 28) & ~roda(493, 266, 40, 40) & ~roda(570, 268, 30, 38); l = a @ LUM; q = []
    for v in range(40, 256, 8): k = on & (np.abs(l - v) < 9); q.append(np.median(a[k], 0) if k.sum() > 40 else None)
    vs = [(v, c) for v, c in zip(range(40, 256, 8), q) if c is not None]; print('luzes', len(vs), vs[0], vs[-1]); return np.array([v for v, _ in vs], float), np.array([c for _, c in vs])
im = R.abre(sys.argv[1]); a = np.array(im).astype(float); m = R.cheia('reigosma', R.fina(im, 70)); r, g, b = a[..., 0], a[..., 1], a[..., 2]; l = a @ LUM; vs, cs = tabela()
caida = len(sys.argv) > 3
fora = (roda(469, 163, 40, 40) | roda(511, 200, 22, 22) | roda(471, 338, 37, 34) | roda(543, 327, 24, 28)) if caida else roda(330, 166, 45, 45) | roda(308, 222, 25, 25) | roda(441, 233, 36, 36) | roda(500, 235, 26, 34); cabeca = ((yy > 190) & (yy < 490) & (xx > 338) if caida else (yy < 355) & (xx > 318)) & ~fora
menta = (g > r + 6) & (g > b - 8); rosa = (r > b + 14) & (r > 205); geleia = m & ~menta & ~fora & (l > 46) & ((cabeca & ~rosa) | ((b > g + 16) & (b > r + 3) & (l < 238)))
alvo = np.stack([np.interp(l, vs, cs[:, i]) for i in range(3)], -1); alvo += (l - alvo @ LUM)[..., None]; peso = np.where(cabeca, .82, .9)[..., None]; q = a * (1 - peso) + alvo * peso; q[cabeca] = q[cabeca] * 1.0 + 7; a[geleia] = q[geleia]
Image.fromarray(a.clip(0, 255).round().astype('uint8')).save(sys.argv[2]); print('pontos', int(geleia.sum()))
