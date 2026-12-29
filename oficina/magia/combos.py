"""os combos: cada um é uma folha 2×2 (nasce, cheia, a cheia do outro jeito e o fim) e vira uma tira de quatro células em três tamanhos.
uso: combos.py [chave…]. As escolhas ficam em combos.json: {"a+b": {"q": ["arq:quadro[:ops]", …4], "jeito": …}}; ops: corte=45, dx=, dy=, luz=0, tira=x0/y0/x1/y1"""
import sys; sys.path.insert(0, 'magia')
from corta import *
import json
from pathlib import Path
SAI = Path.home() / 'aidlepets-bichinhos/docs/cenas/magias'; TAM = {'': 4.0, '-m': 5.0, '-p': 6.4}; CEL = (160, 152); CACHE = {}
def folha(arq, corte, luz, n=4):
    if (arq, corte, luz) not in CACHE:
        a = np.asarray(Image.open(arq).convert('RGB')).astype(int); m, d = mascara(a, corte, luz); bg = fundo_liso(a); r = a / np.maximum(1, bg); f = r.mean(2)
        m &= ~((np.abs(r - f[..., None]).max(2) < .075) & (f > .45) & (f < .97) & (np.abs(a - bg).max(2) < 80))  # a sombra no chão é o fundo mais escuro
        m = ndi.binary_opening(m, OITO) | (m & (d > 90)); lab, q = ndi.label(m, OITO); t = np.bincount(lab.ravel(), minlength=q + 1); t[0] = 0; m &= np.isin(lab, np.nonzero(t >= 24)[0])
        H, W = m.shape; lin = m.sum(1); meio = int(H * .38) + int(np.argmin(ndi.uniform_filter1d(lin.astype(float), 9)[int(H * .38):int(H * .62)])); lab, k = ndi.label(ndi.binary_dilation(m, iterations=3)); com = ndi.center_of_mass(m, lab, range(1, k + 1)); qs = [np.zeros_like(m) for _ in range(4)]
        cols = []
        for lado in (slice(0, meio), slice(meio, H)):
            c = m[lado].sum(0); cols.append(int(W * .4) + int(np.argmin(ndi.uniform_filter1d(c.astype(float), 9)[int(W * .4):int(W * .6)])))
        for i, (cy, cx) in enumerate(com):
            b = 0 if cy < meio else 1; qs[b * 2 + (0 if cx < cols[b] else 1)] |= m & (lab == i + 1)
        CACHE[arq, corte, luz] = (a, qs)
    return CACHE[arq, corte, luz]
def soma(partes):
    """dois quadros da mesma pintura num só: [arq, quadro, ops, dx, vira]; a folha é a de quatro numa linha (o poder)"""
    from importlib.util import spec_from_file_location, module_from_spec
    if 'exp' not in CACHE: sp = spec_from_file_location('magia_exporta', 'magia/exporta.py'); CACHE['exp'] = module_from_spec(sp); sp.loader.exec_module(CACHE['exp'])
    exporta = CACHE['exp']
    C = np.zeros((900, 1100, 3), 'uint8'); M = np.zeros((900, 1100), bool)
    for arq, i, ops, dx, vira in partes:
        op = dict(o.split('=') for o in ops.split(',')) if ops else {}; a, ms, cs = exporta.folha(arq, int(op.get('corte', 30)), op.get('luz', '1') == '1'); m = ms[i].copy(); cx, cy = pe(m); a2 = a
        if vira: a2, m, cx = a[:, ::-1], m[:, ::-1], a.shape[1] - 1 - cx
        ys, xs = np.nonzero(m); X, Y = xs + round(550 + dx - cx), ys + round(860 - cy); ok = (X >= 0) & (X < 1100) & (Y >= 0) & (Y < 900); novo = a2[ys[ok], xs[ok]]; ja = M[Y[ok], X[ok]]; claro = novo.astype(int).sum(1) >= C[Y[ok], X[ok]].astype(int).sum(1)
        q = ~ja | claro; C[Y[ok][q], X[ok][q]] = novo[q]; M[Y[ok], X[ok]] = True  # onde os dois se cruzam, fica o mais claro
    return C, M, 550., 860.
def prato(a, m):
    """a mancha de chão bege que a pintura põe embaixo (a mesma conta do `exporta`)"""
    c = a.astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]; ys = np.nonzero(m)[0]; bege = m & (r >= 105) & (r - b >= 24) & (r - b <= 125) & (r - g >= 9) & (r - g <= 62) & (g > b); bege[:int(np.percentile(ys, 99.6)) - 110] = False
    lab, n = ndi.label(ndi.binary_closing(bege, OITO), OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; m = m & ~ndi.binary_dilation(np.isin(lab, np.nonzero(t >= 260)[0]) & m, OITO); m = ndi.binary_opening(m, OITO); lab, n = ndi.label(m, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; return m & np.isin(lab, np.nonzero(t >= 40)[0])
def quadro(item):
    if isinstance(item, dict): return soma(item['soma'])
    arq, i, *ops = item.split(':'); op = dict(o.split('=') for o in ops[0].split(',')) if ops else {}; a, qs = folha(arq, int(op.get('corte', 34)), op.get('luz', '1') == '1'); m = qs[int(i)].copy()
    if 'tira' in op:
        x0, y0, x1, y1 = map(float, op['tira'].split('/')); H, W = m.shape; m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = False
    if op.get('prato') == '1': m = prato(a, m)
    if op.get('cheio') == '1': m = ndi.binary_fill_holes(m)
    ys, xs = np.nonzero(m); f = ys > np.percentile(ys, 99.6) - (np.ptp(ys)) * .25; cx = (np.percentile(xs[f], 2) + np.percentile(xs[f], 98)) / 2; return a.astype('uint8'), m, cx + float(op.get('dx', 0)), np.percentile(ys, 99.6) + float(op.get('dy', 0))
def afina(chave, qs, z):
    """os dois troncos do raio+raio nascem finos no alto, como no poder"""
    if chave != 'raio+raio': return qs
    for i in (1, 2): qs[i] = CACHE['exp'].ponta(CACHE['exp'].ponta(qs[i], round(30 * z), 0), round(30 * z), -1)
    return qs
if __name__ == '__main__':
    E = json.load(open('magia/combos.json')); f = SAI / 'receita.json'; J = json.loads(f.read_text()); R = J.setdefault('combos', {})
    for chave in sys.argv[1:] or list(E):
        e = E[chave]; nome = 'combo-' + chave.replace('+', '-'); base = [quadro(q) for q in e['q']]; R[chave] = {'folha': nome, 'jeito': e['jeito'], 'celulas': {}}
        for cauda, k in TAM.items():
            z = 4 / k; w, h = [2 * round(v * z / 2) for v in e.get('cel', CEL)]; qs = [reduz(a, m, k, cx, cy, (w, h)) for a, m, cx, cy in base]; paleta(qs, 48, 6); qs = afina(chave, qs, z); tira(qs).save(SAI / f'{nome}{cauda}.png', optimize=True); R[chave]['celulas'][cauda] = [w, h]
        print(chave, [int((q[..., 3] > 0).any(0).sum()) for q in qs], flush=True)
    J['combos'] = dict(sorted(R.items())); f.write_text(json.dumps(J, ensure_ascii=False, indent=1) + '\n')
