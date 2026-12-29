"""a base escolhida da Rainha (r128 K_3) na cor dela: escamas vinho-escuras, com poucas em coral. uso: rainha7.py pNN.json"""
import json, sys
FUNDO = " The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
IGUAL = "The same picture as image 1, in exactly the same hand-pixeled art style, brush language, pixel density and thin dark navy outlines: exactly the same cobra queen with the same pose, the same face with closed eyes, the same small golden crown, the same hood with golden rim and jewels, the same nacre belly, the same strong arms with golden bracelets and black claws, the same coiled body and the same tail, every scale in exactly the same place and size."
K3, K4 = 'r128/rainha6-K_3.png', 'r128/rainha6-K_4.png'
P = {
 'M': dict(refs=[K3, K4], p=f"{IGUAL} The only change is the colour of the scales: the bright red scales of her body, neck and tail are now dark wine-purple scales like the scales of image 2, almost as dark as her face, with a dark navy lower edge and a soft plum light on top, and only some scattered scales on the coil glow coral-red like in image 2."),
 'N': dict(refs=[K3], p=f"{IGUAL} The only change is the colour of the scales: the bright red scales of her body, neck and tail are now dark wine-purple, the same dark wine colour as her face and her hood, with a dark navy lower edge and a soft plum light on top, and only some scattered scales on the front of the coil glow coral-red."),
}
json.dump({f'rainha7-{k}': dict(cru=1, w=640, h=640, n=8, refs=v['refs'], p=v['p'] + FUNDO) for k, v in P.items()}, open(sys.argv[1], 'w'), indent=1); print(len(P))
