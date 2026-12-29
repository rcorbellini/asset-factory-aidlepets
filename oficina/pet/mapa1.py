"""prova: o mapa das partes em cor chapada, a partir da pintura (para achar os ossos sozinho)"""
import json
BASE = ("Image 1 turned into a flat colour part map for an animator. Exactly the same creature, in exactly the same pose, the same size and the same place on the canvas as image 1, with exactly the same silhouette, "
        "but every part is now filled with one single pure flat colour, with no shading, no texture, no outline, no gradient and no face drawing: {partes}. The background is pure black. Hard clean edges between the parts. No text.")
P = {
 'caramelo': ('r152/caramelo_2.png', 'the whole head with the muzzle is pure red, the ears are pure magenta, the two eyes are pure white, the scarf is pure cyan, the body is pure green, the tail is pure yellow, the front legs are pure blue, the hind legs are pure orange'),
 'guara': ('r152/guara_3.png', 'the whole head with the muzzle is pure red, the ears are pure magenta, the two eyes are pure white, the scarf is pure cyan, the body is pure green, the tail is pure yellow, the front legs are pure blue, the hind legs are pure orange'),
 'mico': ('r152/mico_3.png', 'the whole head with the hair is pure red, the ears are pure magenta, the two eyes are pure white, the scarf is pure cyan, the body is pure green, the tail is pure yellow, the two arms are pure blue, the two legs are pure orange'),
 'tucano': ('r152/tucano_2.png', 'the whole head is pure red, the beak is pure magenta, the two eyes are pure white, the scarf is pure cyan, the body is pure green, the tail is pure yellow, the wings are pure blue, the two legs are pure orange'),
 'jiboia': ('r152/jiboia_2.png', 'the whole head is pure red, the two leaves on the head are pure magenta, the two eyes are pure white, the scarf is pure cyan, the body is pure green, the tail is pure yellow, the two arms are pure blue'),
}
json.dump({k: dict(cru=1, w=640, h=640, n=6, refs=[f], p=BASE.format(partes=t)) for k, (f, t) in P.items()}, open('p153.json', 'w'), ensure_ascii=False, indent=1)
