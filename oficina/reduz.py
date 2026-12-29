"""Reduz uma pintura para 376 x 600: a mediana 3x3 do meio de cada célula e a paleta de `n` cores, com cores reservadas ao que mais erra."""
import sys
import numpy as np
from PIL import Image
def pal(im, n): return np.array(im.quantize(n, method=Image.Quantize.MEDIANCUT).getpalette()[:n*3]).reshape(-1, 3).astype(int)
def perto(x, p):
    from scipy.spatial import cKDTree
    e, r = cKDTree(p).query(x.reshape(-1, 3)); return r, e
def reduz(a, W=376, H=600, k1=170, k2=70):
    x = np.array(a.convert('RGB')); h, w = x.shape[:2]
    ys = ((np.arange(H) + .5) * h / H).astype(int); xs = ((np.arange(W) + .5) * w / W).astype(int)
    st = np.stack([x[np.clip(ys + dy, 0, h-1)][:, np.clip(xs + dx, 0, w-1)] for dy in (-1, 0, 1) for dx in (-1, 0, 1)]).astype(int)
    k = np.argsort(st.sum(3), 0)[4]; med = np.take_along_axis(st, k[None, ..., None], 0)[0].astype('uint8')
    p = pal(Image.fromarray(med), k1); r, e = perto(med, p)
    if k2:
        n = min(4200, len(e)) // 70 * 70; far = med.reshape(-1, 3)[np.argsort(-e)[:n]].reshape(n // 70, 70, 3)
        p = np.vstack([p, pal(Image.fromarray(far), k2)]); r, e = perto(med, p)
    return Image.fromarray(p[r].reshape(med.shape).astype('uint8'))
if __name__ == '__main__': reduz(Image.open(sys.argv[1])).save(sys.argv[2])
