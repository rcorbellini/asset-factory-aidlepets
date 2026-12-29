"""ponte9.py: a fenda da ponte de corda refeita: nasce estreita lá no fundo, no pé do morro, e abre para a frente, com as duas paredes de pedra"""
from salas6 import *
f = 'r67/ruinas-ponte_81.png'; a = load(f); orig = a.copy()
def interp(y, pts): ys, xs = zip(*pts); return np.interp(y, ys, xs)
topo = 150
L = interp(yy, [(topo, 488), (164, 462), (200, 436), (262, 392), (318, 362), (380, 336), (432, 316)]) + 7 * ragged(26, 26, 5)
Rr = interp(yy, [(topo, 494), (164, 520), (200, 548), (262, 592), (318, 622), (380, 652), (432, 676)]) + 7 * ragged(30, 26, 6)
# primeiro a grama por cima da fenda velha: um pedaço do gramado do lado, com a mesma faixa de altura
velha = (xx > 352) & (xx < 604) & (yy > 156); src = np.roll(orig, -330, axis=1); a[velha] = src[velha]; faixa = velha & (yy < 178); a[faixa] = orig[np.clip(yy + 26, 0, H - 1).astype(int), np.clip(xx - 330, 0, W - 1).astype(int)][faixa]
fenda = (xx > L) & (xx < Rr) & (yy > topo)
w = Rr - L; fundoL = L + w * .40 + 6 * ragged(18, 20, 7); fundoR = L + w * .58 + 6 * ragged(18, 20, 8)
put(a, ndi.binary_dilation(fenda, iterations=7) & (yy > topo - 4) & ~fenda, '#6f7a45'); put(a, ndi.binary_dilation(fenda, iterations=4) & ~fenda & (yy > topo - 3), '#1c1f45')
put(a, fenda, '#15143a')
esq = fenda & (xx < fundoL); dir_ = fenda & (xx > fundoR)
put(a, esq, '#3c3a72'); put(a, esq & (noise(16, 60, 9) > .1), '#4c4a86'); put(a, esq & (xx < L + 10), '#6a669c')
put(a, dir_, '#8a7fae'); put(a, dir_ & (noise(18, 60, 10) > .05), '#b3a2c4'); put(a, dir_ & (xx > Rr - 16 - 5 * noise(20, 30, 12)), '#e3cfd0'); put(a, dir_ & (np.abs(np.sin((xx - L) / np.maximum(w, 1) * 46)) < .10), '#3c3a72')
put(a, fenda & (np.abs(yy - topo - 30 - 34 * noise(40, 20, 13)) < 1.5) & ~esq & ~dir_, '#2a2a5e')
nev = fenda & ~esq & ~dir_ & (yy > 330); put(a, nev, '#241f52')
# a ponte de volta, com os postes e as cordas
m = sam(f, [(480, 300), (360, 260), (618, 260), (420, 296), (560, 292), (480, 252)], neg=[(480, 200), (480, 380), (560, 220)], box=(350, 196, 630, 336), clip=(344, 196, 632, 338))
br = orig; warm = (br[..., 0] > br[..., 2] - 6) & (br[..., 0] > 70) & (yy > 196) & (yy < 336) & (xx > 350) & (xx < 630); warm &= ~((br[..., 1] > br[..., 0] - 8)); mm = m | ndi.binary_closing(warm & (np.abs(yy - 262) < 74), iterations=1)
lab, n = ndi.label(mm, np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=n + 1); c[0] = 0; mm = c[lab] > 60; mm &= ~((yy < 268) & (yy > 214) & (xx > 380) & (xx < 604) & (br.sum(-1) > 560)); mm = ndi.binary_dilation(mm) & (ndi.binary_fill_holes(mm) | (br.sum(-1) < 260) | mm)
mm &= ~((xx > 500) & (xx < 606) & (yy < 262) & ~(warm)); mm &= ~((yy < 232) & (xx > 384) & (xx < 604))
Image.fromarray((mm * 255).astype('uint8')).save('/tmp/claude-1000/s/905935378736/scratchpad/ponte-m.png')
a[mm] = orig[mm]; save('ruinas-ponte9', a)
