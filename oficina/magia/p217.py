import json
EST = "Video game visual effects sprite sheet painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1: chunky clustered shapes in three tones, muted hazy colours with one saturated glowing accent, crisp hard pixel edges, no blur and no gradients. "
SEIS = "The sheet shows one single magic spell, {nome}, as an animation in six steps in two rows of three, evenly spaced, every step standing on the same invisible ground line of its row: 1) {a}; 2) {b}; 3) {c}; 4) {d}; 5) {e}; 6) {f}. "
QUATRO = "The sheet shows one single magic spell, {nome}, as an animation in four steps standing in one row from left to right, evenly spaced, all standing on the same invisible ground line: 1) {b}; 2) {c}; 3) {e}; 4) {f}. "
FIM = "Only the effect itself, no character, no creature, no person, no hands. The background is one plain flat {fundo} colour, empty, with no floor, no shadows, no frames, no lines between the steps. No text, no letters, no numbers."
M = dict(nome="a pillar of fire that bursts out of the ground", a="a small glowing orange crack in the ground with two tiny flames", b="flames leaping up half high, wide at the bottom", c="a tall twisting pillar of fire, wide at the foot, bright yellow-white in the middle and orange and red outside, crowned by several curling tongues of flame", d="the same tall pillar of fire twisted to the other side, with other tongues of flame at the top", e="the pillar breaking into separate curling flames with dark smoke rolling between them", f="a few embers and one low wisp of dark smoke over a black scorch mark")
P = {}
P['fogo6'] = dict(cru=1, w=1248, h=832, n=6, refs=['mon/estilo-praca.png'], p=EST+SEIS.format(**M)+FIM.format(fundo='pale lavender'))
P['fogo4'] = dict(cru=1, w=1536, h=512, n=6, refs=['mon/estilo-praca.png'], p=EST+QUATRO.format(**M)+FIM.format(fundo='pale lavender'))
json.dump(P, open('p217.json','w'), indent=1)
