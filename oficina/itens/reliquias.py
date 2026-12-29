"""as quinze relíquias: o objeto que o chefão deixa no chão, com a cor e a peça dele. uso: reliquias.py pNNN.json [chaves]"""
import json, sys
from equip import EST
FIM = (" It is a precious relic, one single object, alone and centred, filling most of the picture, with a little empty space around it. No creature around it, no person, no hand. "
       "The background is one plain flat %s colour, completely empty: no floor, no cast shadow, no frame, no lines and no text.")
L, P = "pale lavender", "pale peach"
R = {
 'reigosma': (P, "One big soft blob of glossy pearly pale-lilac and mint translucent jelly, shaped like a fat drop, with one round bright white pearl floating inside it and two small bubbles, dripping a little at the bottom."),
 'dragao': (L, "The heart of a fire dragon: one big heart shape made of thick rough dark red-black charcoal scales, cracked, with bright orange and yellow embers glowing through the cracks, and two short thick veins on top that end in small flames."),
 'kraken': (P, "One cut tip of a kraken tentacle: thick at the bottom and curling into a spiral at the top, deep purple skin, with two rows of big round pale pink suckers along the inner side."),
 'ent': (L, "One piece of an ancient living tree root: thick twisted brown root that splits into three gnarled points at the bottom, with a cushion of bright green moss and one fresh sprout with two leaves on top, and one drop of glowing orange amber on its side."),
 'avetrovao': (P, "One big feather of a thunder bird, standing in a diagonal, storm-blue with a wide bright yellow zigzag lightning mark along it, a yellow tip, a white quill, and two small yellow electric sparks beside it."),
 'sombra': (P, "One floating veil made of solid deep indigo smoke, like a small torn ghost cloak with soft wavy edges and three pointed tails at the bottom, almost black in its folds, with one bright lilac crystal clasp on top and a thin lilac light along its border."),
 'saporei': (L, "The long tongue of a toad king: one fat glossy pink tongue rolled in a big spiral like a snail, with a wide flat sticky round tip at the end, light pink shine on top, tied in the middle by one small golden royal ring."),
 'mamute': (P, "One long curved ivory mammoth tusk, thick at the base and pointed at the end, cream white with soft brown lines, the base wrapped in dark brown woolly fur, and the pointed half covered in clear pale-blue ice with frost."),
 'escorpiao': (L, "The stinger of a scorpion king: three thick shiny red-brown shell segments in a curve that end in one big round glossy bulb full of glowing yellow-green venom, with one long sharp black curved point coming out of the bulb, one small drop of the same venom hanging from the point, and a small golden ring at the base."),
 'grifo': (P, "One very elegant long curved plume of a griffin, standing in a diagonal, indigo blue at the base that turns to white at the tip, with soft separated barbs, and a golden quill with a small golden ring."),
 'devoradorrei': (P, "The open round mouth of a deep-sea angler fish, only the jaws: one ring of dark slate-blue bony lips with two rows of long crooked pale teeth, and deep inside the dark throat one small round glowing amber light."),
 'golem': (L, "The core of a stone golem: one big round ball made of heavy grey-blue carved stone blocks, broken open in the front, with one bright glowing turquoise crystal heart inside, and one small patch of green moss on top."),
 'escama': (L, "One single huge scale of a serpent queen: a wide pointed shield shape, dark wine-red at the border that turns to shiny mother-of-pearl in the middle, pink, white and pale blue, with thick curved ridges and a thin golden edge."),
 'garra': (L, "One huge curved claw of a serpent queen: a long sharp hook, dark plum black at the point that turns to mother-of-pearl white at the base, with one long bright shine, held by one thick ornate golden ring at the base."),
 'olho': (P, "The third eye of a serpent queen: one big round amber eye like a jewel, with a thin black vertical pupil, golden rings around it, set in a wide almond-shaped frame of dark wine-red scales with small golden points like sun rays."),
}
if __name__ == '__main__':
    ks = sys.argv[2].split(',') if len(sys.argv) > 2 else list(R)
    D = {k: dict(cru=1, w=512, h=512, n=8, refs=['mon/estilo-praca.png'], p=EST + R[k][1] + FIM % R[k][0]) for k in ks}; json.dump(D, open(sys.argv[1], 'w'), indent=1); print(len(D))
