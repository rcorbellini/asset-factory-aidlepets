import json
from mon.poses import monta
from mon.fichas import F
CONS = {'gosma': 'bd', 'morcego': 'b', 'besouro': 'c', 'cogumelinho': 'd', 'lesma': 'd', 'curandeira': 'be', 'vulcao.gosma': 'c', 'vulcao.morcego': 'b', 'vulcao.fantasma': 'b', 'vulcao.lesma': 'bc', 'vulcao.curandeira': 'be',
 'praia.morcego': 'b', 'praia.cogumelinho': 'bde', 'praia.lesma': 'b', 'bosque.morcego': 'b', 'bosque.fantasma': 'b', 'pico.morcego': 'b', 'pico.cogumelinho': 'cd', 'pico.lesma': 'bc', 'pico.curandeira': 'be', 'pico.tatu': 'b'}
NOVOS = [k for k in F if k in ('praia.tatu', 'bosque.cogumelo', 'bosque.cogumelinho', 'bosque.curandeira', 'pico.gosma', 'pico.besouro') or (k.startswith('gruta.') and k != 'gruta.gosma') or k.startswith('pedreira.') or k in ('sapo', 'vagalume', 'pinguim', 'yeti', 'escaravelho', 'mumia', 'mumiazinha', 'harpia', 'nuvenzinha', 'sombraviva', 'devorador')]
P = monta(NOVOS)
for k, so in CONS.items(): P.update(monta([k], so))
json.dump(P, open('p90.json', 'w'), ensure_ascii=False, indent=1); print(len(NOVOS), len(P))
