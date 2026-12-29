"""monta as folhas de docs/cenas/itens a partir das escolhas (itens/escolhas.json): cada família com os desenhos de 48 e os de 24, e a receita que diz onde está cada um.
uso: monta.py [familias...]"""
import sys, os, json; sys.path.insert(0, 'itens')
from materiais import *
from soltas import peca, junta
import re
REPO = os.path.expanduser('~/aidlepets-bichinhos'); DEST = f'{REPO}/docs/cenas/itens'; sys.path.insert(0, f'{REPO}/scripts')
import bichinho_emblemas as emb
RAR = ('comum', 'incomum', 'raro', 'epico', 'lendario'); TIPOS = ('elmo', 'oculos', 'lenco', 'amuleto', 'luvas', 'botas'); LADOS = (48, 24); COLUNAS = 18
E = json.load(open('itens/escolhas.json'))
def fonte(v): return (v, {}) if isinstance(v, str) else (v[0], v[1])
def doura(f, caixa):
    """as moedas empilhadas: na redução a linha entre elas apaga o ouro, então ela sobe ao âmbar antes"""
    a = np.asarray(Image.open(f).convert('RGB')).copy(); x0, y0, x1, y1 = caixa; q = a[y0:y1, x0:x1]; h, s, v = hsv(np.dstack([q, np.full(q.shape[:2], 255, 'uint8')])); h = h * 360 if h.max() <= 1.01 else h
    ouro = (h > 30) & (h < 58) & (s > .45) & (v > .5); perto = ndi.binary_closing(ouro, OITO, iterations=4); linha = perto & ~ouro & (v < .62) & ((h < 60) | (h > 330)); q[linha] = (146, 78, 22); q[ouro] = np.clip(q[ouro] * np.array([1.12, 1.06, .62]) + np.array([10, 4, 0]), 0, 255); a[y0:y1, x0:x1] = q; return a
