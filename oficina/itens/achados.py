"""os achados da expedição, os recursos da conta e o que guarda prêmio (o caixote da defesa, a trouxa, a taça e a medalha). uso: achados.py pNNN.json [chaves]"""
import json, sys
from equip import EST
FIM = (" One single thing, alone and centred, filling most of the picture, with a little empty space around it. No creature, no person, no hand. "
       "The background is one plain flat %s colour, completely empty: no floor, no cast shadow, no frame, no lines and no text.")
L, P = "pale lavender", "pale peach"
A = {
 'capsula': (P, "One round toy capsule from a capsule machine, closed: the upper half is shiny bright red plastic, the lower half is cream white plastic, with a dark seam in the middle and one long white shine."),
 'explorador': (P, "One explorer hat: a round sand-coloured canvas pith helmet with a wide brim, one brown leather band around it and one small brass button."),
 'pegadas': (P, "A short trail of three round brown animal paw prints made of soft earth, one after another in a diagonal from the lower left to the upper right, each with one big pad and four small toes."),
 'cristal': (P, "One memory crystal: a tall glowing lilac crystal with wide clean facets, pointed at both ends, bright white edges, and inside it one small soft golden light shaped like a star, like a memory."),
 'po': (P, "One small heap of sparkling forge dust, fine dark lilac-grey metal powder in the shape of a round hill, with a few bright orange and yellow glowing sparks on it."),
 'ovo': (L, "One big wild egg standing upright, cream-white shell with a few large soft brown spots, one soft white shine."),
 'moeda': (L, "One big thick round gold coin seen from the front, with a raised shiny rim and one simple animal paw print stamped in the middle."),
 'pedra': (L, "One protection stone: a thick smooth stone tablet shaped like a small shield, blue-grey, with one bright glowing golden spiral rune carved in the middle and one thin crack repaired with gold."),
 'frag': (P, "One broken shard of an ancient relic: a jagged triangular piece of dark wine-red and mother-of-pearl shell with a golden border on one side, broken sharp edges and a soft pink glow in the cracks."),
 'trouxa': (L, "One small travel bundle: a round plump sack of patched beige burlap cloth, tied at the top with a red rope in a big knot with two soft ears of cloth."),
 'caixote-0': (L, "One closed wooden supply crate, almost a cube, seen from the front and slightly from above, made of rough light brown planks with darker corner posts, a flat plank lid nailed on top, and one short rope handle on each side."),
 'caixote-1': (L, "One open wooden supply crate without a lid, almost a cube, seen from the front and slightly from above, made of rough light brown planks with darker corner posts, one short rope handle on each side, half full: a low heap of shiny gold coins can be seen inside."),
 'caixote-2': (L, "One open wooden supply crate, almost a cube, seen from the front and slightly from above, made of rough light brown planks with darker corner posts, one short rope handle on each side, overflowing with a tall heap of shiny gold coins, with one red apple on top and its plank lid leaning on its left side."),
 'taca': (P, "One champion trophy cup of bright shiny gold, wide open bowl with two big curved handles, one round red ruby on its front, standing on a dark wooden round base with a small golden plate."),
 'medalha': (P, "One round bronze medal hanging from a wide blue ribbon with one white stripe, with a raised rim and two small crossed swords carved in the middle."),
}
if __name__ == '__main__':
    ks = sys.argv[2].split(',') if len(sys.argv) > 2 else list(A)
    D = {k: dict(cru=1, w=512, h=512, n=8, refs=['mon/estilo-praca.png'], p=EST + A[k][1] + FIM % A[k][0]) for k in ks}; json.dump(D, open(sys.argv[1], 'w'), indent=1); print(len(D))
