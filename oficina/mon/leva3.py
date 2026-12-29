"""a Sombra-viva nova (a folha de propostas) e os consertos das poses que perderam uma peça do corpo"""
import json, sys; sys.path.insert(0, '.')
from mon.desenhos import EST, fim
from mon.poses import pedido
SOMBRA = "a lost shadow that came loose from the ground and stands up by itself: a soft rounded body made of dark indigo ink, with one tall pointed tip on the head bending over to the left like a sleeping cap, two very big round glowing violet eyes set wide apart and no mouth, two short arms ending in three thick rounded claws, a small torn scarf of fog around the neck, tiny violet stars shining inside its dark body, and the bottom melting into a wavy ragged puddle of ink on the ground with no legs"
P = {'sombraviva': dict(cru=1, w=1280, h=320, n=6, refs=['mon/estilo-abismo.png'], p=EST + f"Four different design proposals of the same small monster: {SOMBRA}." + fim('lilas'))}
T = {'pedreira_morcego-e': 'hurt, knocked backwards in the air, both big grey bat wings still wide open and raised, the yellow helmet tilted, the eyes squeezed shut',
 'pedreira_fantasma-c': 'swollen big and round, leaning back to the left, the cheeks full of dust, about to blow, still wearing the same red neckerchief tied around its neck',
 'pedreira_cogumelinho-c': 'squatting down very low on its two little feet, the flat stone pulled down over its eyes, about to jump, nothing under its feet',
 'pedreira_lesma-b': 'crawling like a snail, the long flat foot stretched, the neck leaning forward, both eye stalks pointing forward, the same big grey spiral shell on its back',
 'pedreira_lesma-d': 'spitting: the neck stretched forward to the right, the mouth wide open, both eye stalks up, the same big grey spiral shell still on its back',
 'gruta_lesma-c': 'the neck pulled back to the left against its purple crystal shell, the cheeks very swollen and round, the lips closed, about to spit, the shell in its normal purple colours without any glow or halo',
 'devorador-b': 'walking, the other leg forward, the violet lantern still hanging above its forehead',
 'devorador-d': 'lunging forward to the right and biting, the gigantic jaw stretched far forward, the violet lantern still hanging above its forehead, the body low and stretched'}
for k, t in T.items(): P[k] = dict(cru=1, w=384, h=320, n=6, refs=[f"mon/ref/{k.rsplit('-', 1)[0]}.png"], p=pedido(t))
json.dump(P, open('p92.json', 'w'), ensure_ascii=False, indent=1); print(len(P))
