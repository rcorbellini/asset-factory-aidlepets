"""das folhas escolhidas para docs/cenas/magias/: uma folha por elemento, com uma linha por segundo elemento e quatro quadros, em três tamanhos.
uso: exporta.py [elemento ...]   lê magia/escolhas.json: {"brasa": {"": ["arq:quadro", ×4], "mare": [...]}}"""
import sys, os; sys.path.insert(0, 'magia')
from corta import *
import json
from pathlib import Path
SAI = Path.home() / 'aidlepets-bichinhos/docs/cenas/magias'; SAI.mkdir(parents=True, exist_ok=True)
ORDEM = ['', 'brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha']; JEITO = dict(brasa='chama', mare='onda', folha='cipo', raio='raio', sombra='olho', rocha='laje', neutro='estrela')
CEL = {'raio': (112, 176)}; TAM = (('', 1), ('-m', .8), ('-p', .65)); CACHE = {}
def folha(arq, corte, luz):
    if (arq, corte, luz) not in CACHE: a = np.asarray(Image.open(arq).convert('RGB')).astype(int); m, d = mascara(a, corte, luz); CACHE[arq, corte, luz] = (a.astype('uint8'), *separa(m))
    return CACHE[arq, corte, luz]
def quadro(item, cel, z, pe_y):
    """item: arq:quadro[:opções]; opções em `chave=valor` com vírgula: corte, luz, dx, dy, tira=x0/y0/x1/y1"""
    arq, i, *ops = item.split(':'); i = int(i); op = dict(o.split('=') for o in ops[0].split(',')) if ops else {}; a, ms, cs = folha(arq, int(op.get('corte', 30)), op.get('luz', '1') == '1'); m = ms[i].copy()
    for t in [v for k, v in op.items() if k.startswith('tira')]: x0, y0, x1, y1 = map(int, t.split('/')); m[y0:y1, x0:x1] = False
    if op.get('prato') == '1':  # a mancha de chão que a pintura põe embaixo: bege, lisa e larga
        c = a.astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]; ys = np.nonzero(m)[0]; bege = m & (r >= 145) & (r - b >= 34) & (r - b <= 125) & (r - g >= 11) & (r - g <= 62) & (g > b); bege[:int(np.percentile(ys, 99.6)) - 110] = False
        lab, n = ndi.label(ndi.binary_closing(bege, OITO), OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; chato = np.isin(lab, np.nonzero(t >= 260)[0]); m &= ~ndi.binary_dilation(chato & m, OITO, iterations=1) | (m & (r < 100)); m = ndi.binary_opening(m, OITO) | (m & (r < 110))
        lab, n = ndi.label(m, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; m &= np.isin(lab, np.nonzero(t >= 40)[0])
    if op.get('cheio') == '1': m = ndi.binary_fill_holes(ndi.binary_closing(m, OITO, iterations=2)) & (m | ndi.binary_fill_holes(m) | ndi.binary_closing(m, OITO, iterations=2))
    cx, cy = pe(m); cx += float(op.get('dx', 0)); cy += float(op.get('dy', 0)); return reduz(a, m, 4 / z, cx, cy, cel)
def ponta(q, n, lado=None):
    """o raio nasce fino no alto: a pintura vinha do céu e acabava num corte reto, que aparecia quando ele caía no meio da cena"""
    q = q.copy(); al = q[..., 3] > 0; y0 = int(np.nonzero(al.any(1))[0][0]); antes = None
    for j in range(n):
        xs = np.nonzero(al[y0 + j])[0]; runs = np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1); r = (max(runs, key=len) if lado is None else runs[lado]) if antes is None else min(runs, key=lambda v: abs((v[0] + v[-1]) / 2 - antes)); L, R = int(r[0]), int(r[-1]); antes = (L + R) / 2
        novo = max(1, round((R - L + 1) * ((j + 1) / n) ** .85)); l = int(round(antes - (novo - 1) / 2)); d = l + novo - 1; be, bd = q[y0 + j, L].copy(), q[y0 + j, R].copy(); q[y0 + j, L:l] = 0; q[y0 + j, d + 1:R + 1] = 0
        if novo < R - L + 1: q[y0 + j, l] = be; q[y0 + j, d] = bd
    return q
def exporta(el, E, cores=44):
    W, H = CEL.get(el, (112, 128)); linhas = [k for k in ORDEM if k in E]
    for tail, z in TAM:
        w, h = round(W * z / 2) * 2, round(H * z / 2) * 2; t = Image.new('RGBA', (w * 4, h * len(linhas)))
        for j, k in enumerate(linhas):
            qs = [quadro(it, (w, h), z, h - 6) for it in E[k]]; paleta(qs, cores, 6)
            if el == 'raio': qs[1] = ponta(qs[1], round(34 * z))
            for i, q in enumerate(qs): t.paste(Image.fromarray(q), (i * w, j * h))
        t.save(SAI / f'poder-{el}{tail}.png', optimize=True)
    return {'jeito': JEITO[el], 'linhas': linhas, 'celulas': {tail: [round(W * z / 2) * 2, round(H * z / 2) * 2] for tail, z in TAM}}
if __name__ == '__main__':
    E = json.load(open('magia/escolhas.json')); f = SAI / 'receita.json'; R = json.loads(f.read_text()) if f.exists() else {}; P = R.setdefault('poderes', {})
    for el in sys.argv[1:] or E: P[el] = exporta(el, E[el]); print(el, P[el]['linhas'], flush=True)
    f.write_text(json.dumps(R, ensure_ascii=False, indent=1) + '\n')
