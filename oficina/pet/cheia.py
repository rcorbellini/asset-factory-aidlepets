"""A pintura inteira do bichinho, para onde ele aparece grande (29/12/2026, o dono: "se o desenho original já sai em qualidade alta, por que não usa
ele na ficha?"). Sai a pintura de verdade, no tamanho dela, com o mesmo quadro e os mesmos ossos da cena, `Z` pixels por pixel de lá."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from nitido import tira_olhos
Z = 8


def cheia(Q):
    """→ (a pintura sem os olhos em cima e os olhos embaixo, RGBA; o osso de cada pixel, L: o osso + 1)"""
    im, m, c, per, olhos = Q['inteiro']; a = np.asarray(im); H, W, k = Q['H'], Q['W'], Q['k']; lim = tira_olhos(a, m, olhos)
    lab, n = ndi.label(m, np.ones((3, 3), bool)); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; m = m & (t >= max(90, k * k * 1.5))[lab]  # o cisco solto sai
    dentro = ndi.binary_erosion(m, iterations=1); j = ndi.distance_transform_edt(~ndi.binary_erosion(m, iterations=2), return_indices=True)[1]  # a franja do fundo não entra na beira
    al = np.clip(ndi.gaussian_filter(dentro.astype(float), .9) * 1.6 - .3, 0, 1); cor = lambda q: q[j[0], j[1]].astype(float)
    Y, X = np.indices(m.shape); eo = np.zeros(m.shape); mudou = np.abs(a.astype(int) - lim.astype(int)).max(-1) > 4  # tudo o que o apagador mexeu volta com o olho
    for x, y, w, h in olhos: d = np.sqrt(((X - x) / (w / 2 + 7)) ** 2 + ((Y - y) / (h / 2 + 7)) ** 2); eo = np.maximum(eo, ((d < 1.06) | (mudou & (d < 1.7))).astype(float))
    eo = np.clip(ndi.gaussian_filter(ndi.binary_dilation(eo > 0, iterations=3).astype(float), 1.2), 0, 1) if len(olhos) else eo
    def leva(rgb, alfa):  # para o quadro da cena, em Z por pixel, com a cor multiplicada pela opacidade no caminho
        q = np.dstack([rgb * alfa[..., None], alfa * 255]); v = (np.arange(H * Z) + .5) / Z * k + Q['y0'] - .5; u = (np.arange(W * Z) + .5) / Z * k + Q['x0'] - .5
        g = np.stack([ndi.map_coordinates(q[..., i], np.meshgrid(v, u, indexing='ij'), order=1, cval=0) for i in range(4)], -1); t = g[..., 3:] / 255
        return np.dstack([np.where(t > .004, g[..., :3] / np.maximum(t, .004), 0), g[..., 3]]).round().clip(0, 255).astype('uint8')
    pele, olho = leva(cor(lim), al), leva(cor(a), al * eo)
    ys = np.clip(((np.arange(H * Z) + .5) / Z * k + Q['y0']).astype(int), 0, m.shape[0] - 1); xs = np.clip(((np.arange(W * Z) + .5) / Z * k + Q['x0']).astype(int), 0, m.shape[1] - 1)
    part, perna = c[np.ix_(ys, xs)], per[np.ix_(ys, xs)]; P, ps, ce = Q['P'], Q['pernas'], Q['al']; g = lambda q: q.repeat(Z, 0).repeat(Z, 1); viva = pele[..., 3] > 0
    perto = lambda q: ndi.distance_transform_edt(~g(q), return_distances=True, return_indices=True); um = g(Q['um']); d, i = perto(ce); osso = um[i[0], i[1]]
    for p in np.unique(part[viva]):
        for r in (np.unique(perna[viva & (part == p)]) if (part == p).any() else [0]):
            q = ce & (P == p) & ((ps == r) if r else True)
            if p and q.sum() > 1: d, i = perto(q); onde = viva & (part == p) & ((perna == r) if r else True) & (d < Z * 2.5); osso = np.where(onde, um[i[0], i[1]], osso)
    return Image.fromarray(np.concatenate([pele, olho])), Image.fromarray(((osso + 1) * viva).astype('uint8'))
