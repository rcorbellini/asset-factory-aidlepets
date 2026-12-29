"""tira o fundo, o que saiu da criatura e a sombra, e devolve a pintura no mesmo lugar, sobre o fundo liso: a referência das poses feridas. uso: limpa.py CHAVES"""
import sys, os; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from corta import fina
from escolhas import POSES, R, TROCA, SAI, BURACO, FURO, CORTE, VENENO, COLA, OUTONO, TAPA, CHEIO, FECHO, CHEIA
LISO = (224, 214, 250)
CORES = {'raio': lambda a: (a[..., 2] > a[..., 0] + 10) & (a[..., 1] > a[..., 0] + 6) & (a.min(2) > 95),
 'sombra fria': lambda a: (np.abs(a[..., 0] - a[..., 1]) < 30) & (a[..., 2] > a[..., 0] + 12) & (a[..., 0] > 110) & (a[..., 0] < 205), 'azul': lambda a: (a[..., 2] > a[..., 0] + 40) & (a[..., 2] > a[..., 1] + 20) & (a[..., 0] < 70), 'branco': lambda a: (a.min(2) > 205) & (a.max(2) - a.min(2) < 34),
 'amarelo': lambda a: (a[..., 0] > 130) & (a[..., 1] > 100) & (a[..., 2] < 110),
 'halo': lambda a: (a[..., 0] >= a[..., 2] - 14) & (a[..., 0] > 185) & (a[..., 0] - a[..., 2] < 118) & (a[..., 1] > 135), 'verde': lambda a: (a[..., 1] > a[..., 2] + 4) & (a[..., 1] >= a[..., 0]),
 'claro': lambda a: a.min(2) > 135, 'neon': lambda a: (a[..., 1] > a[..., 0] + 55) & (a[..., 1] > a[..., 2] + 45) & (a[..., 1] > 120), 'fora do marrom': lambda a: ~ndi.binary_dilation(ndi.binary_opening((a[..., 0] > a[..., 1] + 14) & (a[..., 0] > a[..., 2] + 22), iterations=1), iterations=4)}
