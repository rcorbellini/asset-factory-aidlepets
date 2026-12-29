"""a Rainha das Doze, terceira volta: o capelo é a coroa (doze pontas com as joias dos filhos na borda). uso: rainha3.py pNN.json"""
import json, sys
sys.path.insert(0, '.')
from chf.rainha2 import EST
FIM = (" Not human at all: a serpent body, no muscles, no breasts, no hair. Seen from a slightly high three-quarter view, turned to the right. The whole creature is visible, centred, with empty space around it. Elegant, ancient, majestic and dangerous, the mother of all monsters. "
       "The background is one plain flat pale lavender colour, empty, with no floor, no cast shadow, no frame and no lines. No text, no letters, no user interface.")
CORPO = "Her thick dark wine-red serpent body is coiled in two heavy rings on the ground like a throne, large smooth scales with coral pink light on the upper edges, the thin tail tip curling up behind on the left. Her front rises upright in a proud S curve, covered in wide glowing mother-of-pearl belly plates. "
CABECA = "Her large long noble dragon-serpent head is in the middle of the hood, looking to the right with calm closed eyes, and on her forehead a small golden diadem holds one big glowing amber eye. "
D = {
 'E': "A colossal cobra queen. " + CORPO + "Behind her head a huge round cobra hood opens like a rising sun, dark wine-red inside, and its thick golden rim is her crown: twelve long golden spikes radiate from the rim all around, each spike tipped with a big round shining jewel of a different colour. " + CABECA + "Two long thin arms with very long dark curved claws rest on the front ring.",
 'F': "A colossal cobra queen. " + CORPO + "Behind her head a huge wide cobra hood opens like a peacock fan, dark wine-red with thin golden ribs, each rib ending above the edge as a golden crown point tipped with a big round shining jewel of a different colour, twelve points in all. " + CABECA + "Two long thin arms with very long dark curved claws are half raised at her sides.",
}
if __name__ == '__main__':
    P = {f'rainha3-{k}': dict(cru=1, w=640, h=640, n=8, refs=['mon/estilo-praca.png'], p=EST + t + FIM) for k, t in D.items()}
    json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
