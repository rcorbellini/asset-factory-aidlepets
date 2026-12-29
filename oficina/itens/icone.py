"""da pintura ao ícone: tira o fundo, reduz à grade (48 na lista, 24 no pequeno, 64 no rancho), fecha a linha de fora em um pixel e separa a pedra.
A pedra vai no verde puro (o vermelho igual ao azul): a página troca pela cor do elemento."""
import os, sys, json, warnings; warnings.filterwarnings('ignore')
sys.path[:0] = [os.path.expanduser('~/gerador-cenarios/' + p) for p in ('pet', 'mon', '')]; os.chdir(os.path.expanduser('~/gerador-cenarios'))
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from corta import fina, encolhe, paleta
from ossos import liga
from bancas import hsv
OITO = np.ones((3, 3)); LUZ = np.array([.3, .59, .11])
GEMAS = {'brasa': ('#5a0f12', '#c22a22', '#ff5a3a', '#ff9a62', '#ffe0b0'), 'mare': ('#0c2a6a', '#1c6cc8', '#3ab4ff', '#8adcff', '#eafaff'), 'folha': ('#0e4a28', '#279a3c', '#5adc5a', '#a8f088', '#f0ffd8'),
         'raio': ('#6a3c08', '#c88a12', '#ffd21e', '#fff07a', '#fffde0'), 'sombra': ('#30106a', '#7a2cc8', '#c45aff', '#e0a0ff', '#faeaff'), 'rocha': ('#0c4a4e', '#1e9a92', '#5ae2d2', '#a8f8ea', '#f0fffc'),
         '': ('#3a3c5a', '#8084a8', '#c8cce6', '#eef0fc', '#ffffff')}
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def mascara(a, buraco=70, junta=60):
    m = fina(Image.fromarray(a), buraco); lab, n = ndi.label(ndi.binary_dilation(m, iterations=4)); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0
    return m & np.isin(lab, np.nonzero(t >= max(junta, t.max() * .012))[0])


def mascara_simples(a, corte=30):
    """quando a `mascara` fina come um pedaço (o cabo oliva da língua): tudo o que não é a cor do fundo, com o miolo cheio, no pedaço maior"""
    fundo = np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0); m = ndi.binary_fill_holes(ndi.binary_closing(np.abs(a.astype(float) - fundo).max(-1) > corte, OITO, iterations=1)); m = ndi.binary_opening(m, OITO)
    lab, n = ndi.label(m); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; return lab == t.argmax()


def tinge(a, h0, h1, dh, ks=1, kv=1):
    """a cor certa numa pintura boa: gira o matiz de uma faixa (a tigela cinza que devia ser azul, a alga que puxou para o oliva)"""
    q = np.asarray(Image.fromarray(a).convert('HSV')).astype(float).copy(); h = q[..., 0] * 360 / 255; d = (h >= h0) & (h <= h1) & (q[..., 1] > 14)
    q[d, 0] = ((h[d] + dh) % 360) * 255 / 360; q[d, 1] = np.clip(q[d, 1] * ks, 0, 255); q[d, 2] = np.clip(q[d, 2] * kv, 0, 255)
    return np.asarray(Image.fromarray(q.round().astype('uint8'), 'HSV').convert('RGB')).copy()


def sem_brilho(a, m, h0, h1, smax=.5, vmin=.6):
    """a luz que a pintura deixou no fundo em volta da coisa (o verde claro do cajado): sai pela faixa de matiz"""
    h, s, v = hsv(np.dstack([a, np.full(a.shape[:2], 255, 'uint8')])); h = h * 360 if h.max() <= 1.01 else h; q = ndi.binary_opening(m & (h > h0) & (h < h1) & (s < smax) & (v > vmin), OITO)
    return m & ~ndi.binary_dilation(q, OITO, iterations=1)


def sem_sombra(a, m):
    """a sombra que a pintura deixou no fundo lilás: tem o matiz dele, só que mais forte. Sai o que encosta no fundo"""
    h, s, v = hsv(np.dstack([a, np.full(a.shape[:2], 255, 'uint8')])); h = h * 360 if h.max() <= 1.01 else h; b = ~m; fh = np.median(h[:12]); d = np.abs((h - fh + 180) % 360 - 180)
    q = m & (d < 22) & (v > .52) & (s > .06) & (s < .62); lab, n = ndi.label(q | b); fora = np.unique(lab[b]); return m & ~(q & np.isin(lab, fora[fora > 0]))


def verde(a, m):  # a pedra: o verde da pintura
    h, s, v = hsv(np.dstack([a, (m * 255).astype('uint8')])); h = h * 360 if h.max() <= 1.01 else h; g = m & (h > 84) & (h < 176) & (s > .22) & (v > .1)
    if not g.any(): return g
    g = ndi.binary_closing(g, OITO, iterations=2) & m; lab, n = ndi.label(g); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; g = np.isin(lab, np.nonzero(t >= max(24, t.max() * .06))[0]); return ndi.binary_fill_holes(g) & m


