"""o ícone do Corpo a corpo, segunda volta: os dois carneiros de testa colada (o contrário da águia do Olho de águia). uso: magia/p255.py"""
import json
B = json.load(open('p229.json'))['guarda_arcana']; A, D = B['p'].split('one tall shield of dark metal with a glowing violet crystal in the middle')
U = {
 'corpo_a_corpo': "two rams butting heads in a fight, seen from the side, both heads lowered, forehead pressed hard against forehead with no gap at all between them, so that the two heads and their two big thick curled horns make one single wide shape like an arch in the middle of the icon; the left ram is dark brown and the right ram is pale grey; one short bright yellow starburst right above the place where the two foreheads touch",
 'corpo_a_corpo_chifres': "two big thick curled ram horns locked together, one brown on the left and one pale grey on the right, pressed against each other in the middle so that they make one single shape, with one short bright yellow starburst exactly where they hit",
}
json.dump({k: {**B, 'p': A + v + D} for k, v in U.items()}, open('p255.json', 'w'), indent=1); print(len(U))
