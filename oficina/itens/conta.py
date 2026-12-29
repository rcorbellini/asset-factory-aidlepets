"""os berrantes, as trombetas e os baús do ateliê (docs/bichinho-lore/itens/berrantes.md e trombeta.md). uso: conta.py pNNN.json [chaves]"""
import json, sys
from equip import EST
FIM = (" One single object, alone and centred, filling most of the picture, with a little empty space around it. No creature, no person, no hand. "
       "The background is one plain flat %s colour, completely empty: no floor, no cast shadow, no frame, no lines and no text.")
L, P = "pale lavender", "pale peach"
CHIFRE = "A blowing horn: one single thick curved cattle horn shaped like a wide crescent, with its narrow mouthpiece at the lower left and its wide open round mouth at the upper right, "
TROMB = "A long straight hunting trumpet made from one horn, on a diagonal from the lower left to the upper right, with a narrow mouthpiece at the lower left and a very wide flared shiny golden bell at the upper right, "
FITA = " A ribbon is tied in a knot around its middle, with two hanging ends, one bright red and one bright blue."
BAU = " One single closed treasure chest, seen from the front and slightly from above, wide and squat, with a dark seam between the lid and the box and a lock in the middle of the front."
C = {
 'berrante': (P, CHIFRE + "made of cream-white ivory with soft brown lines near the tip, with a thick bright golden mouthpiece and a thin golden rim around the open mouth."),
 'berrante_reforco': (P, CHIFRE + "made of dark blue-grey iron plates like the gate of a wall, with one very wide orange bronze band with round rivets around its middle and a bronze mouthpiece."),
 'berrante_comando': (P, CHIFRE + "painted bright crimson red like a war banner, with a golden mouthpiece, and one big golden tassel that hangs from its middle on a short golden cord."),
 'berrante_rancho': (P, CHIFRE + "carved from warm brown walnut wood with visible grain, with a dark iron mouthpiece, and one thick braided yellow straw strap that makes a big arc above the horn, from one end to the other."),
 'trombeta': (L, TROMB + "the horn is warm honey-orange with soft brown stripes." + FITA),
 'trombeta_filhos': (P, TROMB + "the horn is polished pale blue steel with three thick rings around it." + FITA),
 'trombeta_chefes': (P, TROMB + "the horn is deep royal purple with one big round golden sun emblem on its side and golden rings." + FITA),
 'bau-60': (L, "The simplest chest: plain light brown wooden planks with two plain dark iron bands and a small iron lock, with a flat lid." + BAU),
 'bau-80': (L, "A neat chest: warm brown wooden planks with two polished iron bands, a flat lid, and one wide pink ribbon that goes around the box." + BAU),
 'bau-100': (L, "A fine chest: warm brown polished wood with a rounded lid, golden bands with rivets, a golden lock, and one wide pink ribbon that goes around the box." + BAU),
 'bau-120': (L, "A noble chest: dark wine-red lacquered wood with a high rounded lid, silver corners and silver bands, and one big bright blue ribbon tied in a bow on top of the lid." + BAU),
 'bau-140': (P, "A royal chest: quilted purple velvet with small golden buttons, a very high domed lid, a thick ornate golden frame on every edge, and one big round turquoise gem in the golden lock." + BAU),
 'papel': (L, "One sheet of thick cream-coloured old paper seen from the front, almost square, slightly curled, with darker worn edges, the lower right corner folded, closed with one round red wax seal on the lower right corner; the paper is blank, with nothing drawn or written on it."),
}
if __name__ == '__main__':
    ks = sys.argv[2].split(',') if len(sys.argv) > 2 else list(C)
    D = {k: dict(cru=1, w=512, h=512, n=8, refs=['mon/estilo-praca.png'], p=EST + C[k][1] + FIM % C[k][0]) for k in ks}; json.dump(D, open(sys.argv[1], 'w'), indent=1); print(len(D))
