"""Da pintura e do mapa das partes ao boneco que o repositório guarda. uso: monta.py DESTINO [chaves ou corpos] [idades]
Lê pet/escolhas.json (a pintura de cada idade), pet/mapas.json (o mapa de cada uma) e pet/ajustes.json (as correções à mão)."""
import json, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.expanduser('~/gerador-cenarios/pet')); os.chdir(os.path.expanduser('~/gerador-cenarios')); import warnings; warnings.filterwarnings('ignore')
IDADES = ('filhote', 'jovem', 'adulto', 'veterano')


def um(t):
    n, idade, p, m, aj = t
    from exporta import mestre, imagem, ficha; from PIL import Image
    corpo = aj.get('corpo') or n.split('-')[0]  # o girino: o filhote que tem outro corpo
    try: Q = mestre(p, m, corpo, idade, ajuste=[tuple(a) for a in aj.get('ajuste', ())], area=aj.get('area', 1.0), mao=aj.get('olhos'), patas=aj.get('pernas'))
    except Exception as e: return n, idade, None, None, f'{type(e).__name__}: {e}'
    for o in Q['ossos']: o.nome = aj.get('nomes', {}).get(o.nome, o.nome); o.pai = aj.get('nomes', {}).get(o.pai, o.pai)  # a gema do Jougofix sai do mapa no lugar de uma asa
    for o in Q['ossos']:  # em pé: do meio do pé dela ao meio do alto
        if o.nome == 'gem': import numpy as np; o.z = 2.2; ys, xs = np.nonzero(o.m); o.a = np.array([np.median(xs[ys >= ys.max() - 4]), ys.max() - 1.]); o.b = np.array([np.median(xs[ys <= ys.min() + 6]), ys.min() + 1.])
    import nitido, cheia; F = ficha(Q, corpo, aj.get('ficha')); h = [o.nome for o in Q['ossos']]; Q['corpo_'] = corpo; nitido.refaz(Q); cab = Q['um'] == (h.index('head') if 'head' in h and (Q['um'] == h.index('head')).any() else 0); F = {**F, **((n != 'fantasma-neutro' and nitido.riso(Q, cab & Q['al'], F)) or {})}
    return n, idade, (imagem(Q), Image.fromarray(Q['fina']), *cheia.cheia(Q)), {**F, **({'corpo': aj['jeito']} if aj.get('jeito') else {})}, f"{Q['W']}x{Q['H']} {int(Q['al'].sum())} {' '.join(o.nome for o in Q['ossos'])} | olhos {len(Q['olhos'])}"


if __name__ == '__main__':
    dest = sys.argv[1]; so = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != '-' else None; idades = sys.argv[3].split(',') if len(sys.argv) > 3 else IDADES
    P, M, A = (json.load(open(f)) for f in ((os.environ.get('MESA', 'pet') + '/escolhas.json'), (os.environ.get('MESA', 'pet') + '/mapas.json'), 'pet/ajustes.json')); T = []
    CR = os.environ.get('CRESCE', 'cresce')  # as idades que nascem do adulto: o rascunho e as partes de pet/cresce.py, com o acabamento quando há
    for i in idades:
        if i == 'adulto': lista = [(n, p, M[i].get(n)) for n, p in P[i].items()]
        else: lista = [(n, P.get(i, {}).get(n, f'{CR}/{n}-{i}.png'), M.get(i, {}).get(n, f'{CR}/{n}-{i}.npz')) for n in P['adulto'] if os.path.exists(f'{CR}/{n}-{i}.npz')]
        for n, p, m in lista:
            if m and (not so or n in so or n.split('-')[0] in so): T.append((n, i, p, m, A.get(f'{n}.{i}', {})))
    ruins = []
    with Pool(min(10, os.cpu_count() - 2)) as pool:
        for n, i, im, f, nota in pool.imap(um, T):
            if im is None: ruins.append((n, i)); print('FALHOU', n, i, nota); continue
            pasta = f'{dest}/{n}'; os.makedirs(pasta, exist_ok=True); j = f'{pasta}/boneco.json'; B = json.load(open(j)) if os.path.exists(j) else {'idades': {}}
            im[0].save(f'{pasta}/{i}.png', optimize=True); im[2].save(f'{pasta}/{i}-pintura.webp', quality=90, method=6, alpha_quality=90); im[3].save(f'{pasta}/{i}-partes.png', optimize=True); B['idades'][i] = f; B['idades'] = {k: B['idades'][k] for k in IDADES if k in B['idades']}
            open(j, 'w').write(json.dumps(B, ensure_ascii=False, separators=(',', ':')) + '\n'); print(n, i, nota)
    print(len(T), 'ruins', ruins)
