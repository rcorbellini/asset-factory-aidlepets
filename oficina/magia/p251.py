"""o ícone do talento Corpo a corpo (29/12/2026): três ideias, no pedido dos ícones (p229.py). uso: magia/p251.py"""
import json
B = json.load(open('p229.json'))['guarda_arcana']; A, D = B['p'].split('one tall shield of dark metal with a glowing violet crystal in the middle')
U = {
 'corpo_a_corpo_testas': "two big ram heads seen from the side, one on the left and one on the right, pushing hard forehead against forehead, with thick curled horns, and one short bright yellow spark exactly where they touch",
 'corpo_a_corpo_patas': "two big round furry paws, a brown one coming from the lower left and a grey one coming from the upper right, locked together in a tight wrestling grip in the middle, with short white claws and three short bright yellow sparks around the grip",
 'corpo_a_corpo_bichos': "two chubby round armadillo shells pressed hard against each other, a brown one on the left and a grey one on the right, squashed flat where they touch, with one short bright yellow spark above the contact line",
}
json.dump({k: {**B, 'p': A + v + D} for k, v in U.items()}, open('p251.json', 'w'), indent=1); print(len(U))
