"""o registro das pinturas escolhidas: de cada desenho dos chefões, a semente, o pedido inteiro e de onde ele partiu. uso: registro.py [grava] -> docs/cenas/chefes/pedidos.json"""
import sys, os, json, re, glob; sys.path[:0] = ['chf', 'mon', '.']
from escolhas import POSES, R
from fichas import ESC as FICHA
import baus3, baus5, pecas, rainha_nova as N
REPO = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); SAI = REPO + '/pedidos.json'
P = {}
for f in sorted(glob.glob('p*.json')):
    n = re.sub(r'\D', '', f)
    for k, v in json.load(open(f)).items(): P.setdefault(k, {})[n] = v
for f in sorted(glob.glob('chf/pecas-pedidos-*.json')):
    for k, v in json.load(open(f)).items(): P[k] = {'peca': v}
FALTA = []
NOME = dict(e='passo', b='prepara', c='ataca', d='cansado', r='fica', x='bolsas vazias', f='ferido', fe='ferido no passo', fb='ferido, prepara', fc='ferido, ataca', fd='ferido e cansado')
def de(r):
    b = os.path.basename(r)[:-4]
    if '/limpo/' in r: k, p = b.rsplit('-', 1); return 'a pose escolhida: ' + ('parado' if p == 'a' else NOME.get(p, p))
    if b.startswith('tia-'): return 'o guia: a cabeça pronta e as manchas da pele no pescoço'
    if 'guia' in b or b.startswith('cauda-') or b.startswith('queixo'): return 'o guia em cor chapada'
    if b.startswith('estilo-'): return 'um pedaço da pintura de ' + b.split('-', 1)[1]
    if r.startswith('chf/ref/rainha-'): return 'a Rainha escolhida: ' + b.split('-', 1)[1]
    if r.startswith('chf/ref/'): return 'o parado escolhido'
    if r.startswith('chf/baus/'): return 'o baú fechado escolhido'
    m = re.match(r'r(\d+)/(.+)_(\d+)$', r[:-4]); return f'a prova {m[2]}, semente {m[3]}' if m else b
def pedido(f, depois=None):
    m = re.match(r'r(\d+)/(.+)_(\d+)\.png$', f)
    if not m: FALTA.append(f); return {}
    n, k, s = m.groups(); q = P.get(k, {}); v = q.get(n) or (list(q.values())[-1] if q else None)
    if not v: FALTA.append(f); return dict(semente=int(s))
    o = dict(semente=int(s), tamanho=[v.get('w', 752), v.get('h', 1200)], pedido=v['p'])
    if v.get('refs'): o['partiu'] = [de(r) for r in v['refs']]
    if depois: o['depois'] = depois
    return o
bichos = {}
for k in POSES:
    b = bichos[k] = dict(parado=pedido(FICHA[k][0]))
    for p, e in POSES[k].items(): b[NOME[p]] = pedido(f'{e[3] if len(e) > 3 else R}/{k}-{e[4] if len(e) > 4 else p}_{e[0]}.png')
    if k == 'ent': b['passo'] = dict(depois='o parado, com o tronco inclinado faixa por faixa'); b['ferido no passo'] = dict(depois='o ferido, com o tronco inclinado faixa por faixa')
FERIDAS = ['f', 'fe', 'fb', 'fc', 'fd']
DEPOIS = {  # o que foi acertado na folha, depois da pintura
 'sombra': {'*f': 'o manto esverdeado virou anil, o fio lilás do alto voltou e o vermelho fora do rosto virou lilás'},
 'avetrovao': {'*f': 'as pintas vermelhas viraram azul escuro', 'd': 'subiu dezesseis pontos: ela não pousa', 'fd': 'subiu dezesseis pontos: ela não pousa'},
 'kraken': {'*f': 'a pupila deitada voltou e os cortes vermelhos viraram costura escura', 'a': 'a cor do passo e a poça sem a espuma creme', 'e': 'a craca furada foi fechada'},
 'golem': {'*f': 'a ferrugem solta na pedra virou lasca escura'},
 'devoradorrei': {'*f': 'o vinho dos riscos virou rachadura na casca', 'd': 'a lanterna apagada virou brasa fraca', 'fd': 'a lanterna apagada virou brasa fraca'},
 'ent': {'*f': 'o vermelho da casca virou seiva de âmbar, e a ponta quebrada, madeira clara'},
 'reigosma': {'*f': 'as duas bolsas abertas, iguais em todas as poses, e as pintas vermelhas em lilás'},
 'dragao': {'b': 'a ponta do focinho, que saiu com o corte da chama'},
 'saporei': {'b': 'a cor da pose parada'}}
