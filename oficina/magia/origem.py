"""de onde veio cada pintura das magias: docs/cenas/magias/pedidos.json, com o pedido, a semente e o quadro de cada desenho.
uso: origem.py [--ver]  (--ver só lista as referências e o que falta)"""
import json, os, re, sys
from pathlib import Path
SAI = Path.home() / 'aidlepets-bichinhos/docs/cenas/magias'
E = {n: json.load(open(f'magia/{n}.json')) for n in ('escolhas', 'combos', 'golpes', 'miudezas', 'habilidades', 'armas', 'icones', 'icones-galhos')}
P, falta, refs, usados = {}, [], set(), {}
def pedido(arq):  # 'r217/fogo4_1.png' -> a chave curta, guardando o pedido
    m = re.match(r'r(\d+)/(.+)_(\d+)\.png$', arq)
    if not m: falta.append(arq); return arq
    n, chave, s = m.groups(); J = P.setdefault(n, json.load(open(f'p{n}.json')) if os.path.exists(f'p{n}.json') else {})
    if chave not in J: falta.append(arq); return arq
    curto = f'{chave}_{s}' if usados.get(f'{chave}_{s}', (n,))[0] == n else f'{n}-{chave}_{s}'
    usados[curto] = (n, chave, int(s)); refs.update(J[chave].get('refs', [])); return curto
def quadro(q):  # 'r217/fogo4_1.png:0:…' -> [folha, quadro]
    a = q.split(':'); return [pedido(a[0]), *[int(v) if v.isdigit() else v for v in a[1:2]]]
def anda(v):
    if isinstance(v, str) and re.match(r'r\d+/.*\.png', v): return quadro(v)
    if isinstance(v, dict): return [[pedido(x[0]), x[1]] for x in v['soma']]  # dois quadros um em cima do outro
    if isinstance(v, list): return [anda(x) for x in v]
    return v
fontes = {}
fontes['poderes'] = {el: {par or 'puro': [anda(q) for q in L] for par, L in pares.items() if isinstance(L, list)} for el, pares in E['escolhas'].items()}
fontes['combos'] = {k: [anda(q) for q in v['q']] for k, v in E['combos'].items()}
fontes['golpes'] = {k: {q: [anda(x) for x in v[q]] for q in ('tiro', 'acerto') if v.get(q)} for k, v in E['golpes'].items()}
def miuda(q):  # nas miudezas o arquivo vem com quantos há na folha e qual é: 'r224/fumaca_3.png:5:0:cheio=1'
    a = q.split(':'); return [pedido(a[0]), int(a[2]) if len(a) > 2 and a[2].isdigit() else a[2] if len(a) > 2 else 0]
fontes['miudezas'] = {k: [miuda(q) for q in v['de']] for k, v in E['miudezas'].items()}
for grupo in ('habilidades', 'armas'):
    fontes[grupo] = {}
    for k, v in E[grupo].items():
        if 'arq' in v: fontes[grupo][k] = [[pedido(q.get('arq', v['arq'])), q.get('i', 0)] if isinstance(q, dict) else [pedido(v['arq']), int(q)] for q in v.get('quadros', [0])]
        else: fontes[grupo][k] = {a: b for a, b in v.items() if a in ('mob', 'de', 'como')} or v
def icone(k): v = E['icones'].get(k, {}); return pedido(f"{v.get('r') or ('r230' if k.startswith('poder-') else 'r229')}/{k}_{v.get('s', 1)}.png")
chaves = [k for ks in E['icones-galhos'].values() for k in ks] + ['poder-' + e for e in ('brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha', 'neutro')]
fontes['icones'] = {k: icone(k) for k in chaves}
# os textos que se repetem: o começo e o fim iguais em cada fornada
folhas, textos, grupos = {}, {}, {}
for curto, (n, chave, s) in usados.items(): grupos.setdefault((n, json.dumps(P[n][chave].get('refs', []))), set()).add(chave)
def comum(L):
    a = os.path.commonprefix(L); b = os.path.commonprefix([x[::-1] for x in L])[::-1]
    a = a[:a.rfind(' ') + 1] if ' ' in a else ''; b = b[b.find(' '):] if ' ' in b else ''; return a, b
for (n, r), ks in grupos.items():
    L = [P[n][k]['p'] for k in ks]; a, b = comum(L) if len(L) > 1 else ('', '')
    if len(a) + len(b) < 120: a = b = ''
    nome = f'{n}-{len([1 for t in textos if t.startswith(n)]) + 1}'
    if a or b: textos[nome] = {'antes': a.strip(), 'depois': b.strip()}
    for curto, (n2, chave, s) in usados.items():
        if n2 == n and chave in ks and json.dumps(P[n][chave].get('refs', [])) == r:
            J = P[n][chave]; p = J['p']; p = p[len(a):len(p) - len(b)] if a or b else p
            folhas[curto] = {'pedido': p.strip(), 'semente': s, 'partiu': [Path(x).stem for x in J.get('refs', [])], 'tamanho': [J['w'], J['h']], **({'texto': nome} if a or b else {})}
if __name__ == '__main__':
    print(len(folhas), 'folhas', len(textos), 'textos; falta', falta[:20]); print('refs', sorted(refs))
    if '--ver' in sys.argv: sys.exit()
    R = json.load(open('magia/referencias.json'))
    out = {'modelo': 'FLUX.2 klein 4B (Apache 2.0), no PC do dono', 'passos': 6,
           'como': 'O pedido inteiro é textos[texto].antes + pedido + textos[texto].depois. Cada desenho diz de que folha e de que quadro dela saiu.',
           'referencias': {Path(k).stem: R[Path(k).stem] for k in sorted(refs)}, 'textos': textos, 'folhas': dict(sorted(folhas.items())), **fontes}
    (SAI / 'pedidos.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n'); print((SAI / 'pedidos.json').stat().st_size)
