import json, sys; sys.path.insert(0, 'magia')
from p229 import EST, FUNDO, FIM
N = {
 'golpe': {
  'furia': "the face of one furious red furry beast seen from the front, heavy frowning brows over burning yellow eyes, bared white fangs, and orange flames rising from the top of its head",
  'duplo': "two identical brown furry fists punching to the right one right behind the other, the first one solid and the second one glowing bright orange, with short white speed lines",
 },
 'arcano': {
  'selo_arcano': "one round thick golden medallion with a big five pointed star carved in its middle, the star glowing bright pink",
  'leque': "three glowing pink comets that start together at the bottom centre and fly apart like the fingers of an open hand, one to the upper left, one straight up and one to the upper right, each one with a bright round head and a tapering tail",
 },
 'suporte': {
  'mare_socorro': "one tall curling sea wave of bright mint green water with thick white foam on its crest, and one big pink heart riding on the top of the wave",
  'ombro': "one big brown furry paw reaching down from the upper left and holding the small white furry paw of a friend that reaches up from the lower right",
 },
 'tanque': {
  'pedra': "one big round grey boulder shaped like a curled up sleeping armadillo, with deep cracks and a few green moss spots, very heavy and still",
  'casca': "one single big brown walnut in its thick wrinkled hard shell",
 },
}
P = {}
for b, L in N.items():
    for k, q in L.items(): P[k] = dict(cru=1, w=512, h=512, n=6, refs=['mon/estilo-praca.png'], p=EST.format(q=q) + FUNDO[b] + FIM)
json.dump(P, open('p232.json', 'w'), indent=1); print(len(P))
