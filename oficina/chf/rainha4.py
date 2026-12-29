"""a Rainha das Doze, quarta volta: a composição com os pescoços dos filhos (prova) e o corpo sozinho com os braços pousados. uso: rainha4.py pNN.json"""
import json, sys
from PIL import Image
q = Image.open('r102/rainha3-F_33.png').convert('RGB'); bg = q.getpixel((8, 8)); cv = Image.new('RGB', (896, 704), bg); cv.paste(q, (110, 56)); cv.save('chf/ref-rainha-larga.png')
FUNDO = " The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
JEITO = "in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours as image 1"
P = {
 'G': dict(cru=1, w=896, h=704, n=8, refs=['chf/ref-rainha-larga.png', 'r104/dragao_53.png'], p=f"The same cobra queen of image 1, {JEITO}, the same body, the same hood with twelve jewels, the same face and the same pose. Now three more long thick serpent necks with the same wine-red scales and golden rings rise from inside her coiled body: the biggest one rises on the right side, curves forward and ends in the big head of the horned dragon of image 2, looking to the right with its mouth a little open; two smaller ones rise behind her on the left side, one ends in the round purple head of an octopus with one golden eye, the other hangs low and ends in the sleeping head of an old tree with green leaves. All of them belong to the same body, like the heads of a hydra." + FUNDO),
 'H': dict(cru=1, w=640, h=640, n=8, refs=['r102/rainha3-F_33.png'], p=f"The same cobra queen of image 1, {JEITO}, exactly the same creature, the same coiled body, the same golden rimmed hood with exactly twelve jewels in golden points, the same nacre belly, now with her eyes calmly closed and with both long thin arms lowered, the long dark curved claws resting on the front ring of her coiled body, like a queen sitting on her throne." + FUNDO),
 'I': dict(cru=1, w=640, h=640, n=8, refs=['r102/rainha3-F_33.png'], p=f"The same cobra queen of image 1, {JEITO}, exactly the same creature, the same golden rimmed hood with exactly twelve jewels in golden points, the same nacre belly, now without arms, her body coiled in two complete rings, one on top of the other, her eyes calmly closed." + FUNDO),
}
json.dump({f'rainha4-{k}': v for k, v in P.items()}, open(sys.argv[1], 'w'), indent=1); print(len(P))
