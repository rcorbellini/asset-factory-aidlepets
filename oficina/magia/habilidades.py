"""as peças grandes das habilidades: docs/cenas/magias/habilidades.png, em prateleiras, com o canto de cada quadro a partir da âncora
(o meio, ou o pé no meio de baixo) na receita."""
import sys; sys.path.insert(0, 'magia')
from corta import *
import json
from pathlib import Path
SAI = Path.home() / 'aidlepets-bichinhos/docs/cenas/magias'; CACHE = {}
VERDE = ['#0f3a30', '#1f7a60', '#3fb890', '#8eeac4', '#eafff4']
def folha(arq, n, corte):
    if (arq, n, corte) not in CACHE:
        a = np.asarray(Image.open(arq).convert('RGB')).astype(int); m, d = mascara(a, corte, True); bg = fundo_liso(a); r = a / np.maximum(1, bg); f = r.mean(2); m &= ~((np.abs(r - f[..., None]).max(2) < .09) & (f > .3) & (f < .97) & (np.abs(a - bg).max(2) < 90) & (d < 90))  # a sombra no chão é o fundo mais escuro
        m = ndi.binary_opening(m, OITO) | (m & (d > 90)); lab, q = ndi.label(m, OITO); t = np.bincount(lab.ravel(), minlength=q + 1); t[0] = 0; m &= np.isin(lab, np.nonzero(t >= 20)[0]); CACHE[arq, n, corte] = (a, separa(m, n)[0])
    return CACHE[arq, n, corte]
def ache(e):
    lo, hi = (int(e.get('corte', 30)),) * 2; a, ms = folha(e['arq'], e['n'], lo); return a, ms
def sem_racha(a, m):
    """a mesma casca antes de rachar: o risco branco some na cor da escama ao lado"""
    c = a.astype(float); claro = (c.min(2) > 150) & (c.max(2) - c.min(2) < 95) & m; claro = ndi.binary_dilation(claro, OITO, iterations=3) & m; dd = ndi.distance_transform_edt(claro | ~m, return_indices=True)[1]; out = a.copy(); out[claro] = a[dd[0], dd[1]][claro]
    b = np.stack([ndi.median_filter(out[..., i], 9) for i in range(3)], -1); out[claro] = b[claro]; return out
def vidro(q, beira=5, fundo=.34):
    """a casca é de âmbar: inteira na beira e translúcida no meio, em degraus, para se ver quem está dentro"""
    al = q[..., 3] > 0; d = ndi.distance_transform_edt(np.pad(al, 1))[1:-1, 1:-1]; k = np.clip((d - beira) / (d.max() - beira + 1e-6), 0, 1); nivel = np.select([k <= 0, k < .18, k < .4], [1., .8, .58], fundo); lum = (q[..., :3] @ np.array([.3, .59, .11])); risca = (q[..., :3].min(2) > 175); nivel = np.where(risca, np.maximum(nivel, .9), nivel); q = q.copy(); q[..., 3] = np.where(al, np.round(255 * nivel), 0).astype('uint8'); return q
def tinge(q, rampa):
    c = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in rampa], float); al = q[..., 3] > 0; y = (q[..., :3] @ np.array([.3, .59, .11])); a, b = np.quantile(y[al], [.02, .98]); t = np.clip((y - a) / max(1, b - a), 0, 1) * (len(c) - 1); i = np.minimum(len(c) - 2, t.astype(int)); f = (t - i)[..., None]; q = q.copy(); q[..., :3] = np.where(al[..., None], c[i] * (1 - f) + c[i + 1] * f, 0).astype('uint8'); return q
def quadro(a, m, kx, ky, ancora, vira=False, centro=None):
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; w, h = max(1, round((x1 - x0) / kx)), max(1, round((y1 - y0) / ky)); dd = ndi.distance_transform_edt(~m, return_indices=True)[1]; c = a[dd[0], dd[1]].astype('uint8')[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    im = Image.fromarray(c); g = 4 if min(kx, ky) >= 4 else 1; cor = encolhe(im.resize((round(w * max(kx, ky)), round(h * max(kx, ky))), Image.NEAREST) if kx != ky else im, w, h); al = np.asarray(Image.fromarray(mm.astype('uint8') * 255).resize((w, h), Image.BOX)) / 255 > .45; q = np.dstack([cor, al.astype('uint8') * 255])
    if vira: q = q[::-1]
    cx, cy = centro or (.5, .5); ax, ay = (cx * w, h) if ancora == 'pe' else (cx * w, (1 - cy if vira else cy) * h); return q, [-round(ax), -round(ay)]
E = json.load(open('magia/habilidades.json')); P = []
for nome, e in E.items():
    a, ms = ache(e); base = e.get('base'); qs = []
    for j, i in enumerate(e['quadros']):
        if isinstance(i, dict):  # um quadro de outra folha ou de outro tamanho: {"arq", "n", "i", "px", "tira": [x0, y0, x1, y1] em frações do quadro}
            o = {**e, 'base': None, **i}; a, ms = ache(o); m = ms[o['i']].copy(); ys, xs = np.nonzero(m)
            for t in o.get('tira', []): X0, Y0, W0, H0 = xs.min(), ys.min(), np.ptp(xs) + 1, np.ptp(ys) + 1; m[round(Y0 + t[1] * H0):round(Y0 + t[3] * H0), round(X0 + t[0] * W0):round(X0 + t[2] * W0)] = False
            ys, xs = np.nonzero(m); k = ((np.ptp(ys) if o.get('alto') else np.ptp(xs)) + 1) / o['px']; qs.append(quadro(a, m, k, k * o.get('chato', 1), o.get('ancora', 'meio'), bool(o.get('vira')), o.get('centro'))); continue
        liso = isinstance(i, str); i = int(i); m = ms[i]; ys, xs = np.nonzero(m); lado = (np.ptp(ys) if e.get('alto') else np.ptp(xs)) + 1
        if base is not None: ys, xs = np.nonzero(ms[base]); lado = np.ptp(xs) + 1
        k = lado / e['px']; q, at = quadro(sem_racha(a, m) if liso else a, m, k, k * e.get('chato', 1), e.get('ancora', 'meio'), bool(e.get('vira')), e.get('centro')); qs.append((q, at))
    if e.get('verde'): qs = [(tinge(q, VERDE), at) for q, at in qs]
    paleta([q for q, _ in qs], 32, 6)
    if e.get('vidro'): qs = [(vidro(q) if j < e['vidro'] else q, at) for j, (q, at) in enumerate(qs)]
    P += [(nome, j, q, at) for j, (q, at) in enumerate(qs)]; print(nome, [q.shape[1::-1] for q, _ in qs], flush=True)
P.sort(key=lambda p: -p[2].shape[0]); W = 512; x = y = alto = 0; R = {}; pos = []
for nome, j, q, at in P:
    h, w = q.shape[:2]
    if x + w > W: x = 0; y += alto + 1; alto = 0
    R.setdefault(nome, {})[j] = [x, y, w, h, *at]; pos.append((x, y)); x += w + 1; alto = max(alto, h)
im = Image.new('RGBA', (W, y + alto))
for (nome, j, q, at), p in zip(P, pos): im.paste(Image.fromarray(q), p)
im.save(SAI / 'habilidades.png', optimize=True); f = SAI / 'receita.json'; J = json.loads(f.read_text()); J['habilidades'] = {n: [v[j] for j in sorted(v)] for n, v in sorted(R.items())}; f.write_text(json.dumps(J, ensure_ascii=False, indent=1) + '\n'); print(im.size)
