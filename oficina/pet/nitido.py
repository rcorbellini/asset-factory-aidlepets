"""A redução nítida (29/12/2026, o dono: "o Taku meio esfumaçado a feição do rosto"). A de antes escolhia, em cada célula, uma cor no meio
do caminho entre o traço e a pele, e a boca saía como uma mancha. Aqui o traço e a pele são separados antes: a célula é de um ou do outro."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
LUZ = np.array([.3, .59, .11]); OITO = np.ones((3, 3), bool)
def fecha(q, footprint):  # o fechamento, com o disco (o cv2 faz em um instante o que o scipy faz em segundos)
    import cv2; cv2.setNumThreads(1); return cv2.morphologyEx(np.asarray(q, np.float32), cv2.MORPH_CLOSE, footprint.astype('uint8')).astype(float)


disco = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + .3


def tira_olhos(a, m, olhos):
    """apaga o olho pintado sem deixar mancha: a cor de volta vem só de pele lisa, longe do traço e da beira do olho"""
    if not len(olhos): return a
    H, W = m.shape; Y, X = np.ogrid[:H, :W]; furo = np.zeros(m.shape, bool); perto = furo.copy()
    for x, y, w, h in olhos:
        furo |= ((X - x) / (w / 2 + 8)) ** 2 + ((Y - y) / (h / 2 + 8)) ** 2 <= 1; perto |= ((X - x) / (w / 2 + 40)) ** 2 + ((Y - y) / (h / 2 + 40)) ** 2 <= 1
    L = ndi.gaussian_filter(a @ LUZ, .7); g = ndi.gaussian_gradient_magnitude(L, 1.0); traco = fecha(L, footprint=disco(8)) - L > 26
    fonte = m & ~furo & ~ndi.binary_dilation((g > 7) | traco, iterations=2) & (L > 34)
    furo &= m; anel = m & ndi.binary_dilation(furo, iterations=6) & ~ndi.binary_dilation(furo, iterations=1) & ~traco
    if anel.sum() > 40:  # a pálpebra tem o tom da pele em volta do olho, e não o da folha ou da franja ao lado
        ref = np.median(L[anel]); igual = fonte & (np.abs(L - ref) < 34)
        if (igual & perto).sum() > 60: fonte = igual
    if (fonte & perto).sum() < 60: fonte = m & ~furo & ~traco
    # a borda do olho que sobrou fora do furo (o branco, o cílio) sai junto
    sobra = perto & m & ~fonte & ndi.binary_dilation(furo, iterations=5); buraco = furo | sobra & ~traco
    j = ndi.distance_transform_edt(~fonte, return_indices=True)[1]; b = a.astype(float); b[buraco] = a[j[0], j[1]][buraco]
    for s in (6, 3, 2):
        n = np.stack([ndi.gaussian_filter(b[..., i] * m, s) for i in range(3)], -1) / (ndi.gaussian_filter(m.astype(float), s)[..., None] + 1e-6); fundo = ndi.binary_erosion(buraco, iterations=1); b[fundo] = n[fundo]
    return b.round().clip(0, 255).astype('uint8')


def reduz(a, m, x0, y0, k, W, H, beira=None, n=7, corte=.30, rosto=None, solto=3):
    """a pintura `a` (com a figura em `m`) na grade W × H, com a célula de lado `k` a partir de (x0, y0)"""
    a = a.astype(float); L = ndi.gaussian_filter(a @ LUZ, .6); fora = ndi.distance_transform_edt(m)
    r = max(3, int(round(k * .9))); fundo = fecha(np.where(m, L, 0), footprint=disco(r)); alto = fundo - L
    traco = m & (alto > 30) & (alto > fundo * .20); contorno = traco & (fora <= max(3, 1.0 * (beira or k))) & (L < 130)
    viva = m & ~contorno & (fora > 1.5); viva = viva if viva.any() else m
    j = ndi.distance_transform_edt(~viva, return_indices=True)[1]; c = a[j[0], j[1]]; t = (traco & ~contorno)[j[0], j[1]]
    borda = ndi.binary_dilation(t, OITO) & ~t  # a franja do traço não é nem um nem outro
    u = (np.arange(n) + .5) / n; ys = np.clip((y0 + (np.arange(H)[:, None] + u) * k).astype(int), 0, a.shape[0] - 1); xs = np.clip((x0 + (np.arange(W)[:, None] + u) * k).astype(int), 0, a.shape[1] - 1)
    bloco = lambda q: q[ys[:, :, None, None], xs[None, None]].transpose(0, 2, 1, 3, *range(4, q.ndim + 2)).reshape(H, W, n * n, *q.shape[2:])
    C, T, B = bloco(c), bloco(t), bloco(borda); cov = T.mean(2)
    pega = lambda w: np.take_along_axis(C, np.where(w, 0, 1e9).__add__(_soma(C, w)).argmin(2)[..., None, None], 2)[:, :, 0]
    pele = ~T & ~B; pele = np.where(pele.any(2, keepdims=True), pele, ~T); pele = np.where(pele.any(2, keepdims=True), pele, True)
    linha = cov > corte
    lab, q = ndi.label(linha, OITO); t_ = np.bincount(lab.ravel(), minlength=q + 1); fica = t_ >= solto; fica[0] = False
    if rosto is not None: fica[np.unique(lab[rosto & linha])] = True; fica[0] = False  # a boca pode ser curta
    linha = fica[lab]
    # a linha fina que passa entre duas células fica na que tem mais dela
    o = pega(pele); tt = np.where(T.any(2, keepdims=True), T, True); escuro = pega(tt); o[linha] = escuro[linha] * .86 + o[linha] * .14
    return o.round().clip(0, 255).astype('uint8'), linha


def _soma(C, w):
    """a cor da maioria: a amostra com a menor soma de distâncias às outras da célula"""
    H, W, n = w.shape; out = np.zeros((H, W, n), np.float32); C = C.astype(np.float32); w = w.astype(np.float32)
    for y in range(H):
        c = C[y]; q = (c * c).sum(-1); d = np.sqrt(np.maximum(q[:, :, None] + q[:, None] - 2 * np.einsum('xic,xjc->xij', c, c, optimize=True), 0)); out[y] = (np.minimum(d, 90) * w[y][:, :, None]).sum(1) / np.maximum(1, w[y].sum(1))[:, None]
    return out


def paleta(o, al, cores=36):
    """menos cores, e o degradê vira cacho de pixel"""
    if not al.any(): return o
    im = Image.fromarray(o[al][None]); q = im.quantize(cores, method=Image.MEDIANCUT, kmeans=3, dither=0).convert('RGB'); o = o.copy(); o[al] = np.asarray(q)[0]; return o


def rosto_de(Q, z=1):
    """a faixa do rosto onde mora a boca: embaixo dos olhos"""
    q = np.zeros((Q['H'] * z, Q['W'] * z), bool)
    if not Q['olhos']: return q
    o = Q['olhos']; a = o[0]; b = o[-1]; y0 = max(a[1], b[1]) + a[3] * .45; q[int(max(0, y0 * z)):int((y0 + a[3] * 1.9) * z), int(max(0, (min(a[0], b[0]) - a[2] * .4) * z)):int((max(a[0], b[0]) + a[2] * 2.2) * z)] = True; return q


def corpo2(Q, m, cont):
    """a silhueta na grade dobrada: a da pintura, sem a linha de fora e sem passar da de hoje"""
    H, W, k = Q['H'], Q['W'], Q['k'] / 2; n = 5; u = (np.arange(n) + .5) / n; ys = np.clip((Q['y0'] + (np.arange(H * 2)[:, None] + u) * k).astype(int), 0, m.shape[0] - 1); xs = np.clip((Q['x0'] + (np.arange(W * 2)[:, None] + u) * k).astype(int), 0, m.shape[1] - 1)
    c = lambda q: q[ys[:, :, None, None], xs[None, None]].mean((1, 3)); al = Q['al'].repeat(2, 0).repeat(2, 1); dentro, tudo = c(m & ~cont), c(m)
    q = (dentro > .5) & ndi.binary_dilation(al, OITO) | al & (dentro > .3) | al & ndi.binary_erosion(al, OITO, iterations=1) & (tudo > .4)
    vazia = Q['al'] & (q.reshape(H, 2, W, 2).sum((1, 3)) < 2); q |= vazia.repeat(2, 0).repeat(2, 1)  # a antena de um pixel continua inteira
    lab, n = ndi.label(q, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; q &= np.isin(lab, np.nonzero(t >= 6)[0])
    for _ in range(12):  # o pedaço que a cena tem ligado e aqui se soltou (a canela fina) volta pelo caminho de lá
        lab, n = ndi.label(q, OITO); casa, _n = ndi.label(al, OITO)
        if n < 2: break
        t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; dono = lab == t.argmax(); fora = [i for i in range(1, n + 1) if i != t.argmax()]; antes = q.sum()
        for i in fora: d = ndi.distance_transform_edt(~dono) + ndi.distance_transform_edt(lab != i); livre = al | q; q |= livre & (d <= d[livre].min() + 1.5)
        if q.sum() == antes: break
    return q


def contorno(a, m, k):
    L = ndi.gaussian_filter(a.astype(float) @ LUZ, .6); f = fecha(np.where(m, L, 0), footprint=disco(max(3, int(round(k * .9))))); return m & (f - L > 30) & (f - L > f * .2) & (ndi.distance_transform_edt(m) <= max(3, k)) & (L < 130)


def refaz(Q, cores=(32, 56)):
    """troca a cor do rosto pela nítida e dá a versão da ficha, com o dobro da grade. O corpo, os ossos e os pesos continuam os mesmos"""
    im, m, _, _, olhos = Q['inteiro']; a = np.asarray(im); lim = tira_olhos(a, m, olhos); k = Q['k']; al = Q['al']
    um, _ = reduz(lim, m, Q['x0'], Q['y0'], k, Q['W'], Q['H'], rosto=rosto_de(Q)); al2 = corpo2(Q, m, contorno(lim, m, k))
    dois, _ = reduz(lim, m, Q['x0'], Q['y0'], k / 2, Q['W'] * 2, Q['H'] * 2, beira=k, corte=.4, rosto=rosto_de(Q, 2), solto=4)
    # na cena, o corpo fica com a redução que guarda a textura (a rachadura, o veio, a escama); só o rosto troca de cor
    from exporta import cabeca
    Y, X = np.indices(al.shape); zona = np.zeros(al.shape, bool)
    for x, y, w, h in Q['olhos']: zona |= ((X - x) / (w * .5 + 2.2)) ** 2 + ((Y - y) / (h * .5 + 2.2)) ** 2 <= 1
    zona &= cabeca(Q); Q['cor'] = np.where(zona[..., None], um, Q['cor']).astype('uint8'); Q['fina'] = np.dstack([paleta(dois, al2, cores[1]), al2.astype('uint8') * 255]) * al2[..., None]; return Q


def riso(Q, um, ficha):
    """a boca fechada, tirada da pintura fina: um traço por coluna, que a página carimba no rosto como faz com os olhos. Pintada na pele, ela se
    partia em pontos quando ele achatava. A boca comprida (o sapo, a serpente) e o bico continuam na pintura"""
    f = Q['fina']; al = f[..., 3] > 0; cab = al & um.repeat(2, 0).repeat(2, 1); L = f[..., :3].astype(float) @ LUZ; g = fecha(np.where(cab, L, 0), footprint=disco(3)); t = cab & ndi.binary_erosion(al, OITO, iterations=2) & (g - L > 26) & rosto_de(Q, 2)
    for x, y, w, h in Q['olhos']: Y, X = np.indices(t.shape); t &= ((X / 2 - x) / (w * .5 + 1.5)) ** 2 + ((Y / 2 - y) / (h * .5 + 1.5)) ** 2 > 1
    lab, n = ndi.label(t, OITO); bx, by = ficha['boca']; melhor = None
    for i in range(1, n + 1):
        y, x = np.nonzero(lab == i); w, h = np.ptp(x) + 1, np.ptp(y) + 1; d = np.hypot((x.mean() + .5) / 2 - bx, (y.mean() + .5) / 2 - by)
        if 5 <= w <= 14 and h <= max(4, w * .75) and len(x) <= w * 2.6 and d < 7 and (melhor is None or d - w * .3 < melhor[0]): melhor = (d - w * .3, i)
    if not melhor: return None
    q = lab == melhor[1]; H, W = Q['al'].shape; c = q.reshape(H, 2, W, 2).sum((1, 3)); cols = [x for x in np.nonzero(c.any(0))[0] if c[:, x].sum() >= 2]
    if len(cols) < 2: return None
    yy, xx = np.nonzero(q); x0, larg = min(cols), max(cols) - min(cols) + 1
    if larg < 3 or Q['corpo_'] == 'ave': return None
    # a curva: o meio mais baixo que as pontas é um sorriso, mais alto é um bico
    u = (xx - xx.min()) / max(1, np.ptp(xx)); meio_, e, d_ = (yy[(u > .3) & (u < .7)].mean() if ((u > .3) & (u < .7)).any() else yy.mean()), yy[u <= .2].mean(), yy[u >= .8].mean()
    pega = lambda v: int(round(v / 2 - .25))
    m0 = pega(meio_); alto = {x: m0 for x in range(x0, x0 + larg)}
    for lado, v in ((x0, e), (x0 + larg - 1, d_)): alto[lado] = m0 + (-1 if v - meio_ <= -.5 else 1 if v - meio_ >= .5 else 0)
    y0 = min(alto.values()); w, h = larg, max(alto.values()) - y0 + 1; rows = [''.join('d' if alto[x0 + i] == y0 + j else '.' for i in range(w)) for j in range(h)]
    # debaixo dela a pele fica limpa
    ruim = ndi.binary_dilation(c > 0, OITO) & Q['al']; fonte = Q['al'] & um & ~ruim; Lc = Q['cor'].astype(float) @ LUZ; volta = ndi.binary_dilation(ruim, OITO, iterations=2) & fonte
    if volta.sum() > 6: claro = np.median(Lc[volta]) - 12; fonte &= Lc > claro  # nem a rachadura nem a sombra ao lado viram remendo
    j = ndi.distance_transform_edt(~fonte, return_indices=True)[1]; Q['cor'][ruim] = Q['cor'][j[0], j[1]][ruim]
    tom = np.median(f[..., :3][q], 0) * .8; pele = np.median(Lc[volta]) if volta.sum() else 160; tom = tom * min(1, max(12, pele - 78) / max(1, tom @ LUZ)); return dict(boca=[round(x0 + w / 2, 1), round(y0 + h / 2, 1)], riso=[int(x0), int(y0), rows, '#%02x%02x%02x' % tuple(int(v) for v in tom)])
