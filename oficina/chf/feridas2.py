"""as feridas que o gerador trocou de pose (copiava a do ferido parado): agora com uma referência só, a pose calma, e a ferida dita em palavras"""
import json, sys; sys.path[:0] = ['chf']
from fichas import QUEM
FUNDO = " The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
FER = {
 'grifo-fd': 'its wings and its fur are damaged after a long fight: ragged gaps where several indigo feathers are missing in the wings lying on the floor, a few loose torn feathers, small dark scratches on the golden body and one thin scar over the closed eye',
 'avetrovao-fd': 'its wings are damaged after a long fight: ragged holes and torn feathers along the lower edge of both hanging wings, a few small scratches on the blue body and one thin red scar over the eye',
 'avetrovao-fb': 'its wings are damaged after a long fight: ragged holes and torn feathers in the left wing, a few feathers missing in the right wing, a few small scratches on the blue body and one thin red scar over the eye',
 'dragao-fd': 'its body is damaged after a long fight: the wings have several torn holes, pieces of its charcoal crust have fallen off showing glowing orange embers underneath, and the tip of one horn is broken',
}
P = {}
for k, f in FER.items():
    who, p = k.split('-f')
    P[k] = dict(cru=1, w=672, h=576, n=8, refs=[f'chf/limpo/{who}-{p}.png'], p=f"The same picture as image 1, in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours: the same {QUEM[who]}, in exactly the same pose, the same size and the same place, with the head, the legs, the tail and the wings exactly where they are in image 1. The only change: {f}. Everything else stays identical to image 1." + FUNDO)
json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
