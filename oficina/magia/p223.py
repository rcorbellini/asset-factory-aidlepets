import json
exec(open('magia/p217.py').read().split("M = dict")[0])
QT = "The sheet shows one single magic spell, a real lightning strike in a storm, as an animation in four steps standing in one row from left to right, evenly spaced, all striking the same invisible ground line near the bottom: 1) {b}; 2) {c}; 3) {e}; 4) {f}. "
NAT = "It is only light and electricity: no tree, no wood, no roots, no plants, no symbol, no icon, no flat zigzag sign. "
A = dict(b="one thin crooked line of pale yellow light that falls from the very top edge of the picture to the ground, with a small spark where it lands", c="one very thick crooked bolt of lightning that falls from the very top edge of the picture to the ground, with a white hot middle and bright yellow edges, splitting on its way down into several thinner crooked yellow bolts to the left and to the right, and a big spiky flash of white and yellow light where it hits the ground", e="the bolt has gone out and only short separate pieces of thin crooked yellow light float in the air, while yellow electric arcs jump along the ground", f="a small dark scorch mark on the ground with a few tiny yellow sparks above it")
P = {}
P['raio-v'] = dict(cru=1, w=1536, h=704, n=6, refs=['mon/estilo-praca.png'], p=EST+QT.format(**A)+NAT+FIM.format(fundo='medium slate blue'))
json.dump(P, open('p223.json','w'), indent=1)
