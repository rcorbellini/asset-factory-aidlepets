"""as doze armas: um pedaço do chefão que ainda faz o que ele faz (docs/bichinho-lore/itens/armas.md), e a espada de treino do lugar vazio. uso: armas.py pNNN.json [chaves]"""
import json, sys
from equip import EST
FIM = (" One single weapon with short, chubby, toy-like proportions, made for a small forest creature, placed on a diagonal from the lower left to the upper right, alone and centred, filling most of the picture, with a little empty space around it. No creature, no person, no hand. "
       "The background is one plain flat %s colour, completely empty: no floor, no cast shadow, no frame, no lines and no text.")
L, P = "pale lavender", "pale peach"
A = {
 'trovao': (P, "A thunder sceptre: a short thick dark-blue twisted branch from the nest of a thunder bird, whose top splits into a wide fork, and between the two prongs of the fork a big bright yellow lightning bolt is caught, with a few storm-blue feathers tied below it."),
 'vulto': (P, "A dagger of darkness: a short wide curved blade made of deep violet smoke turned solid, almost black, with soft wavy edges and one thin bright lilac light along the cutting edge, a small dark handle, and one small round lilac crystal in the guard."),
 'onda': (P, "A tide trident: a thick staff wrapped by a dark purple octopus tentacle, whose top splits into three curled tentacle prongs with rows of pale pink suckers and shiny pointed tips, with a small splash of clear blue water around the prongs."),
 'sopro': (L, "A bottled dragon breath: one big round thick glass bottle with a short neck, closed by a big cork tied with a rope and red wax, and inside it a live bright orange and yellow flame shaped like a small swirling cloud, lighting the glass from the inside."),
 'raizes': (L, "A staff of roots: a thick crooked brown wooden staff whose top curls into a big hook, with three fresh bright green leaves and one small white flower growing on the hook, a soft green glow, and at its lower end three short roots spreading like toes."),
 'gelo': (P, "An ice spear: a short thick brown wooden shaft wrapped with dark woolly fur, and a very big wide spearhead that is the tip of an ivory mammoth tusk covered in clear pale-blue ice with frost and white edges."),
 'lingua': (L, "A tongue whip: a short thick olive-green warty handle with a small golden ring, from which a long fat glossy pink tongue comes out, curving in one big S shape and ending in a wide round sticky tip."),
 'vento': (P, "A pinwheel of the griffin: a short wooden stick with a big toy pinwheel on top, made of four wide indigo and white griffin feathers bent like blades around a big round golden button, with one thin white curl of wind beside it."),
 'veneno': (L, "A desert needle: one long thin sharp scorpion stinger like a rapier, shiny dark brown shell that turns to black at the point, with one bright lime-yellow drop of venom at the point, a round guard made of a golden sun disc, and a short handle wrapped in sand-coloured cloth."),
 'mordida': (P, "A fork of the abyss: a giant fork made of dark slate-blue fish bone, whose four prongs are long crooked pale anglerfish teeth, with a thin curved stalk near the top from which hangs one small round glowing amber lantern."),
 'gosmas': (P, "A wide open round glass jar with a rope around its neck, full of glossy pale-lilac and mint jelly, and three tiny round jelly blobs peeking out over the rim of the jar, dripping a little over the glass."),
 'pisao': (L, "A colossus hammer: a very big heavy hammer head made of one carved blue-grey stone block with rounded corners, moss on the top and one bright glowing turquoise round rune on its side, tied with thick rope to a short thick wooden handle."),
 'vazia': (L, "A small simple wooden training sword for a toy: a short wide blunt blade of plain light wood, a straight crossguard and a handle wrapped in rope, with no jewel and no glow."),
}
if __name__ == '__main__':
    ks = sys.argv[2].split(',') if len(sys.argv) > 2 else list(A)
    D = {k: dict(cru=1, w=512, h=512, n=8, refs=['mon/estilo-praca.png'], p=EST + A[k][1] + FIM % A[k][0]) for k in ks}; json.dump(D, open(sys.argv[1], 'w'), indent=1); print(len(D))
