import json, sys
from mon.desenhos import D, EST, fim
N = {
 'pico_besouro': ('pico', 'verde', "a mountain beetle walking to the right on six dark blue legs, its dark head with two angry yellow eyes and a small icicle horn is clearly visible in front on the right side, and on its back it carries a big round dome shell made of clear blue ice with a bright yellow lightning bolt trapped and glowing inside the ice"),
 'gruta_morcego': ('gruta', 'lilas', "a pale blind cave bat flying with its ragged purple wings raised high: both of its eyes are always closed, drawn only as two short dark curved lines, gigantic round ears like satellite dishes with glowing violet inner folds, shaggy pale fur, a small leaf-shaped nose and a wide open shouting mouth with two fangs"),
}
P = {k: dict(cru=1, w=1280, h=320, n=6, refs=[f'mon/estilo-{v[0]}.png'], p=EST + f"Four different design proposals of the same small monster: {v[2]}." + fim(v[1])) for k, v in N.items()}
json.dump(P, open('p87.json', 'w'), ensure_ascii=False, indent=1); print(len(P))
