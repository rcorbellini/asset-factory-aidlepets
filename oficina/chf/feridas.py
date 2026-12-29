"""as quatro poses feridas de cada filho (passo, prepara, golpeia, cansado), a partir da pose calma escolhida e do ferido parado. uso: feridas.py pNN.json CHAVES"""
import json, sys; sys.path[:0] = ['chf']
from fichas import POSE, QUEM
FUNDO = " The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
EXTRA = {'d': ' It is exhausted and its eyes are almost closed.', 'b': '', 'c': '', 'e': ''}
P = {}
for k in sys.argv[2].split(','):
    f = POSE[k]['f']
    for p in 'ebcd':
        P[f'{k}-f{p}'] = dict(cru=1, w=672, h=576, n=8, refs=[f'chf/limpo/{k}-{p}.png', f'chf/limpo/{k}-f.png'], p=f"The same picture as image 1, in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours: the same {QUEM[k]}, in exactly the same pose, the same place and the same size as image 1, with exactly the same limbs. The only change: now it is badly hurt with the same wounds and the same colours as the creature of image 2: {f}.{EXTRA[p]} Nothing flies around it, no debris, no particles, no fire and no smoke." + FUNDO)
json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
