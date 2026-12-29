"""das pinturas para docs/cenas/monstros/: uma folha por lugar (uma linha por espécie, cinco poses e a mesma coisa em tamanho gigante) e a receita. uso: exporta.py [lugares]"""
import json, os, sys; sys.path.insert(0, '.')
from pathlib import Path
import numpy as np
from PIL import Image
from mon.corta import monta, paleta
from mon.escolhas import BURACO, PRETA, fontes, T, ORDEM, TIRAS, ESCALAS
from mon.fichas import F
from mon.regioes import R
from mon.cores import regiao
from mon.jeitos import J
SAI = Path('/home/rcorbellini/aidlepets-bosque/docs/cenas/monstros'); SAI.mkdir(parents=True, exist_ok=True)
CEL, PE, G = (128, 88), (64, 74), 1.3; CELG, PEG = (168, 116), (84, 98)
NATIVO = {'bosque': 'folha', 'vulcao': 'brasa', 'praia': 'mare', 'pico': 'raio', 'gruta': 'sombra', 'pedreira': 'rocha', 'sapo': 'folha', 'vagalume': 'folha', 'pinguim': 'mare', 'yeti': 'mare', 'escaravelho': 'brasa', 'mumia': 'brasa', 'mumiazinha': 'brasa', 'harpia': 'raio', 'nuvenzinha': 'raio', 'sombraviva': 'sombra', 'devorador': 'sombra'}
CLARO = {'vulcao.morcego': 1.55, 'vulcao.tatu': 1.25, 'vulcao.besouro': 1.3}  # o corpo escuro que sumia no chão escuro do lugar dele
def acende(q, f):
    """o corpo escuro sobe de luz, puxando para o azul do ambiente; o contorno e o que brilha ficam"""
    m = q[..., 3] > 0; c = q[m][:, :3].astype(float); L = c @ [.3, .59, .11]; s = (c.max(1) - c.min(1)) / np.maximum(1, c.max(1)); k = (L > 30) & (L < 150) & (s < .5); c[k] = np.minimum(255, c[k] * f + [2, 3, 9]); q[m, :3] = c.round().astype('uint8')
def cola(folha, q, dx, dy, x, y, cel, k, p):
    h, w = q.shape[:2]; assert -dx <= x and 0 <= y + dy and x + dx + w <= cel[0] and y + dy + h <= cel[1], (k, p, w, h, dx, dy); return folha.alpha_composite
def uma(lugar, ks, receita):
    n = Image.new('RGBA', (CEL[0] * 5, CEL[1] * len(ks))); g = Image.new('RGBA', (CELG[0] * 5, CELG[1] * len(ks)))
    for j, k in enumerate(ks):
        fs = fontes(k); fs = {p: v for p, v in fs.items() if os.path.exists(v)}; voa = F[k][3] in ('voa', 'flutua'); al = T[k]; kw = dict(escalas=ESCALAS.get(k), tiras=TIRAS.get(k), buraco=BURACO.get(k, 70), preta=k in PRETA)
        r = monta(fs, al, voa, **kw); rg = monta(fs, (al[0], round(al[1] * G)), voa, **kw)
        pal = paleta([v[0] for v in r.values()]); todos = [v[0] for v in rg.values()]
        for q in todos:  # o gigante na mesma paleta
            m = q[..., 3] > 0; x = q[m][:, :3].astype(int); q[m, :3] = pal[((x[:, None] - pal[None].astype(int)) ** 2 @ np.array([.3, .59, .11])).argmin(1)]
        if k in CLARO:
            for q in [v[0] for v in r.values()] + todos: acende(q, CLARO[k])
            pal = np.unique(np.concatenate([v[0][v[0][..., 3] > 0][:, :3] for v in r.values()]), axis=0)
        for i, p in enumerate('abcde'):
            for folha, rr, cel, pe in ((n, r, CEL, PE), (g, rg, CELG, PEG)):
                q, dx, dy, _ = rr.get(p, rr['a']); cola(folha, q, dx, dy, pe[0], pe[1], cel, k, p)(Image.fromarray(q), (i * cel[0] + pe[0] + dx, j * cel[1] + pe[1] + dy))
        reg = regiao(pal, R[k]['cor']) if k in R else []; falta = [p for p in 'bcde' if p not in fs]
        receita['bichos'][k] = {'el': NATIVO.get(k.split('.')[0]), 'anda': F[k][3], 'golpe': F[k][4], **J.get(k, {}), 'cor': ['%02x%02x%02x' % c for c in reg]} | {x: R[k][x] for x in ('tinge', 'sobe') if R.get(k, {}).get(x)}
        print(k, 'a', r['a'][0].shape[1::-1], 'cor', len(reg), 'falta', falta or '-', flush=True)
    n.save(SAI / f'{lugar}.png', optimize=True); g.save(SAI / f'{lugar}-gigante.png', optimize=True); receita['folhas'][lugar] = ks
if __name__ == '__main__':
    f = SAI / 'receita.json'; receita = json.loads(f.read_text()) if f.exists() else {'folhas': {}, 'bichos': {}}
    receita |= {'celula': CEL, 'pe': PE, 'celula-g': CELG, 'pe-g': PEG}
    for lugar in (sys.argv[1].split(',') if len(sys.argv) > 1 else ORDEM): uma(lugar, ORDEM[lugar], receita)
    f.write_text(json.dumps(receita, ensure_ascii=False, indent=1) + '\n')
