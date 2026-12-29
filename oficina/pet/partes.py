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


def grupos(m, folga=5, minimo=60):
    """as peças que o traço do desenho separou (a nervura da nadadeira, o anel da cauda) contam como uma só"""
    lab, n = ndi.label(ndi.binary_dilation(m, OITO, iterations=folga), OITO); lab = np.where(m, lab, 0); t = np.bincount(lab.ravel(), minlength=n + 1); return [(lab == i) for i in range(1, n + 1) if t[i] >= minimo]


def hastes(m, minimo):
    """o que desce até o chão, de cada pé até onde ele se junta com o do lado"""
    H, W = m.shape; dono = np.zeros(m.shape, int); nasc = {}; junta = {}; pai = {}; n = 0
    def raiz(i):
        while pai[i] != i: i = pai[i]
        return i
    for y in range(H - 1, -1, -1):
        lab, q = ndi.label(m[y])
        for j in range(1, q + 1):
            xs = np.nonzero(lab == j)[0]; a, b = max(0, xs[0] - 1), min(W, xs[-1] + 2); de = {raiz(i) for i in (dono[y + 1, a:b] if y + 1 < H else []) if i}
            if not de: n += 1; pai[n] = n; nasc[n] = y; r = n
            else:
                vale = {i for i in de if nasc[i] - y >= minimo}; r = max(de, key=lambda i: nasc[i])
                if len(vale) > 1:
                    for i in vale: junta.setdefault(i, y)
                for i in de - {r}: pai[i] = r
            dono[y, xs] = r
    return [m & (dono == i) & (np.indices(m.shape)[0] > junta[i]) for i in junta]


def capsula(forma, x0, y0, x1, y1, r):
    Y, X = np.indices(forma); vx, vy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * vx + (Y - y0) * vy) / max(1e-6, vx * vx + vy * vy), 0, 1); return (X - x0 - t * vx) ** 2 + (Y - y0 - t * vy) ** 2 <= r * r


def borda(a, b, r=5):  # quanto da peça a encosta em b
    return (ndi.binary_dilation(a, OITO, iterations=r) & b).sum()


