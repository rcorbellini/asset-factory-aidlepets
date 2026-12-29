"""os humores da Rainha sem os braços (o dono, 26/12/2026: "não fica melhor sem eles?") e o que fica dela no chão. uso: rainha10.py pNN.json CORPO [chaves]"""
import json, sys
FUNDO = " The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
JEITO = "in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours"
MESMA = f"The same picture as image 1, {JEITO}: exactly the same cobra queen in exactly the same place and size, the same small golden crown with one orange gem, the same dark wine diamond scales, the same white nacre belly plates and the same big round coil. She is a pure giant snake with no arms, no shoulders and no hands."
B = sys.argv[2]
P = {
 'furia': f"{MESMA} The only change: now she is furious. Both eyes are wide open and glow bright gold, the orange gem on her forehead shines, her mouth is wide open hissing with short ivory fangs and a glowing coral-red throat, and many scales along her neck and all around the coil glow orange-red from inside like embers, with a warm orange rim light on the edges of her neck and of the coil.",
 'ferida': f"{MESMA} The only change: now she is badly hurt but still proud. Long dark cracks run across her nacre belly with coral-red light shining out of them, deep pink scars cross her neck, some scales of the coil are broken and missing with pink flesh under them, both eyes are half closed and glow gold with a red scar over one of them, her mouth is closed tight.",
 'cansada': f"{MESMA} The only change: now she is exhausted. Her head hangs lower in front of her chest with both eyes closed and the mouth a little open.",
 'ninho': f"No creature any more, {JEITO} as image 1. Only what is left on the ground after the queen of image 1 went back into the earth: her empty shed skin of the same dark wine diamond scales lying in one low loose crumpled ring like an old snake skin, her small golden crown with the orange gem of image 1 lying tilted on the front of the ring, and in the middle one big shiny egg of white nacre with a few coral-red spots standing upright. No head, no eyes, no arms, no bracelets.",
}
ks = sys.argv[3].split(',') if len(sys.argv) > 3 else list(P)
json.dump({f'rainha10-{k}': dict(cru=1, w=640, h=640, n=8, refs=[B], p=P[k] + FUNDO) for k in ks}, open(sys.argv[1], 'w'), indent=1); print(len(ks))
