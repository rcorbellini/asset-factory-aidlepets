"""a origem de cada desenho (o pedido e a semente) em docs/cenas/monstros/pedidos.json"""
import json, re, glob, sys
sys.path.insert(0, '.')
from pathlib import Path
from mon.fichas import F
from mon.escolhas import fontes, ORDEM
from mon.peca import G
from mon.desenhos import D
P = {int(re.findall(r'\d+', f)[0]): json.load(open(f)) for f in glob.glob('p[89][0-9].json')}
FOLHA = re.compile(r'^(.*?Four different design proposals of the same small monster: )(.*?)(\. The four designs stand.*)$', re.S)
POSE = re.compile(r'^(.*?now in a new pose: )(.*?)(\. The whole creature is visible.*)$', re.S)
NOMES = dict(b='passo', c='prepara', d='ataca', e='apanha')
moldes, bichos = {}, {}
def parte(rx, texto, nome):
    m = rx.match(texto); assert m, texto[:200]; a, meio, z = m.groups()
    z = re.sub(r'one plain flat [\w ]+? colour, empty', 'one plain flat {fundo} colour, empty', z)
    moldes.setdefault(nome, set()).add(a + '{bicho}' + z if nome == 'folha' else a + '{pose}' + z); return meio
for l, ks in ORDEM.items():
    for k in ks:
        d, n = F[k][0].split('/'); n, s = n.rsplit('_', 1); q = P[int(d[1:])][n]
        poses = {}
        for p, f in fontes(k).items():
            if p == 'a': continue
            dd, m = f.split('/'); m, ss = m[:-4].rsplit('_', 1)
            poses[NOMES[p]] = 'a própria referência, com o corpo esticado ou a asa virada' if dd == 'r93m' else {'semente': int(ss), 'pedido': parte(POSE, P[int(dd[1:])][m]['p'], 'pose')}
        bichos[k] = {'folha': {'semente': int(s), 'escolhido': F[k][1] + 1, 'traco': re.sub(r'.*estilo-|\.png', '', q['refs'][0]), 'pedido': parte(FOLHA, q['p'], 'folha')}, 'poses': poses}
golpes = {}
for k, (d, s, _) in G.items():
    src = P[91]['g_' + k] if d == 'r91m' else P[int(d[1:])]['g_' + k]; golpes[k] = {'semente': {'mordida': 91, 'garra': 92}.get(k, s), 'pedido': src['p']}
print({k: len(v) for k, v in moldes.items()})
for k, v in moldes.items():
    for t in v: print(k, '|', t[:3000]); print()
json.dump({'tamanho': {'folha': [1280, 320], 'pose': [384, 320], 'golpe': [1280, 320]}, 'passos': 6, 'moldes': {k: sorted(v)[0] if len(v) == 1 else sorted(v) for k, v in moldes.items()}, 'bichos': bichos, 'golpes': golpes}, open('/home/rcorbellini/aidlepets-bosque/docs/cenas/monstros/pedidos.json', 'w'), ensure_ascii=False, indent=1)