def partes(pintura, mapa, corpo, semlaco=False, ajuste=(), mao=None):
    """→ (máscara do corpo, parte de cada pixel, [(cx, cy, w, h) de cada olho, o de perto primeiro])
    ajuste: correções à mão, [(x, y, parte)]: a peça do mapa que passa por esse ponto é dessa parte"""
    im = Image.open(pintura).convert('RGB'); m = fina(im); L = Image.open(mapa).convert('RGB').resize(im.size, Image.NEAREST); c = classes(L); c[~ndi.binary_dilation(m, iterations=3)] = 0
    _, sat, val = tons(L); sil = ndi.binary_erosion(ndi.binary_fill_holes(ndi.binary_opening((sat > .3) & (val > .3) | (val > .86), OITO, iterations=2)), OITO, iterations=2); _, s0, v0 = tons(im); m = ndi.binary_fill_holes(m | sil & ((v0 > .86) & (s0 < .2) | (corpo == 'fantasma')))  # o pé branco no fundo claro: o mapa sabe que ele está ali
    tem = ndi.binary_opening(np.asarray(L).max(2) > 100, OITO, iterations=2); longe_ = ndi.distance_transform_edt(~tem) > 7; ys = np.nonzero(m)[0]; pe_ = np.indices(m.shape)[0] > ys.max() - .16 * np.ptp(ys); m = m & ~(longe_ & pe_) if corpo != 'fantasma' else m
    lab, n = ndi.label(m, OITO); t_ = np.bincount(lab.ravel(), minlength=n + 1); m = m & np.isin(lab, np.nonzero(t_ > 90)[0]); c = classes(L); c[~ndi.binary_dilation(m, iterations=3)] = 0
    H, W = m.shape; ys, xs = np.nonzero(m); alto = ys.max() - ys.min() + 1; largo = xs.max() - xs.min() + 1; topo = ys.min(); junto = corpo in ('bolota', 'golem', 'fantasma')
    solto = np.zeros(c.shape, bool)
    for k in range(1, 9):  # as migalhas não contam
        lab, n = ndi.label(c == k, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); ruim = np.isin(lab, np.nonzero(t < (40 if k == OLHO else 90))[0]) & (lab > 0); c[ruim] = 0
    fixo = np.zeros(c.shape, bool)
    for aj in ajuste:
        if aj[0] == 'c':  # a cápsula: um braço ou uma perna inteira
            _, x0, y0, x1, y1, r0, k, *de = aj; g = capsula(c.shape, x0, y0, x1, y1, r0) & m
            if de: g &= np.isin(c, de)
        elif len(aj) == 3: x, y, k = aj; lab, n = ndi.label(c == c[y, x], OITO); g = lab == lab[y, x]
        else:  # [x0, y0, x1, y1, parte] ou [x0, y0, x1, y1, parte, só as que eram]: tudo o que está no retângulo
            x0, y0, x1, y1, k, *de = aj; g = np.zeros(c.shape, bool); g[y0:y1, x0:x1] = True; g &= m
            if de: g &= np.isin(c, de)
        if k < 0: m = m & ~g; c[g] = 0; continue  # não é dele: sai do desenho
        c[g] = k; fixo |= g
    olhos = []; lum = np.asarray(im).astype(float) @ np.array([.3, .59, .11])
    cab = max(pecas(c == CABECA) or [np.zeros(c.shape, bool)], key=lambda g: g.sum()); rosto_ = max(pecas(ndi.binary_closing(np.isin(c, (CABECA, ORELHA, OLHO)), OITO, iterations=4)) or [m], key=lambda g: g.sum()); cy_, cx_ = np.nonzero(rosto_); hc = np.ptp(cy_) + 1
    for g in pecas(c == OLHO, 40):
        g = ndi.binary_fill_holes(g); yy, xx = np.nonzero(g); w, h = xx.max() - xx.min() + 1, yy.max() - yy.min() + 1; cheio = g.sum() / (.785 * w * h); pupila = (lum[g] < 80).mean()
        perto = borda(g, c == CABECA, 7) + borda(g, c == ORELHA, 7) + borda(g, c == 0, 7) * .3 + borda(g, c == BRACO, 7) * .5
        no_rosto = cx_.min() - 8 < xx.mean() < cx_.max() + 8 and cy_.min() - 8 < yy.mean() < cy_.min() + hc * (.66 if junto else .86)
        if .024 * alto < max(w, h) < .3 * alto and .3 < w / h < 2.2 and cheio > .72 and pupila > .07 and perto > 20 and no_rosto: olhos.append((g.sum(), xx.mean(), yy.mean(), w, h, g))
    olhos.sort(key=lambda o: -o[0])
    if len(olhos) > 1:  # o par: o maior e o que está na altura dele
        a = olhos[0]; b = [o for o in olhos[1:] if abs(o[2] - a[2]) < .85 * a[4] + 6 and abs(o[1] - a[1]) > .5 * a[3]]; olhos = [a] + b[:1]
    if mao: olhos = (olhos if mao[0] == '+' else []) + [(w * h, x, y, w, h, ((np.indices(c.shape)[1] - x) / (w / 2)) ** 2 + ((np.indices(c.shape)[0] - y) / (h / 2)) ** 2 <= 1) for x, y, w, h in [b for b in mao if b != '+']]  # marcados à mão
    c[(c == OLHO) & ~fixo] = 0
    for o in olhos: c[o[5]] = 0
    # o laço: a peça grande e as pontas perto dela
    _, spin, _ = tons(im); yo_ = np.mean([o[2] for o in olhos]) if olhos else topo + alto * .4
    for g in pecas(c == LACO):
        if np.median(spin[g]) > .42 and not fixo[g].any(): c[g] = CABECA if borda(g, c == CABECA, 9) else 0
    grosso = ndi.binary_opening(c == LACO, OITO, iterations=4); c[(c == LACO) & ~ndi.binary_dilation(grosso, OITO, iterations=6) & ~fixo] = 0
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
    fora_de = lambda g: borda(g, ~m, 9) / max(1, (ndi.binary_dilation(g, OITO, iterations=9) & ~g).sum())
    for g in grupos(c == CAUDA):
        if fixo[g].any(): continue
        yy, xx = np.nonzero(g); fora = fora_de(g)
        if (xx.mean() > meio + .1 * largo and corpo not in ('serpente', 'fantasma', 'bolota')) or fora < .22: c[g] = 0
    yolho = np.mean([o[2] for o in olhos]) if olhos else topo + alto * .4; tcab = max(1, (c == CABECA).sum()); alto_laco = np.quantile(np.nonzero(laco)[0], .2) if laco.any() else ylaco
    perto_olho = np.zeros(c.shape, bool)
    for o in olhos: Y, X = np.ogrid[:H, :W]; perto_olho |= ((X - o[1]) / (o[3] / 2 + 12)) ** 2 + ((Y - o[2]) / (o[4] / 2 + 12)) ** 2 <= 1
    # a orelha com a beirada da cor da cabeça: a ponta inteira que sai da cabeça é orelha se tem magenta dentro
    if corpo != 'inseto':
        U = (c == CABECA) | (c == ORELHA) | (c == 0) & m & ndi.binary_dilation(c == ORELHA, OITO, iterations=9); U = ndi.binary_fill_holes(ndi.binary_closing(U | perto_olho & m, OITO, iterations=4)) & m; d_ = ndi.distance_transform_edt(U); r = min(.1 * alto, .62 * d_.max()); miolo = d_ > r; ponta = U & (ndi.distance_transform_edt(~miolo) > r * 1.1)
        for g in pecas(ponta, 120):
            if (g & (c == ORELHA)).sum() > .16 * g.sum() and not (g & perto_olho).any() and np.nonzero(g)[0].mean() < yolho + .1 * alto: c[g & (c != LACO)] = ORELHA
        if corpo == 'serpente': c[(c == ORELHA) & ~fixo & ndi.binary_dilation(miolo, OITO, iterations=int(r)) & (np.indices(c.shape)[0] > yolho + .08 * alto) & ~ponta] = CABECA  # o queixo
    for g in grupos(c == ORELHA):  # a orelha sai da cabeça (ou do alto do bloco, ou do laço que a amarra)
        if fixo[g].any(): continue
        yy, xx = np.nonzero(g); base = borda(g, (c == CABECA) | (c == LACO), 14) + (borda(g, c == CORPO, 9) if junto else 0)
        if (g & perto_olho).sum() > .3 * perto_olho.sum(): c[g] = CABECA  # o capuz pintado no rosto não é orelha
        elif corpo == 'ave' and yy.mean() > yolho: c[g] = CABECA if xx.mean() > np.nonzero(cab)[1].mean() else CORPO  # o bico, ou o que ela leva nas costas
        elif corpo in ('bipede', 'bolota', 'golem') and yy.mean() > yolho + .22 * alto and (junto and borda(g, c == BRACO, 9) or not junto and yy.min() > alto_laco - .04 * alto): c[g] = BRACO  # o pincel puxou o braço para o magenta
        elif not base or fora_de(g) < .16 or (not junto and corpo != 'inseto' and yy.min() > ylaco) or (g.sum() < .04 * tcab and yy.mean() > yolho + .06 * alto) or (g.sum() < .015 * tcab and yy.mean() > yolho - .04 * alto): c[g] = 0
    # o braço e a pata: a cor às vezes troca, o lugar não. Quem toca o chão é pata; quem fica no alto é braço. O roxo no meio do rosto é sobrancelha
    chao = ys.max(); bracos = pecas(c == BRACO); maior = max([g.sum() for g in bracos] or [0])
    if corpo in ('bolota', 'bipede', 'golem', 'fantasma', 'ave', 'inseto'):
        for g in bracos:
            if fixo[g].any(): continue
            yy, xx = np.nonzero(g)
            if (g & perto_olho).sum() > .2 * g.sum(): c[g] = CABECA  # a máscara do rosto
            elif g.sum() < .3 * maior and fora_de(g) < .1: c[g] = 0
            elif corpo in ('bolota', 'bipede') and yy.min() > topo + .56 * alto and (yy.max() > chao - .08 * alto or borda(g, c == PATA, 7) > 8): c[g] = PATA
    if corpo in ('bolota', 'bipede', 'golem'):
        for g in pecas(c == PATA):
            yy, xx = np.nonzero(g)
            if not fixo[g].any() and yy.max() < chao - .14 * alto and (yy.min() < topo + .64 * alto or not borda(g, (c == PATA) & ~g, 9)): c[g] = BRACO
    if not junto:  # o que é cabeça fica acima do laço; o que é corpo, abaixo
        for g in pecas(c == CORPO):
            yy, xx = np.nonzero(g)
            if not fixo[g].any() and g.sum() < .25 * (c == CORPO).sum() and yy.max() < ylaco and borda(g, cab, 7): c[g] = CABECA
        for g in pecas(c == CABECA):
            yy, xx = np.nonzero(g)
            if not fixo[g].any() and g.sum() < .3 * cab.sum() and yy.min() > ylaco and not borda(g, cab, 7): c[g] = 0
    if corpo == 'ave':  # o bico de baixo que veio azul
        for g in pecas(c == PATA):
            if not fixo[g].any() and np.nonzero(g)[0].max() < topo + .6 * alto: c[g] = CABECA
    if corpo in ('quadrupede', 'anfibio'):
        c[(c == BRACO) & ~fixo] = PATA
        for g in pecas(c == CABECA):
            yy, xx = np.nonzero(g)
            if not (g & cab).any() and not fixo[g].any() and yy.max() > topo + .72 * alto and yy.mean() > topo + .45 * alto: c[g] = PATA
    # a barriga, o focinho: a mancha inteira vai para o vizinho com quem ela mais encosta
    cor = np.asarray(L).astype(int); q = (cor // 40); chave = q[..., 0] * 100 + q[..., 1] * 10 + q[..., 2]; falta = m & (c == 0)
    claro = falta & (np.asarray(L).max(2) > 120)
    for v in np.unique(chave[claro]):
        for g in pecas(claro & (chave == v), 160):
            anel = ndi.binary_dilation(g, OITO, iterations=6) & ~g; viz = np.bincount(c[anel & m], minlength=9); viz[[NADA, OLHO]] = 0; viz[[ORELHA, CAUDA]] //= 3; viz[BRACO] //= 4 if corpo in ('ave', 'bipede', 'golem', 'inseto') else 1
            if not viz.any(): continue
            k = viz.argmax(); yy = np.nonzero(g)[0].mean()
            if corpo != 'bolota' and k == PATA and np.nonzero(g)[0].max() < ys.max() - .1 * alto: k = CORPO  # a barriga entre as pernas
            if k in (LACO, CABECA, CORPO) and not junto and laco.any(): k = CABECA if yy < ylaco else BRACO if corpo == 'serpente' else CORPO
            c[g & (c == 0)] = k
    c[~m] = 0
    for o in olhos: c[o[5] & m] = CABECA if (c == CABECA).any() else CORPO
    c = espalha(c, m)
    if corpo == 'serpente' and laco.any():  # a rosca é o que está no chão; à esquerda sobe a cauda; o pescoço vai dela até o laço
        Y, X = np.indices(c.shape); larg_ = m.sum(1); r_ = ys.max()
        while r_ > 0 and larg_[r_] < .7 * larg_.max(): r_ -= 1  # a beirada de baixo é curva
        while r_ > 0 and larg_[r_] >= .62 * larg_.max(): r_ -= 1
        solta = ~fixo & ~laco & m; ro = Y > r_; lx = np.nonzero(laco)[1].mean(); ly = np.quantile(np.nonzero(laco)[0], .3); xr = np.nonzero(m & ro)[1]; cor_ = np.isin(c, (CORPO, CAUDA))
        c[solta & ro & cor_] = CORPO; c[solta & ro & ~cor_] = BRACO
        for g in pecas(solta & ~ro, 30):
            yy, xx = np.nonzero(g)
            if xx.mean() < lx - .16 * largo and yy.min() > topo - 1 and not (g & cab).sum() > .3 * g.sum(): c[g] = CAUDA
            else: c[g & (Y > ly) & (c != ORELHA)] = BRACO; c[g & (Y > ylaco)] = BRACO
        for g in pecas((c == BRACO) & ro & solta):  # a mancha solta na rosca é da rosca
            if np.nonzero(g)[0].min() > r_ + .06 * alto or np.nonzero(g)[1].mean() < xr.min() + .25 * np.ptp(xr): c[g] = CORPO
    if corpo in ('bipede', 'golem', 'quadrupede', 'ave') and not junto and laco.any():
        grande = max(pecas(c == CABECA) or [c < 0], key=lambda g: g.sum())
        for g in pecas((c == CABECA) & ~grande, 1):
            if np.nonzero(g)[0].mean() > ylaco and not fixo[g].any(): c[g] = CORPO
    if corpo == 'bipede' and not junto and laco.any():
        meio = np.nonzero(c == CORPO)[1].mean() if (c == CORPO).any() else xs.mean()
        for g in pecas((c == BRACO) & ~fixo, 300):
            yy, xx = np.nonzero(g); yo = int(ylaco + .09 * alto); alto_b = yy.min()
            if alto_b > ylaco + .17 * alto:
                r_ = max(.045 * alto, .5 * np.ptp(xx[yy < alto_b + .03 * alto])); li = np.nonzero(m[yo] & (c[yo] != CAUDA))[0]; esq = xx.mean() < meio; xo = li.min() + r_ if esq else li.max() - r_
                c[capsula(c.shape, xo, yo, xx[yy < alto_b + .03 * alto].mean(), alto_b, r_) & (c == CORPO) & ~fixo] = BRACO
    if corpo in ('quadrupede', 'bipede'):
        z = np.isin(c, (CORPO, PATA))
        for g in hastes(z, .06 * alto): c[g & (c == CORPO) & ~fixo] = PATA
    return m, c, [(x, y, w, h) for _, x, y, w, h, _ in olhos]


def pernas(im, m, c, corpo, mao=None):
    """uma etiqueta por perna: a linha preta da pintura separa a de perto da de longe, mesmo encostadas"""
    z = m & (c == PATA); lum = np.asarray(im.convert('RGB')).astype(float) @ np.array([.3, .59, .11]); alto = np.ptp(np.nonzero(m)[0]) + 1; tudo = np.zeros(c.shape, int)
    if not z.any(): return tudo
    if mao:  # [x0, y0, x1, y1, raio] de cada perna, marcadas à mão
        d = np.stack([ndi.distance_transform_edt(~capsula(c.shape, *v)) for v in mao]); return (d.argmin(0) + 1) * z
    maxi = {'quadrupede': 4, 'anfibio': 4, 'inseto': 6}.get(corpo, 2); melhor = []
    for corte, jeito in ((62, 0), (62, 1), (95, 0), (95, 1)):
        z1 = z & (lum > corte); livre = ndi.binary_erosion(ndi.binary_closing(z1, OITO), OITO, iterations=5) if jeito else ndi.binary_opening(z1, OITO, iterations=2)
        ps = [(g, *(f(np.nonzero(g)[i]) for i in (1, 0) for f in (np.min, np.max))) for g in pecas(livre, 40)]
        chao = np.nonzero(z)[0].max(); pes_ = [q for q in ps if q[4] > chao - .2 * alto and q[0].sum() > .001 * alto * alto]; pes_.sort(key=lambda q: -q[0].sum()); pern = []
        for q in pes_:  # os dedos e as placas ficam com a perna em que caem
            casa = next((p for p in pern if min(p[2], q[2]) - max(p[1], q[1]) > .72 * min(p[2] - p[1], q[2] - q[1])), None)
            if casa: casa[0] |= q[0]; casa[1:5] = [min(casa[1], q[1]), max(casa[2], q[2]), min(casa[3], q[3]), max(casa[4], q[4])]
            else: pern.append([q[0].copy(), *q[1:]])
        pern = [p for p in pern if p[0].sum() > .12 * max(x[0].sum() for x in pern)]
        if len(melhor) < len(pern) <= maxi: melhor = pern
    if len(melhor) < 2: return tudo
    marca = np.zeros(c.shape, int)
    for i, p in enumerate(melhor): marca[p[0]] = i + 1
    d = ndi.distance_transform_edt(marca == 0, return_indices=True)[1]; tudo = marca[d[0], d[1]] * z; return tudo


def pinta(c): return Image.fromarray(np.array([COR[i] for i in range(9)], 'uint8')[c])


if __name__ == '__main__':
    out = sys.argv[1]; pares = [a.split(':') for a in sys.argv[2:]]; Z = 300; cv = Image.new('RGB', (len(pares) * Z, 3 * Z), (20, 20, 26))
    for i, (p, L, corpo) in enumerate(pares):
        m, c, olhos = partes(p, L, corpo); v = pinta(c); x = np.asarray(v).copy()
        for cx, cy, w, h in olhos: x[int(cy - 3):int(cy + 4), int(cx - w / 2):int(cx + w / 2)] = 255
        for j, im in enumerate((Image.open(p), Image.open(L), Image.fromarray(x))): cv.paste(im.convert('RGB').resize((Z, Z)), (i * Z, j * Z))
        print(p, {NOME[k]: int((c == k).sum()) for k in NOME if (c == k).any()}, 'olhos', len(olhos))
    cv.save(out)
