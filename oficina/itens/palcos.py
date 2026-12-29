"""o fundo das duas aberturas (128 × 112 na tela, 8:7): o canto do celeiro onde a chocadeira fica e o balcão da máquina de cápsulas. Escuros e calmos no meio, onde a coisa acontece. uso: palcos.py pNNN.json"""
import json, sys
EST = "Pixel art background for a 16-bit role-playing game, painted in the warm rich style of the reference picture: clean pixel clusters, soft hand-made shapes, deep purple-blue shadows and golden light. "
FIM = " Seen straight from the front, like a small theatre stage. The whole centre of the picture is dark, calm and completely empty, with nothing standing there. Low contrast, dim evening light, few details, all of them near the left and right edges. No creature, no person, no face, no egg, no machine, no text and no frame."
D = {
 'palco-ovo': EST + "The inside of a cosy old wooden barn at dusk: a dark wall of wide old planks, one small window with a deep blue starry sky in the upper left corner, a stack of golden hay bales at the left edge, a wooden shelf with jars, a rope and a folded patchwork blanket at the right edge, thin straw scattered on the dark wooden floor that fills the lowest quarter of the picture." + FIM,
 'palco-capsula': EST + "The inside of a cosy little toy stall at a village fair in the evening: a dark wall of plum-coloured planks, a string of small colourful paper flags hanging along the very top, shelves with little wooden boxes, balls and toys in soft shadow at the left and right edges, two small warm paper lanterns in the upper corners, and a wide plain dark wooden counter that fills the lowest quarter of the picture." + FIM,
}
json.dump({k: dict(cru=1, w=768, h=672, n=8, refs=['mon/estilo-praca.png'], p=v) for k, v in D.items()}, open(sys.argv[1], 'w'), indent=1); print(list(D))
