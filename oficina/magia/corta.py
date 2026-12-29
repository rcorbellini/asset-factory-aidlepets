"""da folha pintada (quatro quadros numa linha) para a grade do jogo: tira o fundo e a luz borrada, separa os quadros, acha o pé e reduz.
uso no código: quadros(arq, k=4, cel=(96,128)) -> [RGBA], com o pé no meio de baixo da célula"""
import sys, os, warnings; warnings.filterwarnings('ignore'); sys.path[:0] = [os.path.expanduser('~/gerador-cenarios/' + p) for p in ('mon', '')]; os.chdir(os.path.expanduser('~/gerador-cenarios'))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from mon.corta import paleta, encolhe
OITO = np.ones((3, 3))
def fundo_liso(a):
    """o fundo em cada coluna e linha: a pintura às vezes escurece devagar para os lados"""
    h, w = a.shape[:2]; m = np.zeros((h, w), bool); b = 10; m[:b] = m[-b:] = True; m[:, :b] = m[:, -b:] = True; base = np.median(a[m], 0); q = np.abs(a - base).max(2) < 26; ys, xs = np.nonzero(q); s = np.random.default_rng(1).choice(len(ys), min(len(ys), 20000), replace=False); Y, X = ys[s] / h, xs[s] / w
    A = np.stack([np.ones_like(X), X, Y, X * Y, X * X, Y * Y], 1); c = np.linalg.lstsq(A, a[ys[s], xs[s]], rcond=None)[0]; yy, xx = np.mgrid[0:h, 0:w]; yy = yy / h; xx = xx / w
    return (np.stack([np.ones_like(xx), xx, yy, xx * yy, xx * xx, yy * yy], -1) @ c)
def mascara(a, corte=30, luz=True):
    """o que não é fundo. `luz`: a luz borrada em volta (que a pintura mistura no fundo aos poucos) sai: fica o que tem borda dura ou foge muito do fundo"""
    bg = fundo_liso(a); d = np.abs(a - bg).max(2); m = d > corte
    if luz:  # a luz é lisa: cresce devagar a partir do fundo. Sai o que se alcança do fundo por passos pequenos
        g = np.maximum(np.abs(np.diff(a, axis=0, prepend=a[:1])).max(2), np.abs(np.diff(a, axis=1, prepend=a[:, :1])).max(2)); g = np.maximum(g, np.maximum(np.roll(g, -1, 0), np.roll(g, -1, 1)))
        lisa = (g < 9) & (d < 120); lab, n = ndi.label((d <= corte) | lisa, OITO); fora = np.unique(lab[d <= corte * .6]); tira = np.isin(lab, fora[fora > 0]) & lisa & m; branco = (a.max(2) - a.min(2) < 34) & (a.min(2) > bg.min(2) + 14); m &= ~(tira & ~ndi.binary_dilation(ndi.binary_opening(branco & m, OITO, iterations=2), OITO, iterations=2))  # o vapor e a espuma são brancos e lisos: ficam
    m = ndi.binary_closing(m, OITO) | (m & (d > corte * 1.6)); lab, n = ndi.label(m, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; return m & np.isin(lab, np.nonzero(t >= 14)[0]), d
def separa(m, n=4):
    """cada pedaço vai para o quadro mais perto"""
    H, W = m.shape; col = m.sum(0).astype(float); cs = [W * (i + .5) / n for i in range(n)]
    for _ in range(12):
        x = np.arange(W); lab = np.abs(x[None] - np.array(cs)[:, None]).argmin(0); cs = [float((x[lab == i] * col[lab == i]).sum() / max(1, col[lab == i].sum())) if col[lab == i].sum() else cs[i] for i in range(n)]
    lab, k = ndi.label(ndi.binary_dilation(m, iterations=3)); com = ndi.center_of_mass(m, lab, range(1, k + 1)) if k else []; dono = {i + 1: int(np.abs(np.array(cs) - c[1]).argmin()) for i, c in enumerate(com)}
    return [m & np.isin(lab, [i for i, d in dono.items() if d == q]) for q in range(n)], cs
def pe(m):
    """o pé: a linha do chão (a mais baixa com corpo) e o meio do que encosta nela"""
    ys, xs = np.nonzero(m); base = np.percentile(ys, 99.6); f = ys > base - (base - ys.min()) * .16; return float(np.median(xs[f])) if f.any() else float(np.median(xs)), float(base)
def reduz(a, m, k, cx, cy, cel, cheio=.45):
    """na grade: a cor que foge da vizinhança pesa mais (`encolhe`), e a borda é a cobertura"""
    w, h = cel; W, H = round(w * k), round(h * k); x0, y0 = round(cx - W / 2), round(cy - (h - 6) * k); q = np.zeros((H, W, 3), 'uint8'); mm = np.zeros((H, W), bool)
    d = ndi.distance_transform_edt(~m, return_indices=True)[1]; c = a[d[0], d[1]]
    X0, X1, Y0, Y1 = max(0, x0), min(a.shape[1], x0 + W), max(0, y0), min(a.shape[0], y0 + H); q[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] = c[Y0:Y1, X0:X1]; mm[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] = m[Y0:Y1, X0:X1]
    cor = encolhe(Image.fromarray(q), w, h); al = np.asarray(Image.fromarray(mm.astype('uint8') * 255).resize((w, h), Image.BOX)) / 255 > cheio; lab, n = ndi.label(al, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; al &= np.isin(lab, np.nonzero(t >= 2)[0])
    return np.dstack([cor, al.astype('uint8') * 255])
def quadros(arq, k=4, cel=(96, 128), n=4, cores=40, corte=30, luz=True, meio=None):
    a = np.asarray(Image.open(arq).convert('RGB')).astype(int); m, d = mascara(a, corte, luz); ms, cs = separa(m, n); pes = [pe(x) if x.any() else (cs[i], a.shape[0] - 40) for i, x in enumerate(ms)]; base = float(np.median([p[1] for p in pes])); out = []
    for i, x in enumerate(ms):
        cx, cy = pes[i]; cx = cx if meio is None or meio[i] is None else meio[i]; out.append(reduz(a.astype('uint8'), x, k, cx, cy if abs(cy - base) < 60 else base, cel))
    paleta(out, cores, 6); return out
def tira(qs):
    h, w = qs[0].shape[:2]; t = Image.new('RGBA', (w * len(qs), h)); [t.paste(Image.fromarray(q), (i * w, 0)) for i, q in enumerate(qs)]; return t
if __name__ == '__main__':  # ver: corta.py SAIDA zoom arquivos...
    out, z, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; ts = [tira(quadros(f)) for f in fs]; fundos = ['#d8c49a', '#5f8a52', '#8a93a8']; S = Image.new('RGB', (ts[0].width * z, sum(t.height * z + 6 for t in ts))); y = 0
    for j, t in enumerate(ts):
        bg = Image.new('RGB', (t.width * z, t.height * z), fundos[j % 3]); q = t.resize(bg.size, 0); bg.paste(q, (0, 0), q); S.paste(bg, (0, y)); y += bg.height + 6
    S.save(out); print(S.size)
