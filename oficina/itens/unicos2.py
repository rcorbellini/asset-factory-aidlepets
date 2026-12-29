import json, sys
from equip import EST, PATA
from unicos import A, FIM
P = {
 'sandalias_vento-b': ("pale peach", "One short chubby open sandal seen from the side with the toe pointing to the right, with a thick woven pale straw sole and two wide green straps, and one big wing made of four long fresh green leaves attached to the back of the heel, spread open backwards and up like the winged sandal of a messenger of the wind. It floats: two thin curls of pale green wind pass below the sole."),
 'sandalias_vento-c': ("pale peach", "One winged sandal of a messenger of the wind: a short chubby open sandal with a thick pale straw sole and two wide leaf-green straps, seen from the side, toe pointing to the right, with one big feathered wing at the heel whose feathers are long green leaves, the wing as tall as the sandal is long."),
 'grevas_trovao-b': ("pale lavender", "One piece of metal leg armour for a short chubby leg, seen from the side with the toe pointing to the right: a wide shiny golden-bronze shin plate with a round knee plate on top, a big round foot made of three overlapping bronze plates, and one tall jagged crest shaped like a bright yellow lightning bolt sticking out along the back of the leg, with small yellow electric sparks at the foot. All metal, no leather, no laces."),
 'grevas_trovao-c': ("pale lavender", "One knight armour greave, all made of dark polished bronze metal plates with bright golden edges, seen from the side with the toe pointing to the right: a big round knee plate, a tall wide shin plate, a chubby round armoured foot, and along the back a row of three big sharp bright yellow lightning bolts standing out like a crest."),
}
json.dump({k: dict(cru=1, w=512, h=512, n=8, refs=['mon/estilo-praca.png'], p=EST + PATA + A + t + FIM % f) for k, (f, t) in P.items()}, open(sys.argv[1], 'w'), indent=1)
