"""a Rainha das Doze, quinta volta: a base com peso (duas voltas grossas de escama) e os braços fortes, sem mexer no rosto, na roda nem nas joias. uso: rainha6.py pNN.json"""
import json, sys
FUNDO = " The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
JEITO = "in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours as image 1"
IGUAL = f"The same picture as image 1, {JEITO}: exactly the same cobra queen with the same face, the same small golden crown, the same big round hood with golden rim, golden ribs and exactly twelve jewels in golden points, and the same nacre belly, all in exactly the same place and size."
VOLTAS = "the thin smooth ring at the bottom is gone. Her body now rests on two huge heavy coils of serpent body stacked on each other, very thick like a giant python, the lower coil wide and the upper coil a little smaller, both covered with clear rows of big overlapping diamond-shaped wine-red scales, every scale with a dark lower edge and a soft pink light on top, a few scales glowing coral-red, and the pointed end of the tail curls up on the left side"
BRACOS = "her two arms are now strong and regal: broad scaled shoulders, thick muscular forearms, one wide golden bracelet on each wrist, and big hands with long curved black claws resting on the upper coil"
I, H, F = 'r105/rainha4-I_64.png', 'r105/rainha4-H_64.png', 'r102/rainha3-F_36.png'
P = {
 'J': dict(refs=[I], p=f"{IGUAL} The only change: {VOLTAS}. She has no arms."),
 'K': dict(refs=[H], p=f"{IGUAL} The only changes: {VOLTAS}; and {BRACOS}."),
 'L': dict(refs=[H, F], p=f"{IGUAL} The only changes: {VOLTAS}, like the scaled body of image 2; and {BRACOS}, like the shoulders and arms of image 2."),
}
json.dump({f'rainha6-{k}': dict(cru=1, w=640, h=640, n=8, refs=v['refs'], p=v['p'] + FUNDO) for k, v in P.items()}, open(sys.argv[1], 'w'), indent=1); print(len(P))
