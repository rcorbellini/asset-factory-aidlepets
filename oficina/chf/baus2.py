"""os baús que são de todos (a Reunião, a Hora dos Chefes e a Ruptura) e o ouro da pilha. uso: baus2.py pNN.json"""
import json, sys; sys.path[:0] = ['.', 'chf']
from baus1 import EST, FIM
B = {
 'bau-reuniao': "A royal gift chest from a serpent queen: dark wine-red wood and scales, a stepped lid in three levels, thick white mother-of-pearl corners and bands, a small white mother-of-pearl crown with one coral-red gem on top of the lid, and on the front of the box three big round wax seals side by side: a grey one, a green one and a red one.",
 'bau-hora': "The treasure chest of the hour of the twelve bosses: dark navy blue iron and dark wood, thick golden corners, and in the middle of the front, instead of a lock, one very big round golden clock face with two black hands and twelve small dots, and a small golden bell on top of the lid.",
 'bau-ruptura': "A treasure chest broken by a rift: heavy dark purple-black stone box and lid split by jagged glowing lilac cracks, small sharp lilac crystals growing out of the cracks and from the top corners, and the lock is a glowing lilac crystal.",
}
O = " Small, alone and centred, occupying about two thirds of the picture, with empty space around it. The background is one plain flat pale lavender colour, with no floor, no cast shadow, no frame and no text."
EO = EST.replace('treasure chest sprite', 'treasure prop sprite')
P = {k: dict(cru=1, w=448, h=384, n=8, refs=['mon/estilo-praca.png'], p=EST + t + FIM) for k, t in B.items()}
P['ouro-monte'] = dict(cru=1, w=448, h=384, n=8, refs=['mon/estilo-praca.png'], p=EO + "A wide heap of golden coins, like a small hill, with a few big gems, one red, one blue and one green, and a golden goblet stuck in it. No chest and no box." + O)
P['ouro-pouco'] = dict(cru=1, w=448, h=384, n=8, refs=['mon/estilo-praca.png'], p=EO + "A small low pile of golden coins with one red gem on it and three loose coins in front. No chest and no box." + O)
if __name__ == '__main__': json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