def arquivo(k, p): e = p != 'a' and POSES[k][p]; return f'chf/ref/{k}.png' if p == 'a' else f'{e[3] if len(e) > 3 else R}/{k}-{e[4] if len(e) > 4 else p}_{e[0]}.png'  # o 5º valor: a pose de onde esta sai
def mascara(k, p, buraco=70):
    im = Image.open(arquivo(k, p)).convert('RGB'); a = np.array(im)
    for x0, y0, x1, y1, cor in TROCA.get((k, p), []):
        c = a[y0:y1, x0:x1].astype(int); fora = ndi.binary_dilation(CORES[cor](c), iterations=3); d = ndi.distance_transform_edt(fora, return_indices=True)[1]; a[y0:y1, x0:x1] = c[d[0], d[1]]
    for de, (cx, cy, rx, ry), (dx, dy) in COLA.get((k, p), []):
        b = np.array(Image.open(arquivo(k, de)).convert('RGB')); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1; y, x = np.nonzero(e); a[y + dy, x + dx] = b[y, x]
    for pol, como in TAPA.get((k, p), []):
        from PIL import ImageDraw
        g = Image.new('L', im.size); ImageDraw.Draw(g).polygon(pol, fill=255); g = np.array(g) > 0; yy = np.mgrid[:a.shape[0], :a.shape[1]][0]; d = ndi.distance_transform_edt(g, return_indices=True)[1]; perto = a[d[0], d[1]]
        if como == 'fundo': cor = np.median(a[:10].reshape(-1, 3), 0); a[g & (yy < 450)] = cor; g &= yy >= 450
        a[g] = perto[g]
    for x0, y0, x1, y1 in OUTONO.get((k, p), []):
        import colorsys
        c = a[y0:y1, x0:x1]; f = c.astype(float) / 255; mx, mn = f.max(2), f.min(2); q = (f[..., 1] >= f[..., 0] - .02) & (f[..., 1] > f[..., 2] - .04) & (mx > .12) & (mx - mn > .08); y, x = np.nonzero(q)
        for i, j in zip(y, x): h, s, v = colorsys.rgb_to_hsv(*f[i, j]); c[i, j] = [round(255 * w) for w in colorsys.hsv_to_rgb(.105 if v > .4 else .075, min(1, s * 1.25 + .1), min(1, v * 1.35))]
    for x0, y0, x1, y1 in VENENO.get((k, p), []):
        c = a[y0:y1, x0:x1].astype(float); q = (c[..., 0] > 190) & (c[..., 1] > 70) & (c[..., 2] < 110) & (c[..., 0] > c[..., 1] + 25); L = (c @ [.3, .59, .11])[..., None] / 255; c[q] = (np.array([120, 232, 70]) * (.45 + L * .9)).clip(0, 255)[q]; a[y0:y1, x0:x1] = c.round()
    im = Image.fromarray(a); m = fina(im, BURACO.get((k, p), BURACO.get(k, buraco))); e = (0, [], '') if p == 'a' else POSES[k][p]
    if k in CHEIO: m = ndi.binary_fill_holes(m)
    for x0, y0, x1, y1 in FECHO.get((k, p), []):
        l = np.pad((np.array(im)[y0:y1, x0:x1] @ [.3, .59, .11]) < 120, 8); l = ndi.binary_closing(l, iterations=6); m[y0:y1, x0:x1] |= ndi.binary_opening(ndi.binary_fill_holes(l), iterations=1)[8:-8, 8:-8]
    for pol in CHEIA.get((k, p), []):
        from PIL import ImageDraw
        g = Image.new('L', im.size); ImageDraw.Draw(g).polygon(pol, fill=255); m |= np.array(g) > 0
    if (k, p) in FURO:  # o vão que ficou fechado: a mancha lisa da cor do fundo, a partir de um ponto dela
        bg = np.median(a[:10].reshape(-1, 3), 0); lab, n = ndi.label((np.abs(a.astype(int) - bg).max(2) < 14) & m)
        for x, y in FURO[k, p]:
            v = lab[y - 9:y + 10, x - 9:x + 10]; ids = np.bincount(v.ravel(), minlength=n + 1); ids[0] = 0
            if ids.any(): m &= ~ndi.binary_dilation(lab == ids.argmax(), iterations=2)
    for x0, y0, x1, y1 in e[1]: m[y0:y1, x0:x1] = False
    if (k, p) in CORTE:
        from PIL import ImageDraw
        g = Image.new('L', im.size); d = ImageDraw.Draw(g); [d.polygon(q, fill=255) for q in CORTE[k, p]]; m &= np.array(g) == 0
    for x0, y0, x1, y1, cor in SAI.get((k, p), []):
        if cor == 'halo':  # o clarão pintado em volta da luz: sai o que encosta no fundo sem passar por uma linha
            q = m[y0:y1, x0:x1]; c = CORES[cor](np.array(im)[y0:y1, x0:x1].astype(int)); lab, n = ndi.label((c | ~q)); fora = np.unique(lab[~q]); q &= ~(np.isin(lab, fora[fora > 0]) & c); continue
        c = CORES[cor](np.array(Image.open(arquivo(k, p)).convert('RGB'))[y0:y1, x0:x1].astype(int)); m[y0:y1, x0:x1] &= ~(c if cor.startswith(('fora', 'claro')) else ndi.binary_dilation(c, iterations=2))
    if len(e) < 3 or '+' not in e[2]: lab, n = ndi.label(m, np.ones((3, 3))); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; m = lab == t.argmax()
    return im, m
def limpa(k, p):
    im, m = mascara(k, p); a = np.array(im); a[~m] = LISO; os.makedirs('chf/limpo', exist_ok=True); f = f'chf/limpo/{k}-{p}.png'; Image.fromarray(a).save(f); return f
if __name__ == '__main__':
    for k in sys.argv[1].split(','):
        for p in ['a', *POSES[k]]: limpa(k, p)
        print(k, 'ok')
