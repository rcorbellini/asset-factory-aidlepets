"""Do mapa em cor chapada às partes do corpo. A pintura e o mapa têm 640 px e se encaixam; aqui cada pixel da pintura ganha uma parte.
As cores pedidas: cabeça vermelha, orelhas (crista, antenas, chifres) magenta, olhos brancos, laço ciano, corpo verde, cauda amarela,
braços ou asas roxos, patas azuis. O que o pincel deixou de outra cor (a barriga, o focinho) fica com o vizinho certo."""
import os, sys
sys.path[:0] = [os.path.expanduser('~/gerador-cenarios/mon'), os.path.expanduser('~/gerador-cenarios')]
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from corta import fina
NADA, CABECA, ORELHA, OLHO, LACO, CORPO, CAUDA, BRACO, PATA = range(9)
NOME = {CABECA: 'cabeca', ORELHA: 'orelha', LACO: 'laco', CORPO: 'corpo', CAUDA: 'cauda', BRACO: 'braco', PATA: 'pata'}
COR = {NADA: (40, 40, 46), CABECA: (235, 40, 40), ORELHA: (240, 60, 240), OLHO: (255, 255, 255), LACO: (40, 230, 235), CORPO: (60, 200, 70), CAUDA: (245, 225, 50), BRACO: (140, 50, 240), PATA: (50, 110, 250)}
OITO = np.ones((3, 3), bool)


def tons(im):
    x = np.asarray(im.convert('RGB')).astype(float) / 255; mx, mn = x.max(2), x.min(2); d = mx - mn + 1e-9; r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60; return h, d / (mx + 1e-9), mx


def classes(im):
    """a cor chapada → a parte que ela pede (o que não é cor pura fica sem parte)"""
    h, s, v = tons(im); c = np.zeros(h.shape, int); pura = (s > .55) & (v > .45)
    for k, a, b in ((CABECA, 338, 361), (CABECA, 0, 13), (CAUDA, 47, 68), (CORPO, 72, 160), (LACO, 168, 193), (PATA, 194, 250), (BRACO, 251, 288), (ORELHA, 289, 337)): c[pura & (h >= a) & (h < b)] = k
    c[(s < .16) & (v > .86)] = OLHO; return c


def pecas(m, minimo=60):
    lab, n = ndi.label(m, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); return [(lab == i) for i in range(1, n + 1) if t[i] >= minimo]


def espalha(c, m, passo=400):
    """o que ficou sem parte ganha a do vizinho mais perto, andando só por dentro do corpo"""
    c = c.copy()
    for _ in range(passo):
        falta = m & (c == 0)
        if not falta.any(): break
        antes = c.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            viz = np.roll(antes, (dy, dx), (0, 1)); ok = falta & (c == 0) & (viz > 0); c[ok] = viz[ok]
        if (c == antes).all(): break
    return c


def borda(a, b, r=5):  # quanto da peça a encosta em b
    return (ndi.binary_dilation(a, OITO, iterations=r) & b).sum()