for k, ps in DEPOIS.items():
    for p, t in ps.items():
        for q in (FERIDAS if p == '*f' else [p]): n = 'parado' if q == 'a' else NOME[q]; o = bichos[k].setdefault(n, {}); o['depois'] = (o['depois'] + '; ' if o.get('depois') else '') + t
bichos['reigosma'].pop('bolsas vazias'); bichos['reigosma']['bolsas abertas'] = dict(depois='as mesmas poses, com a pele vazia e a boca escura no lugar da bolsa: uma fileira com a pequena aberta e outra com as duas')
corpo = dict(calma=pedido(N.CORPO['calma']), furiosa=pedido(N.CORPO['furia']), ferida=pedido('r144/rainha10-ferida_5.png', 'a rachadura trocou o vermelho pela luz coral'), cansada=pedido(N.CORPO['cansada']))
corpo['cansada e ferida'] = pedido(N.CORPO['cansada-ferida'])
corpo['ninho'] = pedido('r148/rainha11-ninho_3.png', 'a rachadura trocou o vermelho pela luz coral')
corpo['cauda'] = pedido(N.CAUDA['arte'])
for k, n in (('calma', 'roda'), ('furia', 'roda furiosa'), ('ferida', 'roda ferida')): corpo[n] = pedido(N.RODA[k])
cabecas = {}
GOSMA = dict(calmo=('r150/tia-reigosma-calmo_4.png', 'o lilás da gelatina igualado ao do bote'), bote=('r150/tia-reigosma-bote_2.png',), caido=('r151/tia-reigosma-caido_5.png', 'uma bolha a mais saiu da nuca'))
for k in FICHA:
    cabecas[k] = {}
    for j, n in (('calmo', 'calma'), ('bote', 'bote'), ('caido', 'caída')):
        f = N.TIA.get((k, j)) or f'r{141 if j != "caido" else 145}/tia-{k}-{j}_1.png'
        cabecas[k][n] = pedido(*GOSMA[j]) if k == 'reigosma' else dict(depois='o próprio guia, com o pescoço deformado e as manchas da pele, reduzido') if f.startswith('chf/ref/') else pedido(f)
baus = {}
for k in baus3.ESC:
    baus[k] = dict(fechado=pedido(f'r117/bau-{k}_{baus3.ESC[k]}.png'), abrindo=dict(depois='o fechado, com a tampa um pouco erguida e a luz na fresta'), aberto=pedido(f'r119/{k}-2_{baus5.ABERTO.get(k, 2)}.png'))
for n, f in (('ouro', 'ouro-monte_3'), ('pouco ouro', 'ouro-pouco_3')): baus.setdefault('tesouro', {})[n] = pedido(f'r117/{f}.png')
bits = {}
for n, p in pecas.PECAS.items(): bits[n] = [pedido(q['f']) for q in p['q']]
out = dict(modelo='FLUX.2 klein 4B (Apache 2.0), no PC do dono', passos=8, bichos=bichos, rainha=dict(corpo=corpo, cabecas=cabecas), baus=baus, pecas=bits)
if __name__ == '__main__':
    print('sem pedido:', sorted(set(FALTA))); vs = {r for b in bichos.values() for v in b.values() for r in v.get('partiu', [])} | {r for c in [corpo, *cabecas.values(), *baus.values()] for v in c.values() for r in v.get('partiu', [])} | {r for l in bits.values() for v in l for r in v.get('partiu', [])}; print(sorted(vs))
    t = json.dumps(out, ensure_ascii=False, indent=1); print(len(t)); 
    if len(sys.argv) > 1: open(SAI, 'w').write(t + '\n')
