import json
exec(open('magia/p217.py').read().split("M = dict")[0])
QT = "The sheet shows one single magic spell, a real lightning strike, as an animation in four steps standing in one row from left to right, evenly spaced, all striking the same invisible ground line near the bottom: 1) {b}; 2) {c}; 3) {e}; 4) {f}. "
NAT = "The lightning is natural storm lightning, crooked and irregular like a dry tree root, never a zigzag symbol, never an icon and never a flat sign. "
A = dict(b="one thin crooked thread of pale yellow light that falls from the very top edge of the picture to the ground, with a small spark at its foot", c="one thick crooked trunk of lightning that falls from the very top edge of the picture to the ground, with a white hot middle and bright yellow edges, and many thin crooked branches growing out to both sides, and a big spiky flash of white and yellow light where it hits the ground", e="the trunk gone dark, broken into thin separate crooked threads of yellow light in the air, with crackling yellow sparks running along the ground", f="a small dark scorch mark on the ground with a few tiny yellow sparks above it")
P = {}
P['raio-t'] = dict(cru=1, w=1536, h=704, n=6, refs=['mon/estilo-praca.png'], p=EST+QT.format(**A)+NAT+FIM.format(fundo='medium slate blue'))
P['raio-u'] = dict(cru=1, w=1536, h=704, n=6, refs=['r217/fogo4_1.png'], p="Image 1 is a pixel art sprite sheet of one magic spell in four steps in one row. Paint a new sprite sheet of another spell in exactly the same hand-pixeled art style, brush language and pixel density. "+QT.format(**A)+NAT+"No fire and no flames. "+FIM.format(fundo='medium slate blue'))
json.dump(P, open('p221.json','w'), indent=1)
