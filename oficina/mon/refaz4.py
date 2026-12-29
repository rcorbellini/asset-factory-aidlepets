import json
from mon.desenhos import EST, fim
N = {
 'gruta_besouro': ('gruta', 'lilas', "a cave beetle walking to the right on six dark legs, its dark head with two angry glowing violet eyes and small mandibles is clearly visible in front on the right side, and on its back it carries a big round grey geode stone shell broken open on top, full of big sparkling glowing purple amethyst crystals sticking out"),
 'gruta_cogumelo': ('gruta', 'lilas', "a grumpy glowing cave mushroom creature walking on two stubby feet, with a tall dark purple cap like a drooping bell with bright glowing violet spots and glowing drops dripping from the brim, and under the cap a pale lilac chubby body with a clearly visible angry face: two big white furious eyes and a small frown, short arms and a small tail"),
 'gruta_cogumelinho': ('gruta', 'lilas', "a tiny baby glowing cave mushroom creature, a small round dark purple cap with three bright glowing violet spots sitting on its head like a helmet, and under the cap a small round pale lilac body with a clearly visible face: two big shiny white eyes and a stubborn pout, two tiny feet"),
 'sapo': ('pantano', 'lilas', "a small leaping swamp frog soldier crouched on its long strong folded hind legs, bright green mottled skin with warts, wearing half a brown hairy coconut shell on its head as a helmet tied with a reed strap, huge angry yellow eyes under the helmet, a very wide mouth and a pale throat"),
 'escaravelho': ('dunas', 'lilas', "a desert scarab beetle walking to the right on six golden legs, its dark head with two angry eyes and a wide flat golden shovel-shaped horn plate in front is clearly visible on the right side, and its big polished red-orange shell is engraved with a golden sun pattern and has golden rims"),
}
P = {k: dict(cru=1, w=1280, h=320, n=6, refs=[f'mon/estilo-{v[0]}.png'], p=EST + f"Four different design proposals of the same small monster: {v[2]}." + fim(v[1])) for k, v in N.items()}
json.dump(P, open('p89.json', 'w'), ensure_ascii=False, indent=1); print(len(P))
