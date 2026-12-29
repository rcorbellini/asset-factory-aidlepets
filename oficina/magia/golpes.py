"""o golpe de todo dia e o acerto: docs/cenas/magias/golpes.png, uma linha por elemento em células de 48 × 48, com o meio da peça no
meio da célula: a cabeça do golpe (2 quadros) e a do crítico (2), o acerto (4 quadros) e o do crítico (4)."""
import sys; sys.path.insert(0, 'magia')
from corta import *
import json
from pathlib import Path
SAI = Path.home() / 'aidlepets-bichinhos/docs/cenas/magias'; C = 48; CACHE = {}
E = json.load(open('magia/golpes.json'))
def folha(arq, corte):
    if (arq, corte) not in CACHE: a = np.asarray(Image.open(arq).convert('RGB')).astype(int); m, d = mascara(a, corte, True); CACHE[arq, corte] = (a, separa(m)[0])
    return CACHE[arq, corte]
def recorte(it):
    arq, i, *ops = it.split(':'); op = dict(o.split('=') for o in ops[0].split(',')) if ops else {}; a, ms = folha(arq, int(op.get('corte', 30))); m = ms[int(i)].copy()
    if op.get('so') == '1': lab, n = ndi.label(m, OITO); t = np.bincount(lab.ravel()); t[0] = 0; m = lab == t.argmax()
    return a, m, op
def larg(m): ys, xs = np.nonzero(m); return max(np.ptp(xs), np.ptp(ys)) + 1
def poe(a, m, k, cel=C):
    ys, xs = np.nonzero(m); cx, cy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2; return reduz(a.astype('uint8'), m, k, cx, cy + (cel / 2 - 6) * k, (cel, cel), .45)
linhas = {}; T = Image.new('RGBA', (C * 12, C * len(E)))
for j, (el, e) in enumerate(E.items()):
    qs = []
    if e.get('tiro'):
        for alvo in e['px'][:2]:
            for it in e['tiro']: a, m, op = recorte(it); qs.append(poe(a, m, larg(m) / alvo))
    else: qs += [np.zeros((C, C, 4), 'uint8')] * 4
    base = larg(recorte(e['acerto'][1])[1])
    for alvo in e['px'][2:]:
        for it in e['acerto']: a, m, op = recorte(it); qs.append(poe(a, m, base / alvo / float(op.get('z', 1))))
    paleta(qs, 40, 6)
    for i, q in enumerate(qs): T.paste(Image.fromarray(q), (i * C, j * C))
    print(el, flush=True)
T.save(SAI / 'golpes.png', optimize=True); f = SAI / 'receita.json'; R = json.loads(f.read_text()); R['golpes'] = {'celula': C, 'linhas': list(E), 'sem_tiro': [k for k, e in E.items() if not e.get('tiro')]}; f.write_text(json.dumps(R, ensure_ascii=False, indent=1) + '\n')
