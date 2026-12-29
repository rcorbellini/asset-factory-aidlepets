import json
from mon.golpes import folha
G = {
 'mordida': ('azul', "a ghostly animal bite: an upper row and a lower row of long sharp pointed white fangs like the jaws of a crocodile, triangular teeth only, without any head, gums or lips", "the two rows of pointed fangs wide open and far apart, small", "the two rows of pointed fangs big and half closed", "the two rows of pointed fangs locked together in a zigzag with a small white spark", "only a few broken white triangular chips flying apart"),
 'garra': ('azul', "a monster claw swipe: exactly three thick parallel curved slash marks side by side, going diagonally down to the right", "three short thin parallel slashes just starting at the top", "three long thick parallel bright white slashes at full size with a pale yellow edge", "the three parallel slashes getting thinner and broken in the middle", "only thin broken bits of the three slashes"),
}
P = {'g_' + k: dict(cru=1, w=1280, h=320, n=6, refs=['mon/estilo-praca.png'], p=folha(v[1], *v[2:6], v[0])) for k, v in G.items()}
json.dump(P, open('p91.json', 'w'), ensure_ascii=False, indent=1)
