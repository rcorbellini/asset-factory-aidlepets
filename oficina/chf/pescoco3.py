"""o pescoço da frente da Rainha em S, pintado por cima do guia (`pescoco_guia.py`). uso: pescoco3.py pNN.json"""
import json, sys
FUNDO = " Only the neck and the head are in the picture, no body, no legs, no wings, no arms. The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
JEITO = "in the same hand-pixeled 16-bit art style, brush language, pixel density and thin dark navy outlines as the dragon head of image 1"
TXT = f"Finish the picture of image 1. The dragon head and the golden collar stay exactly as they are, in the same place and size. The neck in image 1 is only a flat rough sketch: paint it now as a finished thick powerful serpent neck, {JEITO}, following exactly the same curve, the same width and the same position as in the sketch of image 1: clear rows of big overlapping scales on its back in the same dark wine-purple colour, the same dark navy edges and the same soft light as the scaled body of the queen in image 2, and wide curved pearly nacre plates like her belly in image 2, with pale blue and lilac shadows, on its belly side, with volume and light coming from the upper left, and a wide shiny golden ring near the bottom like her golden bracelets."
B = 'r130/rainha7-M_3.png'
P = {j: TXT for j in ('calmo', 'bote', 'caido')}
json.dump({f'pesc4-{j}': dict(cru=1, w=640, h=640, n=8, refs=[f'chf/ref/pesc-guia-{j}.png', B], p=v + FUNDO) for j, v in P.items()}, open(sys.argv[1], 'w'), indent=1); print(len(P))
