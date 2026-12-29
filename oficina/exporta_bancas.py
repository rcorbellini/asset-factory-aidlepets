"""exporta_bancas.py: grava no repositório as folhas das bancas (10 níveis: a banca inteira em cima, o que fica na frente de quem atende embaixo), a gente e a obra"""
import os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from bancas import pessoa, hsv
from monta_bancas import GENTE
from niveis import nivel, N, W, H, X, Y
from ver_feira import tom
from recorte import folha
R = '/home/rcorbellini/aidlepets-bosque/docs/cenas/bancas/'; os.makedirs(R, exist_ok=True)
S = '/tmp/claude-1000/s/905935378736/scratchpad/'
SOMBRA = (84, 66, 141, 115); TAMPO = 19
def frente(b, lv):
    a = np.array(b); al = a[..., 3] > 0; out = np.zeros_like(a); m = np.zeros((H, W), bool); m[Y - TAMPO + 1:Y + 1, X - 22:X + 23] = True; m &= al
    if lv < 9:
        h, s, v = hsv(a); lum = a[..., :3] @ [.3, .59, .11]; z = np.zeros((H, W), bool); z[Y - 42:Y - TAMPO + 4, X - 24:X + 25] = True
        q = al & z & ((((s > .5) & (v > .42)) | (lum > 112)) if lv > 1 else True); q = ndi.binary_fill_holes(ndi.binary_closing(np.pad(q, 2), np.ones((3, 3)))[2:-2, 2:-2]); lab, n = ndi.label(q, np.ones((3, 3)))
        for i in range(1, n + 1):
            c = lab == i; ys = np.nonzero(c.any(1))[0]
            if c.sum() < 12 or ys.max() < Y - TAMPO - 5: q[c] = False
        m |= ndi.binary_dilation(q, np.ones((3, 3))) & z & al if lv > 1 else q
    out[m] = a[m]; return Image.fromarray(out)
def limpo(p, pose, cx):  # o lilás do fundo que ficou preso entre o braço e o corpo
    a = np.array(p); c = a[..., :3].astype(int); lil = (c[..., 2] > c[..., 0] + 6) & (c[..., 2] > c[..., 1] + 9) & (c.sum(2) > 430) & (a[..., 3] > 0) & (np.abs(np.arange(a.shape[1]) - cx) > 7)
    if pose >= 2: a[lil, 3] = 0
    return Image.fromarray(a)
def main():
    for k in N:
        cv = Image.new('RGBA', (10 * W, 2 * H))
        for lv in range(1, 11):
            b, sm = nivel(k, lv); sm = ndi.binary_opening(ndi.binary_fill_holes(ndi.binary_closing(np.pad(sm, 6), np.ones((7, 7)))), np.ones((9, 9)))[6:-6, 6:-6]; q = np.zeros((H, W, 4), 'uint8'); q[sm] = SOMBRA
            im = Image.fromarray(q); im.alpha_composite(b); cv.paste(im, ((lv - 1) * W, 0)); cv.paste(frente(b, lv), ((lv - 1) * W, H))
        cv.save(R + k + '.png', optimize=True)
    G = Image.new('RGBA', (4 * 50, 4 * 50))
    for j, k in enumerate(N):
        for i, (p, cx, by) in enumerate(pessoa(k, GENTE[k])): G.paste(limpo(tom(p, .9, (.95, .93, 1.0), 1.05), i, cx) if k == 'boticario' else tom(p, .9, (.95, .93, 1.0), 1.05), (i * 50 + round(25 - cx), j * 50 + 48 - by))
    G.save(R + 'gente.png', optimize=True)
    # a obra: o andaime na escala da banca, o martelo levantado e batendo, e o cavalete com as tábuas
    a = folha('r20/O_72.png', 384, 128); b = folha('r20/O_72.png', 256, 85); O = Image.new('RGBA', (240, 112)); A = Image.fromarray(a).crop((0, 0, 128, 128)); bb = A.getbbox(); O.paste(A.crop(bb), (0, 112 - (bb[3] - bb[1]))); print('andaime', bb)
    x = 112
    for box in ((86, 0, 140, 85), (140, 0, 184, 85), (184, 0, 256, 85)): q = Image.fromarray(b).crop(box); bb = q.getbbox(); q = q.crop(bb); O.paste(q, (x, 112 - q.height)); print(box, (x, 112 - q.height, q.width, q.height)); x += q.width + 4
    O.save(R + 'obra.png', optimize=True)
main()
v = Image.new('RGB', (1320, 4 * 256), (96, 128, 104))
for j, k in enumerate(N): q = Image.open(R + k + '.png'); v.paste(q, (0, j * 256), q)
v.save(S + 'folhas.png'); g = Image.new('RGB', (440, 200), (96, 128, 104)); q = Image.open(R + 'gente.png'); g.paste(q, (0, 0), q); q = Image.open(R + 'obra.png'); g.paste(q, (200, 60), q); g.resize((1320, 600), Image.NEAREST).save(S + 'gob.png')
