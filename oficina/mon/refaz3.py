import json, sys
from mon.desenhos import D, EST, fim
N = {'bosque_curandeira': ('bosque', 'lilas', "a small dryad tree spirit shaped like a little walking tree stump child: a round pale brown bark body with a carved wooden face, two big glowing green eyes, long willow leaf hair hanging down to the ground all around it like a green cloak, one white flower on its head, short root feet, two thin branch arms holding a crooked living branch staff with a glowing green flower bud on its tip")}
P = {k: dict(cru=1, w=1280, h=320, n=6, refs=[f'mon/estilo-{v[0]}.png'], p=EST + f"Four different design proposals of the same small monster: {v[2]}." + fim(v[1])) for k, v in N.items()}
json.dump(P, open('p88.json', 'w'), ensure_ascii=False, indent=1)
