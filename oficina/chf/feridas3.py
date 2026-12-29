"""as feridas do Mamute e do Escorpião pela pose calma, com uma referência só: as placas perdidas e as rachaduras verdes têm de bater com o ferido parado, senão piscam no passo"""
import json, sys; sys.path[:0] = ['chf']
from fichas import QUEM
FUNDO = " The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
GELO = ("the ice armour is broken. All the big blue ice plates on its back and flank have fallen off and are gone: that area is now only plain dark brown-grey fur, with just two thin little splinters of blue ice left stuck in it. "
        "Only one small cracked cluster of blue ice remains, high on the shoulder right behind the ear. Three short pale cream scars cross its forehead, its eyes are red, and the tusk nearest to us is broken short with a jagged end")
VENENO = ("its black shell plates are split by thin jagged cracks that glow bright toxic green like its venom, a little bright green venom drips from the stinger and from the mouth, and its eyes are red. No orange and no yellow light anywhere")
FER = {f'mamute-f{p}': GELO for p in 'ebcd'} | {f'escorpiao-f{p}': VENENO + ('. The bulb at the tip of the tail stays small, dark and dull exactly as in image 1' if p == 'd' else '') for p in 'ebcd'}
P = {}
for k, f in FER.items():
    who, p = k.split('-f')
    P[k] = dict(cru=1, w=672, h=576, n=8, refs=[f'chf/limpo/{who}-{p}.png'], p=f"The same picture as image 1, in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours: the same {QUEM[who]}, in exactly the same pose, the same size and the same place, with the head, the legs, the tail and the body exactly where they are in image 1. The only change: {f}. Everything else stays identical to image 1. Nothing flies around it, no debris, no particles." + FUNDO)
json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
