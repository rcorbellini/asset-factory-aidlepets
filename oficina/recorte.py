"""recorte.py: tira o fundo liso de uma folha (com degradê e sombra) na grade da arte e devolve RGBA"""
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
from reduz import reduz
def liga(m, sementes):
    """a parte de m que se liga às sementes (4 vizinhos)"""
    lab, _ = ndi.label(m); ids = np.unique(lab[m & sementes]); return np.isin(lab, ids[ids > 0])
def pedacos(m):
    """os pedaços ligados, do maior para o menor"""
    lab, n = ndi.label(m); c = np.bincount(lab.ravel()); return [lab == i for i in sorted(range(1, n + 1), key=lambda i: -c[i])]
def fundo(rgb):
    """a cor do fundo em cada ponto: um polinômio de 2º grau nos pixels que parecem o fundo"""
    a = rgb.astype(float); H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; y, x = yy / H - .5, xx / W - .5
    B = np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], -1)
    borda = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)]); m0 = np.median(borda, 0)
    ok = np.abs(a - m0).max(2) < 34
    for lim in (16, 9):
        c = np.linalg.lstsq(B[ok], a[ok], rcond=None)[0]; f = B @ c; ok = np.abs(a - f).max(2) < lim
    return f
def recorta(rgb, sombra=(.6, .97), buraco=30):
    """True onde é desenho"""
    f = fundo(rgb); r = rgb.astype(float) / f; m, s = r.mean(2), r.max(2) - r.min(2)
    liso = (np.abs(r - 1).max(2) < .055); som = (m > sombra[0]) & (m < 1.08) & (s < .15)
    borda = np.zeros(liso.shape, bool); borda[0] = borda[-1] = True; borda[:, 0] = borda[:, -1] = True
    fora = liga(liso | som, borda)
    lab, n = ndi.label(liso & ~fora); c = np.bincount(lab.ravel(), minlength=n + 1); c[0] = 0
    fora |= liga(liso | (np.abs(r - 1).max(2) < .09), np.isin(lab, np.nonzero(c >= buraco)[0]))
    d = ~fora; lab, n = ndi.label(d); c = np.bincount(lab.ravel(), minlength=n + 1); c[0] = 0  # tira os pontos soltos
    return d & np.isin(lab, np.nonzero(c >= 6)[0])
def folha(path, W, H, **k):
    a = np.array(reduz(Image.open(path), W, H)); return np.dstack([a, recorta(a, **k).astype('uint8') * 255])
