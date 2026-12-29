import json, sys
from mon.desenhos import D, EST, fim
N = {
 'praia_tatu': ('praia', 'lilas', "a sturdy old sea turtle walking on four thick flippers toward the right, its big stubborn beaked head with heavy angry eyelids stretched out in front of the shell on the right side and clearly visible, a big domed teal shell on its back with a small coral reef, barnacles and one orange starfish growing on top"),
 'bosque_cogumelo': ('bosque', 'lilas', "a grumpy forest mushroom walking on two stubby feet, with a wide floppy yellow-green cap marked with dark green jaguar rosettes, open rings with a dot inside like the coat of a jaguar, the brim torn and ragged with a bit of moss hanging from it, pulled low like a hat over its angry eyes, a pale chubby body, short arms and a small tail"),
 'bosque_cogumelinho': ('bosque', 'lilas', "a tiny baby forest mushroom with a small crooked pointed yellow-green cap marked with three dark green jaguar rosettes, open rings with a dot inside, a very small pale round body, two big shiny eyes with a stubborn pout, two tiny feet"),
 'pico_gosma': ('pico', 'verde', "a small round ball of white-blue snow fur charged with static electricity: all its long fur stands on end in pointed spikes, every spike tip glows electric yellow, two big round angry eyes with small thick eyebrows, a tiny mouth with one tooth, two tiny dark feet, small yellow sparks jumping between the fur spikes"),
}
P = {k: dict(cru=1, w=1280, h=320, n=6, refs=[f'mon/estilo-{v[0]}.png'], p=EST + f"Four different design proposals of the same small monster: {v[2]}." + fim(v[1])) for k, v in N.items()}
json.dump(P, open('p86.json', 'w'), ensure_ascii=False, indent=1); print(len(P))
