"""corta_niveis.py: recorta cada banca da folha de dez níveis: a banca (RGBA) e a sombra dela no chão, na grade da arte"""
import sys, os, numpy as np
sys.path.insert(0, '.')
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from recorte import fundo, liga
from reduz import reduz
CW, CH, MX, MY = 132, 128, 2, 8
W, H = 664, 272
def classe(rgb):
    f = fundo(rgb); r = rgb.astype(float) / f; m, s = r.mean(2), r.max(2) - r.min(2); R, G, B = r[..., 0], r[..., 1], r[..., 2]
    liso = (np.abs(r - 1).max(2) < .07) | ((m > .8) & (m < 1.04) & (s < .06))
    som = (m > .4) & (m < 1.03) & (B >= R - .01) & (B >= G) & (s < .36) & (R >= G - .06)
    halo = (m > .62) & (m < 1.12) & (R >= G - .01) & (G >= B - .01) & (s > .05) & (s < .5) & (B > .5)
    a = rgb.astype(int); lum = a @ [.3, .59, .11]; fundo_azul = (a[..., 2] > a[..., 0] + 38) & (a[..., 2] > a[..., 1] + 34) & (a[..., 1] >= a[..., 0] - 6) & (lum > 42) & (lum < 120)  # a sombra azul-escura de algumas folhas
    return liso, som | fundo_azul, halo, m
ORIG = {'A': ('r29', 'N{}'), 'B': ('r31', 'I{}970'), 'C': ('r31', 'I{}985')}
def folha10(key, seed):
    pasta, nome = ORIG[seed[0]]; nome = nome.format(key); f = f'corte/{nome}_{seed[1:]}.npy'
    if os.path.exists(f): d = np.load(f); return d[..., :3], d[..., 3] > 0, d[..., 4] > 0
    a = np.array(reduz(Image.open(f'{pasta}/{nome}_{seed[1:]}.png'), W, H)); liso, som, halo, m = classe(a); borda = np.zeros((H, W), bool); borda[0] = borda[-1] = True; borda[:, 0] = borda[:, -1] = True
    fora = liga(liso | som, borda)
    # o clarão da lanterna no chão: cresce do chão para dentro, só em cor quente e clara, no máximo 12 pixels
    q = fora.copy()
    for _ in range(12): q = q | (ndi.binary_dilation(q) & halo & ~((a.astype(int)[..., 0] > 236) & (a.astype(int)[..., 1] > 170)))
    fora = q
    lab, n = ndi.label((liso | som) & ~fora); c = np.bincount(lab.ravel(), minlength=n + 1); lis = np.bincount(lab.ravel(), weights=liso.ravel(), minlength=n + 1); c[0] = 0
    fora |= np.isin(lab, [i for i in range(1, n + 1) if c[i] > 220 and lis[i] > .25 * c[i]])  # o vão aberto do nível 1
    # o toldo creme às vezes deixa o fundo entrar: fecha a lona e o telhado
    d = ~fora
    for lv in range(1, 11):
        cx = MX + ((lv - 1) % 5) * CW + 62; cy = MY + ((lv - 1) // 5) * CH + 112; sl = (slice(max(0, cy - 104), cy - 56), slice(cx - 44, cx + 45)); q = np.pad(d[sl], 4); q = ndi.binary_fill_holes(ndi.binary_closing(q, np.ones((3, 7)))); d[sl] |= q[4:-4, 4:-4]
        # o chão que ficou preso entre a lanterna, o poste e os caixotes
        for x0, x1 in ((cx - 62, cx - 30), (cx + 31, cx + 64)):
            sl = (slice(cy - 58, min(H, cy + 4)), slice(max(0, x0), min(W, x1))); p = (liso | halo | (som & (m > .8)))[sl] & d[sl]; lab, n = ndi.label(p); c = np.bincount(lab.ravel(), minlength=n + 1); c[0] = 0; d[sl] &= ~(c[lab] >= 14)
    fora = ~d
    lab, n = ndi.label(d, np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=n + 1); d &= c[lab] >= 14
    sombra = fora & som & (m < .9) & ~d; lab, n = ndi.label(sombra); c = np.bincount(lab.ravel(), minlength=n + 1); sombra &= c[lab] >= 60
    np.save(f, np.dstack([a, d.astype('uint8'), sombra.astype('uint8')])); return a, d, sombra
def cruas(key, seed):
    a, d, s = folha10(key, seed); return classe(a)
def janela(m, lv, w=132, h=128, pe=14):
    """o pedaço da folha que é da célula (o que sai dela vira zero)"""
    cx = MX + ((lv - 1) % 5) * CW + 62; cy = MY + ((lv - 1) // 5) * CH + 112; x0, y0 = cx - w // 2, cy - (h - pe); out = np.zeros((h, w) + m.shape[2:], m.dtype)
    ys0, ys1, xs0, xs1 = max(0, y0), min(H, y0 + h), max(0, x0), min(W, x0 + w); out[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0] = m[ys0:ys1, xs0:xs1]; return out
def celula(key, seed, lv, w=132, h=128, pe=14):
    """(banca RGBA, máscara da sombra) numa tela w x h com o pé em (w/2, h-pe)"""
    a, d, s = folha10(key, seed); cx = MX + ((lv - 1) % 5) * CW + 62; cy = MY + ((lv - 1) // 5) * CH + 112; x0, y0 = cx - w // 2, cy - (h - pe)
    out = np.zeros((h, w, 4), 'uint8'); sm = np.zeros((h, w), bool); ys0, ys1 = max(0, y0), min(H, y0 + h); xs0, xs1 = max(0, x0), min(W, x0 + w)
    ym = MY + CH - 4 if lv > 5 else 0; yM = H if lv > 5 else MY + CH - 2; ys0, ys1 = max(ys0, ym), min(ys1, yM)
    q = np.dstack([a, d * 255])[ys0:ys1, xs0:xs1]; out[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0] = q; sm[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0] = s[ys0:ys1, xs0:xs1]
    # só o que é desta célula: o pedaço ligado ao meio, e o que está a menos de 60 do meio
    lab, n = ndi.label(out[..., 3] > 0, np.ones((3, 3)))
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        m = lab == i; xs = np.nonzero(m.any(0))[0]; meio = (xs.min() + xs.max()) / 2 - w / 2
        if abs(meio) > 58 or (m.sum() < 30): out[m, 3] = 0
    return out, sm
if __name__ == '__main__':
    S = '/tmp/claude-1000/s/905935378736/scratchpad/'; key = sys.argv[1]; seeds = [int(x) for x in sys.argv[2].split(',')]
    cv = Image.new('RGB', (10 * 132, len(seeds) * 128), (96, 128, 104))
    for j, s in enumerate(seeds):
        for lv in range(1, 11):
            b, sm = celula(key, s, lv); q = np.zeros((128, 132, 4), 'uint8'); q[sm] = (52, 40, 110, 92); im = Image.fromarray(q); im.alpha_composite(Image.fromarray(b)); cv.paste(im.convert('RGB') if False else Image.alpha_composite(Image.new('RGBA', im.size, (96, 128, 104, 255)), im).convert('RGB'), ((lv - 1) * 132, j * 128))
    cv.save(S + f'c-{key}.png'); cv.resize((cv.width * 2, cv.height * 2), Image.NEAREST).crop((0, 0, 1320, cv.height * 2)).save(S + f'c-{key}-a.png'); cv.resize((cv.width * 2, cv.height * 2), Image.NEAREST).crop((1320, 0, 2640, cv.height * 2)).save(S + f'c-{key}-b.png')
