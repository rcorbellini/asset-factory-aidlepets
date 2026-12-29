"""a terceira volta dos dez: a Casca sem o bicho dentro. uso: unicos_novos3.py pNNN.json"""
import json, sys
from equip import EST, PATA
from unicos import A, FIM
U = {
 'casca_tartaruga': ("pale lavender", "One paw mitten of thick brown leather standing upright, seen from the back, with three short round leather bumps on the top instead of fingers and a wide leather cuff below, and over the back of the paw one big round domed shield that covers almost the whole mitten, made of smooth dark teal hexagon plates with darker seams and a thick cream rim, held by two leather straps, with one small cluster of bright red and pink coral growing on the upper edge of the dome."),
 'casca_tartaruga_b': ("pale lavender", "One round domed forearm shield seen from the front, a little from the left: an empty tortoiseshell dome of big smooth dark teal hexagon plates with darker seams and a very thick cream rim all around, with two wide brown leather straps with iron buckles that stick out at the left and at the right side, and one small cluster of bright red and pink coral growing on the very top of the dome. It is only a shield, an empty object."),
}
if __name__ == '__main__':
    json.dump({k: dict(cru=1, w=512, h=512, n=8, refs=['mon/estilo-praca.png'], p=EST + PATA + A + U[k][1] + FIM % U[k][0]) for k in U}, open(sys.argv[1], 'w'), indent=1); print(len(U))
