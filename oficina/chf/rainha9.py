"""os humores da Rainha (furiosa, ferida, cansada, as garras que batem) e o que fica dela, a partir do corpo escolhido sem a roda. uso: rainha9.py pNN.json CORPO [chaves]"""
import json, sys
FUNDO = " The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
JEITO = "in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours"
MESMA = f"The same picture as image 1, {JEITO}: exactly the same cobra queen in exactly the same place and size, the same small golden crown with one orange gem, the same dark wine scales, the same nacre belly, the same coiled scaled body and the same tail. No wheel and no hood behind her."
BRACOS = "the same shoulders and strong arms with golden bracelets and black claws in the same place"
B = sys.argv[2]
P = {
 'furia': f"{MESMA} She has {BRACOS}. The only change: now she is furious. Both eyes are wide open and glow bright gold, the orange gem on her forehead shines, her mouth is wide open hissing with two long ivory fangs and a glowing coral-red throat, and many scales of her neck, arms and coil glow coral-red from inside like embers.",
 'ferida': f"{MESMA} She has {BRACOS}. The only change: now she is badly hurt but still proud. Long dark cracks run across her nacre belly with coral-red light shining out of them, deep pink scars cross her neck and her arms, some scales of the coil are broken and missing, one eye is closed and the other eye is half open and glows gold, her mouth is closed tight.",
 'cansada': f"{MESMA} She has {BRACOS}. The only change: now she is exhausted. Her neck bends forward and her head hangs low in front of her chest with both eyes closed and the mouth a little open, her shoulders are dropped, the colours are a little duller.",
 'bate': f"{MESMA} The only change: now she attacks with her claws. Her golden eyes are wide open and furious and her mouth is open with fangs. Her left arm on the left side of the picture still leans on the coil as in image 1, and her other arm on the right side is stretched far forward and down to the right with the golden bracelet, the big black claws slammed into the ground on the right side of her coiled body.",
 'ninho': f"No creature any more, {JEITO} as image 1. Only what is left on the ground after the queen of image 1 went back into the earth: her empty shed skin of the same dark wine scales lying in one low loose crumpled ring like an old snake skin, one of her golden bracelets lying on it, and in the middle one big shiny egg of white nacre with a few coral-red spots standing upright, glowing softly. No head, no eyes, no arms.",
}
ks = sys.argv[3].split(',') if len(sys.argv) > 3 else list(P)
json.dump({f'rainha9-{k}': dict(cru=1, w=640, h=640, n=8, refs=[B], p=P[k] + FUNDO) for k in ks}, open(sys.argv[1], 'w'), indent=1); print(len(ks))
