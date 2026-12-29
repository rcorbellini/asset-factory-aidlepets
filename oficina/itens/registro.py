"""escreve docs/cenas/itens/pedidos.json: de cada desenho escolhido, o pedido, a semente e a referência. O começo e o fim iguais de uma família vão uma vez só, em `textos`.
uso: registro.py"""
import sys, os, json, re; sys.path.insert(0, 'itens'); from monta import E, PRE, MAT, TIPOS, DEST, fonte
from os.path import commonprefix
REF = {'mon/estilo-praca.png': 'estilo-praca', 'itens/guia-berrante.png': 'molde-berrante', 'r215/bau-ladrao_2.png': 'bau-ladrao'}
def refere(r):
    if r in REF: return REF[r]
    m = os.path.splitext(os.path.basename(r))[0]; dono = feitas.get(os.path.normpath(r)); return dono or ('rascunho' if re.search(r'_\d+$', m) else m)
feitas = {}
pedidos = {}
def acha(f):
    pasta, nome = f.split('/')[-2:]; m = re.match(r'(.+)_(\d+)\.png$', nome); p = pedidos.setdefault(pasta, json.load(open(f'p{pasta[1:]}.json'))); q = p[m[1]]; return q, int(m[2])
itens, pecas, fams = {}, {}, {}
def poe(dest, chave, v, fam):
    f, o = fonte(v); q, s = acha(f); dest[chave] = {'pedido': q['p'], 'semente': s, 'partiu': [refere(r) for r in q['refs']], 'fam': fam, 'tamanho': [q.get('w', 512), q.get('h', 512)]}
    if o.get('nota'): dest[chave]['nota'] = o['nota']
    if o.get('pequeno'): dest[chave]['pequeno'] = dict(zip(('pedido', 'semente'), (acha(o['pequeno'])[0]['p'], acha(o['pequeno'])[1])))
for m, (r, *_) in MAT.items():
    dono = next(k for k, v in MAT.items() if v[0] == r)
    for t in TIPOS:
        for s in range(3):
            if m == dono: poe(itens, f'{t}-{s}-{m}', E['equipamento'][f'{t}-{s}-{r}'], f'equipamento-{r}')
            else: itens[f'{t}-{s}-{m}'] = {'de': f'{t}-{s}-{dono}'}
feitas.update({os.path.normpath(fonte(v)[0]): pre + k for fam, pre in PRE.items() for k, v in E[fam].items()})
for fam, pre in PRE.items():
    for k, v in E[fam].items(): poe(itens, pre + k, v, fam)
for e in ('brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha'): itens[f'marca-{e}'] = {'de': 'o emblema do elemento (scripts/bichinho_emblemas.py)'}
feitos = {fonte(v)[0]: pre + k for fam, pre in PRE.items() for k, v in E[fam].items()}  # a peça solta quase sempre é uma pintura que já está numa folha, em outra medida
for k, v in E['pecas'].items():
    f = fonte(v)[0]
    if f in feitos: pecas[k] = {'de': feitos[f]}
    else: poe(pecas, k, v, 'pecas')
poe(pecas, 'armario', 'r202/chocadeira_3.png', 'pecas'); pecas['armario']['nota'] = 'a chocadeira inteira, cortada em duas peças: o armário com o ninho e a redoma'
for k in ('redoma', 'armario-p', 'redoma-p'): pecas[k] = {'de': 'armario'}
for k in ('balanco-armacao', 'balanco-assento'): pecas[k] = {'de': 'rancho-balanco'}
palcos = {}
for k in ('ovo', 'capsula'): poe(palcos, k, f'r207/palco-{k}_1.png', 'palcos')
palcos['ovo']['nota'] = 'a corda pendurada na parede saiu no recorte'
textos = {}
for fam in dict.fromkeys(q['fam'] for d in (itens, pecas, palcos) for q in d.values() if 'fam' in q):
    g = [q for d in (itens, pecas, palcos) for q in d.values() if q.get('fam') == fam]; ps = [q['pedido'] for q in g]
    if len(ps) > 1:
        a = commonprefix(ps); a = a[:a.rfind(' ') + 1]; b = commonprefix([p[len(a):][::-1] for p in ps])[::-1]; b = b[b.find(' '):] if ' ' in b else ''
        textos[fam] = {'antes': a.strip(), 'depois': b.strip()}
        for q in g: q['pedido'] = q['pedido'][len(a):len(q['pedido']) - len(b)].strip()
    for q in g: q['texto'] = q.pop('fam')
out = {'modelo': 'FLUX.2 klein 4B (Apache 2.0), no PC do dono', 'passos': 8, 'como': 'O pedido inteiro é textos[texto].antes + pedido + textos[texto].depois. O que tem `de` saiu de outro desenho.',
       'referencias': {'estilo-praca': 'um pedaço da pintura da Praça, de docs/cenas/praca', 'molde-berrante': 'o chifre liso, sem cor nem enfeite, desenhado em código', 'rascunho': 'uma pintura anterior da mesma peça, que não entrou'}, 'textos': textos, 'itens': itens, 'pecas': pecas, 'palcos': palcos}
t = json.dumps(out, indent=1, ensure_ascii=False); t = re.sub(r'\[\s*\n\s*([^\[\]{}]*?)\s*\n\s*\]', lambda m: '[' + re.sub(r'\s*\n\s*', ' ', m[1]) + ']', t)
open(f'{DEST}/pedidos.json', 'w').write(t + '\n'); print(len(itens), len(pecas), os.path.getsize(f'{DEST}/pedidos.json') // 1024, 'KB')
