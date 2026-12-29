"""pisca2.py [--corrige]: o quanto cada pose foge da cor da parada, só onde as duas têm a mesma matéria; com --corrige, puxa a pose para a cor da parada, dentro da paleta da folha"""
import json, os, sys, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__)); R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); rec = json.load(open(R + '/receita.json'))['bichos']; N = 'a e b c d r fa fe fb fc fd x'.split()
M = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]])
def lab(rgb): c = np.asarray(rgb, float) / 255.; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92); x = c @ M.T / np.array([.9505, 1, 1.089]); g = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116); return np.stack([116 * g[..., 1] - 16, 500 * (g[..., 0] - g[..., 1]), 200 * (g[..., 1] - g[..., 2])], -1)
def desvio(A, B):  # cada pixel de B procura o vizinho de A mais perto em cor: a mediana da diferença é o desvio
    a = lab(A); b = lab(B); d, i = cKDTree(a).query(b, k=24); m = (d[:, -1] < 16) & (b[:, 0] > 12); return np.median(a[i[m]].mean(1) - b[m], 0), m.mean()
def cheias(C, n, ref):  # o que as duas têm no mesmo lugar, com cor parecida
    a, b = C[ref], C[n]; m = (a[..., 3] > 0) & (b[..., 3] > 0); la, lb = lab(a[..., :3]), lab(b[..., :3]); d = np.linalg.norm(la - lb, axis=-1); m &= (d < 22) & (la[..., 0] > 12) & (lb[..., 0] > 12); return np.median((la - lb)[m], 0), int(m.sum())
if __name__ == '__main__':
    for k in ([x for x in sys.argv[1:] if x[0] != '-'] or rec):
        r = rec[k]; w, h = r['celula']; im = np.array(Image.open(f'{R}/{k}.png').convert('RGBA')); C = {n: im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w] for i, n in enumerate(N)}; o = []
        for n in ('e', 'b', 'c', 'd', 'fe', 'fb', 'fc', 'fd'):
            v, q = cheias(C, n, 'fa' if n[0] == 'f' else 'a'); o.append('%s %4.1f(%+.0f %+.0f %+.0f)' % (n, np.linalg.norm(v), *v))
        print('%-13s' % k, len(np.unique(im[im[..., 3] > 0][:, :3], axis=0)), ' '.join(o))