def faz(v, lado, pedra=False, folga=None, mais={}, grande=48):
    f, o = fonte(v); o = {**mais, **o}; o.pop('nota', None); tira = None; pq = o.pop('pequeno', None); caixas = o.pop('tira', None) or []; g1 = lado == grande; so = o.pop('tira_p', None); caixas = [*caixas, *(so or [])] if not g1 else caixas  # `tira_p`: o que só sai no desenho pequeno
    if not g1 and pq: f = pq
    if 'pe' in o and not g1: o['pe'] = None if 'tam' in o else o['pe'] // 2
    if caixas:
        a = np.asarray(Image.open(f).convert('RGB')); tira = np.zeros(a.shape[:2], bool)
        for x0, y0, x1, y1 in caixas: tira[y0:y1, x0:x1] = True
    g = o.pop('folga', None); g = folga if g is None else g; tam = o.pop('tam', None); g = ((lado - tam) / 2 if g1 else 0) if tam else g; pedra = o.pop('pedra', pedra); ouro = o.pop('ouro', None); f = doura(f, ouro) if ouro else f
    im = icone(f, lado, pedra=pedra, folga=(1 if g1 else 0) if g is None else (g if g1 else 0 if tam else g // 2), cores=o.pop('cores', (30 if grande == 48 else 40) if g1 else 18), tira=tira, **o)
    if not pedra: q = (im[..., 3] > 0) & (im[..., 0] == im[..., 2]) & (im[..., 1].astype(int) > im[..., 0] + 20); im[q, 2] = im[q, 2].astype(int) - np.minimum(im[q, 2], 3)  # o verde puro é só da pedra: o musgo e a folha saem dele por um fio
    return im
def equipamento(i):
    out = {l: {} for l in LADOS}
    for m, (r, *_) in MAT.items():
        if r != i + 1: continue
        for t in TIPOS:
            for s in range(3):
                for l in LADOS: out[l][f'{t}-{s}-{m}'] = veste(faz(E['equipamento'][f'{t}-{s}-{r}'], l, True, mais={'sombra': r in (1, 2, 5)}), m)
    return out
ROCHA = ("#0b3a40", "#1e8a86", "#3cc0b4", "#6ae8da", "#b4fff2", "#ffffff")  # a pedra da Rocha nos itens é turquesa
def marca(el, lado):  # a marca no canto de cima à direita
    velho = emb.RAMPS[el]; emb.RAMPS[el] = ROCHA if el == 'rocha' else velho; n = 15 if lado == 48 else 9
    try: im = np.asarray(emb.emblem(el, n))
    finally: emb.RAMPS[el] = velho
    t = np.zeros((lado, lado, 4), 'uint8'); t[:n, lado - n:] = im; return t
PRE = {'unicos': 'unico-', 'reliquias': 'reliquia-', 'armas': 'arma-', 'comidas': 'comida-', 'conta': '', 'achados': 'achado-', 'premios': '', 'rancho': 'rancho-', 'bilhete': '', 'ovo': '', 'ladrao': ''}
def simples(fam, folga=None, ordem=None, mais={}, lados=LADOS): return {l: {PRE[fam] + k: faz(E[fam][k], l, folga=folga, mais=mais, grande=lados[0]) for k in (ordem or E[fam])} for l in lados}
def unicos():
    o = simples('unicos', 3)
    for l in LADOS: o[l] |= {f'marca-{e}': marca(e, l) for e in ('brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha')}
    return o
FAM = {**{r: (lambda i=i: equipamento(i)) for i, r in enumerate(RAR)}, 'unicos': unicos, 'reliquias': lambda: simples('reliquias'), 'armas': lambda: simples('armas'), 'comidas': lambda: simples('comidas'), 'conta': lambda: simples('conta'),
       'achados': lambda: simples('achados'), 'premios': lambda: simples('premios', mais={'pe': 2}), 'rancho': lambda: simples('rancho', mais={'pe': 2}, lados=(64, 32)), 'bilhete': lambda: simples('bilhete', 0, lados=(64, 32)), 'ladrao': lambda: simples('ladrao', mais={'pe': 2}, lados=(64, 32)), 'ovo': lambda: simples('ovo', mais={'pedra': True})}
CORES = ('#8e5a34', '#646a8a', '#7a5228', '#b06a26', '#bd5a36', '#a7b3c3', '#6c7a8c', '#6a8ae8', '#9a58d6', '#e3a812', '#ff8c1a')  # a cor do meio de cada material, na ordem de MAT (cardline/petgear.py, MATERIALS)
def grava(nome, out):
    lados = list(out); ks = list(out[lados[0]]); n = min(COLUNAS, len(ks)); L = -(-len(ks) // n)
    for l in lados:
        t = Image.new('RGBA', (n * l, L * l))
        for i, k in enumerate(ks): t.paste(Image.fromarray(out[l][k]), (i % n * l, i // n * l))
        t.save(f'{DEST}/{nome}{"" if l == lados[0] else "-p"}.png', optimize=True)
    r = receita(); r['folhas'][nome] = {'lados': lados, 'colunas': n, 'chaves': ks}; r['folhas'] = {k: r['folhas'][k] for k in FAM if k in r['folhas']}; r['materiais'] = dict(zip(CORES, MAT)); escreve(r); print(nome, len(ks))
def receita(): p = f'{DEST}/receita.json'; return json.load(open(p)) if os.path.exists(p) else {'folhas': {}, 'materiais': {}, 'pecas': {}, 'pontos': {}}
def escreve(r):  # cada lista numa linha só
    t = json.dumps({**{k: {} for k in ('folhas', 'materiais', 'pecas', 'pontos')}, **r}, indent=1, ensure_ascii=False)
    for _ in range(4): t = re.sub(r'\[\s*\n\s*([^\[\]{}]*?|(?:\[[^\[\]\n]*\],?\s*)*)\s*\n\s*\]', lambda m: '[' + re.sub(r'\s*\n\s*', ' ', m[1]) + ']', t)
    open(f'{DEST}/receita.json', 'w').write(t + '\n')
def pecas():
    d = {}
    for k, v in E['pecas'].items(): f, o = fonte(v); d[k] = peca(f, **o)
    from balanco import separa
    if 'balanco' in E['rancho']: d['balanco-armacao'], d['balanco-assento'] = separa(faz(E['rancho']['balanco'], 64, folga=None, mais={'pe': 2}, grande=64))
    import incubadora as inc; R = receita()
    for s, k, p in (('', inc.GRANDE, 'abertura'), ('-p', inc.PEQUENA, 'chocadeira')): d['armario' + s], d['redoma' + s], R['pontos'][p] = inc.separa(k)
    escreve(R)
    t, rects = junta(d); Image.fromarray(t).save(f'{DEST}/pecas.png', optimize=True); r = receita(); r['pecas'] = rects; escreve(r); print('pecas', {k: q[2:] for k, q in rects.items()})
if __name__ == '__main__':
    os.makedirs(DEST, exist_ok=True)
    for nome in sys.argv[1:] or [*FAM, 'pecas']: pecas() if nome == 'pecas' else grava(nome, FAM[nome]())