def reduz(a, m, lado, folga=1, k=None, cheio=.42):
    """a redução à grade: a cor vem da pintura (a que foge da vizinhança pesa mais) e a linha de fora fecha em um pixel, na cor escura dela"""
    ys, xs = np.nonzero(m); w0, h0 = np.ptp(xs) + 1, np.ptp(ys) + 1; k = k or max(w0, h0) / (lado - 2 * folga); W, H = int(np.ceil(w0 / k)) + 2, int(np.ceil(h0 / k)) + 2; x0, y0 = xs.min() - (W * k - w0) / 2, ys.min() - (H * k - h0) / 2
    def corta(img): q = Image.new('RGB', (round(W * k), round(H * k))); q.paste(Image.fromarray(img), (-round(x0), -round(y0))); return q
    miolo = ndi.binary_erosion(m, OITO, iterations=max(1, round(k * .3))); miolo |= m & ~ndi.binary_dilation(miolo, OITO, iterations=4); d = ndi.distance_transform_edt(~miolo, return_indices=True)[1]
    cor = encolhe(corta(a[d[0], d[1]]), W, H).astype(float); cob = np.asarray(corta(np.repeat((m * 255).astype('uint8')[..., None], 3, 2)).convert('L').resize((W, H), Image.BOX)) / 255
    al = liga(cob > cheio, cob); g = np.asarray(corta(np.repeat((verde(a, m) * 255).astype('uint8')[..., None], 3, 2)).convert('L').resize((W, H), Image.BOX)) / 255 > .5
    return cor, al, g & al


def linha(cor, al, forca=.72):
    """a linha de fora: o pixel da beira, na cor escura do próprio objeto"""
    p = np.pad(al, 1); beira = al & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]); L = cor @ LUZ; esc = beira & (L < 84)
    tinta = np.median(cor[esc], 0) if esc.sum() > 8 else np.median(cor[al], 0) * .26
    tinta = tinta * min(1, 46 / max(1, tinta @ LUZ)); c = cor.copy(); claro = beira & (L > 60); c[claro] = c[claro] * (1 - forca) * .55 + tinta * (1 - (1 - forca) * .55); return c, beira


def icone(f, lado=48, buraco=70, cores=30, folga=1, cheio=.42, pedra=True, tira=None, m=None, pe=None, sombra=False, cheia=False, simples=0, brilho=None, matiz=None):
    a = np.asarray(Image.open(f).convert('RGB')).copy() if isinstance(f, str) else f
    if m is None: m = mascara_simples(a, simples) if simples else mascara(a, buraco)
    if matiz: a = tinge(a, *matiz)
    if brilho: m = sem_brilho(a, m, *brilho)
    if cheia: m = ndi.binary_fill_holes(m)  # o miolo que tem a cor do fundo (o creme da cápsula) fica
    if tira is not None: m = m & ~tira
    if sombra: m = ndi.binary_opening(sem_sombra(a, m), OITO) & m
    cor, al, g = reduz(a, m, lado, folga, cheio=cheio); c, beira = linha(cor, al); g &= pedra
    im = np.dstack([c.clip(0, 255).round().astype('uint8'), (al * 255).astype('uint8')]); paleta([im], cores, 6)
    if g.any():
        L = im[..., :3].astype(float) @ LUZ; dentro = g & ~beira
        if dentro.any():  # a pedra em cinco luzes, sempre as mesmas, da sombra ao brilho
            l = L[dentro]; lo, hi = np.percentile(l, 4), np.percentile(l, 97); t = np.clip((l - lo) / max(1, hi - lo), 0, 1); q = np.digitize(t, [.16, .42, .7, .9]); tom = np.array([[20, 70, 20], [40, 130, 40], [70, 190, 70], [130, 226, 130], [220, 250, 220]])
            im[dentro, :3] = tom[q]
    tela = np.zeros((lado, lado, 4), 'uint8'); H, W = al.shape; ys, xs = np.nonzero(im[..., 3]); b = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h, w = b.shape[:2]; y, x = (lado - h) // 2 if pe is None else max(0, lado - h - pe), (lado - w) // 2; tela[y:y + h, x:x + w] = b; return tela


def encaixa(im, el=''):  # a cor da pedra
    im = im.copy(); r, g, b, al = (im[..., i].astype(int) for i in range(4)); q = (al > 0) & (r == b) & (g > r + 20); L = im[..., :3].astype(float) @ LUZ; tom = [np.array(t) @ LUZ for t in ([20, 70, 20], [40, 130, 40], [70, 190, 70], [130, 226, 130], [220, 250, 220])]
    for i, (l, h) in enumerate(zip(tom, GEMAS[el])): im[q & (np.abs(L - l) < 6), :3] = rgb(h)
    return im


def folha(ims, colunas, zoom, fundo='#3a3f6b', nomes=None, passo=None):
    n = len(ims); s = passo or max(i.shape[0] for i in ims); L = -(-n // colunas); t = Image.new('RGB', (colunas * (s * zoom + 8), L * (s * zoom + (18 if nomes else 8))), '#12131f'); d = ImageDraw.Draw(t)
    for i, im in enumerate(ims):
        x, y = i % colunas * (s * zoom + 8) + 4, i // colunas * (s * zoom + (18 if nomes else 8)) + 4; d.rectangle((x, y, x + s * zoom - 1, y + s * zoom - 1), fill=fundo[i] if isinstance(fundo, list) else fundo)
        q = Image.fromarray(im).resize((im.shape[1] * zoom, im.shape[0] * zoom), Image.NEAREST); t.paste(q, (x + (s - im.shape[1]) * zoom // 2, y + (s - im.shape[0]) * zoom // 2), q)
        if nomes: d.text((x + 1, y + s * zoom), nomes[i], fill='#d8daf0')
    return t