def partes(pintura, mapa, corpo, semlaco=False, ajuste=()):
    """→ (máscara do corpo, parte de cada pixel, [(cx, cy, w, h) de cada olho, o de perto primeiro])
    ajuste: correções à mão, [(x, y, parte)]: a peça do mapa que passa por esse ponto é dessa parte"""
    im = Image.open(pintura).convert('RGB'); m = fina(im); L = Image.open(mapa).convert('RGB').resize(im.size, Image.NEAREST); c = classes(L); c[~ndi.binary_dilation(m, iterations=3)] = 0
    H, W = m.shape; ys, xs = np.nonzero(m); alto = ys.max() - ys.min() + 1; largo = xs.max() - xs.min() + 1; topo = ys.min(); junto = corpo in ('bolota', 'golem', 'fantasma')
    solto = np.zeros(c.shape, bool)
    for k in range(1, 9):  # as migalhas não contam
        lab, n = ndi.label(c == k, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); ruim = np.isin(lab, np.nonzero(t < (40 if k == OLHO else 90))[0]) & (lab > 0); c[ruim] = 0
    fixo = np.zeros(c.shape, bool)
    for x, y, k in ajuste:
        lab, n = ndi.label(c == c[y, x], OITO); g = lab == lab[y, x]; c[g] = k; fixo |= g
    olhos = []
    cab = max(pecas(c == CABECA) or [np.zeros(c.shape, bool)], key=lambda g: g.sum())
    for g in pecas(c == OLHO, 40):
        yy, xx = np.nonzero(g); w, h = xx.max() - xx.min() + 1, yy.max() - yy.min() + 1
        perto = borda(g, c == CABECA, 7) + borda(g, c == ORELHA, 7) + borda(g, c == 0, 7) * .3
        cheio = g.sum() / (w * h); tam = .035 * alto < max(w, h) < .36 * alto and .3 < w / h < 2.6 and cheio > .55
        if tam and perto > 20 and yy.mean() < topo + alto * (.8 if corpo in ('anfibio', 'inseto', 'golem') else .66): olhos.append((g.sum(), xx.mean(), yy.mean(), w, h, g))
        elif not fixo[g].any(): c[g] = 0
    olhos.sort(key=lambda o: -o[0])
    if len(olhos) > 1:  # o par: o maior e o que está na altura dele
        a = olhos[0]; b = [o for o in olhos[1:] if abs(o[2] - a[2]) < .85 * a[4] + 6 and abs(o[1] - a[1]) > .5 * a[3]]; olhos = [a] + b[:1]
    for o in olhos: c[o[5]] = 0
    # o laço: a peça grande e as pontas perto dela
    las = sorted(pecas(c == LACO), key=lambda g: -g.sum()); laco = np.zeros(c.shape, bool)
    if las:
        yy, xx = np.nonzero(las[0]); ref = las[0]
        if corpo in ('quadrupede', 'bipede', 'ave', 'serpente', 'anfibio', 'inseto'):  # o que fica junto da cabeça ganha do que é só grande
            ref = max(las, key=lambda g: g.sum() * (2 if borda(g, cab, 12) else 1))
        laco = ref.copy()
        for g in las:
            if g is not ref and ndi.distance_transform_edt(~ref)[g].min() < .07 * alto: laco |= g
        c[(c == LACO) & ~laco & ~fixo] = 0
    ylaco = np.nonzero(laco.any(1))[0].mean() if laco.any() else topo + alto * .45
    # a cauda fica do lado de trás; o amarelo no rosto ou na barriga é de quem está em volta
    xs_c = np.nonzero(c == CORPO)[1]; meio = xs_c.mean() if len(xs_c) else xs.mean()
    for g in pecas(c == CAUDA):
        if fixo[g].any(): continue
        yy, xx = np.nonzero(g)
        fora = borda(g, ~m, 4) / max(1, (ndi.binary_dilation(g, OITO, iterations=4) & ~g).sum())
        if (xx.mean() > meio + .1 * largo and corpo not in ('serpente', 'fantasma', 'bolota')) or fora < .22: c[g] = 0
    for g in pecas(c == ORELHA):  # a orelha sai da cabeça (ou do alto do bloco)
        if fixo[g].any(): continue
        yy, xx = np.nonzero(g); base = borda(g, c == CABECA, 9) + (borda(g, c == CORPO, 9) if junto else 0)
        fora = borda(g, ~m, 4) / max(1, (ndi.binary_dilation(g, OITO, iterations=4) & ~g).sum())
        if not base or fora < .2 or (not junto and corpo != 'inseto' and yy.min() > ylaco): c[g] = 0
    if not junto:  # o que é cabeça fica acima do laço; o que é corpo, abaixo
        for g in pecas(c == CORPO):
            yy, xx = np.nonzero(g)
            if not fixo[g].any() and g.sum() < .25 * (c == CORPO).sum() and yy.max() < ylaco and borda(g, cab, 7): c[g] = CABECA
        for g in pecas(c == CABECA):
            yy, xx = np.nonzero(g)
            if not fixo[g].any() and g.sum() < .3 * cab.sum() and yy.min() > ylaco and not borda(g, cab, 7): c[g] = 0
    # a barriga, o focinho: a mancha inteira vai para o vizinho com quem ela mais encosta
    cor = np.asarray(L).astype(int); q = (cor // 40); chave = q[..., 0] * 100 + q[..., 1] * 10 + q[..., 2]; falta = m & (c == 0)
    claro = falta & (np.asarray(L).max(2) > 120)
    for v in np.unique(chave[claro]):
        for g in pecas(claro & (chave == v), 160):
            anel = ndi.binary_dilation(g, OITO, iterations=6) & ~g; viz = np.bincount(c[anel & m], minlength=9); viz[[NADA, OLHO]] = 0; viz[[ORELHA, CAUDA]] //= 3
            if not viz.any(): continue
            k = viz.argmax(); yy = np.nonzero(g)[0].mean()
            if k in (LACO, CABECA, CORPO) and not junto and laco.any(): k = CABECA if yy < ylaco else CORPO
            c[g & (c == 0)] = k
    c[~m] = 0
    for o in olhos: c[o[5] & m] = CABECA if (c == CABECA).any() else CORPO
    c = espalha(c, m)
    return m, c, [(x, y, w, h) for _, x, y, w, h, _ in olhos]


def pinta(c): return Image.fromarray(np.array([COR[i] for i in range(9)], 'uint8')[c])


if __name__ == '__main__':
    out = sys.argv[1]; pares = [a.split(':') for a in sys.argv[2:]]; Z = 300; cv = Image.new('RGB', (len(pares) * Z, 3 * Z), (20, 20, 26))
    for i, (p, L, corpo) in enumerate(pares):
        m, c, olhos = partes(p, L, corpo); v = pinta(c); x = np.asarray(v).copy()
        for cx, cy, w, h in olhos: x[int(cy - 3):int(cy + 4), int(cx - w / 2):int(cx + w / 2)] = 255
        for j, im in enumerate((Image.open(p), Image.open(L), Image.fromarray(x))): cv.paste(im.convert('RGB').resize((Z, Z)), (i * Z, j * Z))
        print(p, {NOME[k]: int((c == k).sum()) for k in NOME if (c == k).any()}, 'olhos', len(olhos))
    cv.save(out)
