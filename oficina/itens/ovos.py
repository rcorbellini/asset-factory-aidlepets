"""o que choca e o que sorteia: o ovo (a casca e as pintas trocam de cor), a cápsula, o armário e a redoma da chocadeira e a máquina de cápsulas (docs/bichinho-lore/itens/chocadeira.md). uso: ovos.py pNNN.json [chaves]"""
import json, sys
from equip import EST
FIM = (" One single object, alone and centred, filling most of the picture, with a little empty space around it. No creature, no person, no hand. "
       "The background is one plain flat %s colour, completely empty: no floor, no cast shadow, no frame, no lines and no text.")
L, P, S = "pale lavender", "pale peach", "dark slate blue"
A = {
 'ovo': (P, "One big egg standing upright, seen from the front, narrower at the top. The shell is plain matte light grey, almost white, with soft cool grey shading on the lower right, and on it six round bright emerald green spots of different sizes, well apart from each other."),
 'capsula': (P, "One round toy capsule from a capsule machine, closed: the upper half is shiny bright emerald green plastic, the lower half is plain cream-white plastic, with a dark seam in the middle and one long white shine on the upper left."),
 'armario': (P, "An egg incubator without its glass cover: a wide low warm brown wooden cabinet with golden metal corners, one round window in the middle of its front with a small glowing orange lamp flame inside, and on top of the cabinet one wide shallow round nest of golden straw, empty, inside a thin golden ring."),
 'redoma': (S, "One big empty bell-shaped glass dome, a glass cloche, seen from the front: very clear thin glass with a bright pale blue outline, one long curved white reflection on the left side and a short one on the right, a thin golden ring at the bottom and one small round golden knob on top. There is nothing inside it."),
 'maquina': (P, "A capsule toy vending machine, a gumball machine: one big round clear glass globe full of round toy capsules of many colours (red, blue, yellow, green, purple, each one half white), a golden ring under it, a sturdy bright red enamelled base with one round golden crank handle in the middle of the front and one small dark opening below it, and a small red round lid on top of the globe."),
}
if __name__ == '__main__':
    ks = sys.argv[2].split(',') if len(sys.argv) > 2 else list(A)
    D = {k: dict(cru=1, w=576, h=576, n=8, refs=['mon/estilo-praca.png'], p=EST + A[k][1] + FIM % A[k][0]) for k in ks}; json.dump(D, open(sys.argv[1], 'w'), indent=1); print(len(D))
