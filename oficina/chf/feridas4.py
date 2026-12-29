"""o passo ferido do Dragão: as sementes de antes somavam uma terceira pata na frente"""
import json, sys; sys.path[:0] = ['chf']
from fichas import QUEM
FUNDO = " The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
F = ("its big wing is torn: one round ragged hole near the upper edge of the wing where the pale background shows through, a curled torn strip hanging from the lower left corner of the wing, and a ragged gap in the lower right edge of the wing near the back; "
     "its eye is plain white with a small black pupil, and a few more thin glowing orange cracks run across the shoulder")
P = {'dragao-fe': dict(cru=1, w=672, h=576, n=8, refs=['chf/limpo/dragao-e.png'], p=f"The same picture as image 1, in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours: the same {QUEM['dragao']}, in exactly the same pose, the same size and the same place, with the head, the four legs, the tail and the wing exactly where they are in image 1. It keeps exactly two front legs: one planted on the ground and one lifted forward. The only change: {F}. Everything else stays identical to image 1. Nothing flies around it, no debris, no smoke, no particles." + FUNDO)}
json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
