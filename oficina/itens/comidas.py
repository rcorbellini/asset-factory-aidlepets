"""as comidas, os remédios e os elixires, cada um com a silhueta dele. uso: comidas.py pNNN.json [chaves]"""
import json, sys
from equip import EST
FIM = (" One single thing, alone and centred, filling most of the picture, with a little empty space around it. It looks delicious and simple, with one strong clear shape. No creature, no person, no hand, no face. "
       "The background is one plain flat %s colour, completely empty: no table, no floor, no cast shadow, no frame, no lines and no text.")
L, P = "pale lavender", "pale peach"
C = {
 'racao': (P, "A small round blue-grey pet bowl seen from the front and slightly from above, heaped with plain round brown kibble."),
 'biscoito': (L, "One big round golden-brown cookie seen from the front, thick and slightly uneven, with big dark chocolate chips placed like an animal paw print: one large chip in the middle and four smaller chips above it."),
 'pimenta': (L, "One plump bright red chilli pepper on a diagonal, curved, pointed at the lower left, with a short green stem at the upper right and one long white shine."),
 'alga': (P, "A small bunch of three wide wavy sea-green seaweed leaves growing up from one point at the bottom, wet and shiny, with a few round air bubbles in the leaves."),
 'fruta': (L, "One round shiny red woodland fruit like an apple, with a short brown stem, one big green leaf and one white shine."),
 'mel': (L, "A small round clay pot full of golden honey, with a wide open mouth, thick honey dripping over the rim, and a short wooden honey dipper standing in it."),
 'amora': (P, "One big ripe purple blackberry made of large round shiny drops, pointed at the bottom, with a small crown of green leaves on top."),
 'castanha': (P, "One big round glossy brown chestnut with a pointed top, a wide pale beige base and one long warm shine."),
 'iguaria': (L, "One tall slice of layered sponge cake seen from the side in three-quarter view, golden sponge with thick white cream between the layers, white cream on top and one big shiny red strawberry."),
 'pimenta_dragao': (P, "One plump deep magenta chilli pepper on a diagonal, curved like a small dragon tail, covered with a few big pointed scales, with a dark green stem at the upper right, and its lower left tip on fire with a bright orange and yellow flame."),
 'alga_lunar': (P, "A small bunch of three wide wavy pale silver-blue seaweed leaves growing up from one point, softly glowing like moonlight, with one small bright crescent moon shape resting between the leaves."),
 'fruta_estrela': (L, "One plump bright yellow star fruit seen from the front, a rounded five-pointed star with soft thick points, a paler yellow star inside, one white shine and one small green leaf on top."),
 'mel_trovao': (P, "A small round clay pot painted storm-blue, full of glowing electric-blue honey, with a wide open mouth, thick blue honey dripping over the rim, and one bright yellow lightning bolt painted on the front of the pot."),
 'amora_noite': (P, "One big berry made of large round shiny drops, dark midnight blue almost black, with a few drops that shine like small pale yellow stars, pointed at the bottom, with a small crown of dark teal leaves on top."),
 'castanha_ferro': (P, "One big round chestnut made of polished dark grey iron with a pointed top, one row of small round rivets around its wide base, one clean white shine and one small rusty orange spot."),
 'bolo': (P, "A small round birthday cake seen from the front and slightly from above, thick pink cream dripping over golden sponge, big round colourful sprinkles, and one single blue striped candle with a bright flame on top."),
 'nectar': (P, "One round glass flask with a short neck, full of bright glowing golden nectar with a few light bubbles, closed by a small golden stopper shaped like a flower bud, with a thin golden ring around its neck."),
 'guarana': (P, "One small tall glass full of bubbly amber soda with ice, with a red and white striped straw, and on the rim of the glass one red guarana fruit split open, showing one round black seed with a white ring like an eye."),
 'acai': (P, "A round bowl made of half a brown coconut shell, heaped with thick smooth deep purple acai cream, topped with three round slices of banana, golden granola and one short wooden spoon."),
 'remedio': (P, "One big medicine capsule on a diagonal, half bright red and half cream white, glossy, with one long white shine and a thin dark line in the middle."),
 'remedio_forte': (P, "One short wide medicine bottle made of deep red glass, closed by a brown cork, with a wide cream paper label with one big red cross on it."),
 'tonico': (L, "One round glass flask with a short neck, full of sweet pink tonic with light bubbles, closed by a brown cork, with one small red heart-shaped paper tag tied to its neck with string."),
 'elixir': (L, "One perfectly round glass flask with a very long thin neck, and inside it hot orange liquid and cold blue liquid that swirl around each other in one big letter S, never mixing, closed by a golden stopper with a thick golden ring around the neck."),
 'molde': (P, "One gourd-shaped glass flask made of two round bubbles, a small one above a big one, with a very narrow waist between them, full of smooth terracotta-orange liquid clay, closed by a golden stopper with a thick golden ring around the neck."),
 'esquecimento': (P, "One tall narrow straight glass vial with flat sides, with deep lilac liquid at the bottom that turns into pale swirling mist that rises and fades to clear glass near the top, closed by a golden stopper with a thick golden ring around the neck."),
}
if __name__ == '__main__':
    ks = sys.argv[2].split(',') if len(sys.argv) > 2 else list(C)
    D = {k: dict(cru=1, w=512, h=512, n=8, refs=['mon/estilo-praca.png'], p=EST + C[k][1] + FIM % C[k][0]) for k in ks}; json.dump(D, open(sys.argv[1], 'w'), indent=1); print(len(D))
