import json, sys; sys.path.insert(0, '.')
from mon.poses import monta, pedido
P = monta(['sombraviva'])
P['devorador-e'] = dict(cru=1, w=384, h=320, n=6, refs=['mon/ref/devorador.png'], p=pedido('hurt, knocked backwards to the left, the gigantic jaw hanging open, the eyes squeezed shut, still facing right, the violet lantern still hanging above its forehead'))
json.dump(P, open('p94.json', 'w'), ensure_ascii=False, indent=1); print(len(P))
