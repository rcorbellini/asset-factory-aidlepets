"""o que faltou: os dois combos que sobraram, a cratera, as ondas do grito e os ícones dos sete poderes."""
import json
BASE = ("Video game visual effects sprite sheet painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1: chunky clustered shapes in three tones, "
        "muted hazy colours with one saturated glowing accent, crisp hard pixel edges, no blur and no gradients. ")
FIM = " Only the effect itself, no character, no creature, no animal, no person, no hands. The background is one plain flat {f} colour, empty, with no floor, no cast shadows, no frames, no lines between the steps. No text, no letters, no numbers."
GRADE = ("The sheet shows one single big magic spell, {n}, as an animation in four steps in two rows of two, with wide empty gaps between them. All four steps have the same width, and the two steps of a row stand on the same "
         "invisible ground line. {q} Every step is wide and rich, seen slightly from above as in a role-playing game, with a clean readable outline and clear three-tone cel shading lit from the upper left.")
def combo(n, q, f): return {"cru": 1, "w": 1152, "h": 1024, "n": 6, "refs": ["mon/estilo-praca.png"], "p": BASE + GRADE.format(n=n, q=q) + FIM.format(f=f)}
P = {}
P['combo-raio+raio'] = combo('two lightning bolts that strike the same place', (
    "Upper left: two thin crooked yellow lightning bolts with dark brown outlines coming down side by side from above. Upper right: two thick crooked golden yellow lightning bolts, white hot in the middle, crossing each other and hitting the ground "
    "together in one wide spiky white and yellow burst. Lower left: the same double strike with the two bolts crooked in another way and more yellow arcs jumping along the ground. Lower right: a wide dark scorch mark with short yellow arcs and thin grey smoke."), 'medium slate blue')
P['combo-neutro'] = combo('a falling star', (
    "Upper left: one bright golden five pointed star falling from the upper right with a long tail of pale golden light and small stars. Upper right: the star has hit the ground, a wide burst of golden and white light points with many small golden stars thrown up all around. "
    "Lower left: the same burst wider and lower, with long golden rays and small stars flying out. Lower right: a soft round golden mark on the ground with a few small twinkling stars."), 'medium slate blue')
P['cratera'] = {"cru": 1, "w": 1536, "h": 512, "n": 6, "refs": ["mon/estilo-praca.png"], "p": BASE + (
    "The sheet shows a hole made by a falling rock in flat dirt ground, seen from three quarters above, very wide and very low, in 3 steps standing in one row from left to right, evenly spaced with wide empty gaps, all centred on the same height: "
    "1) a shallow dark hole with pieces of broken brown earth tilted up and outward all around its rim like a crown, clods and pebbles jumping up, 2) the same shallow dark hole with the pieces of earth lying flat around it and long thin cracks running out to all sides, "
    "3) only thin dark cracks in the shape of a star and a few pebbles. The earth is uneven and natural, not a wall, not a well, not a ring of bricks. Clean readable outline and clear three-tone cel shading lit from the upper left.") + FIM.format(f='pale lavender')}
P['grito'] = {"cru": 1, "w": 1536, "h": 512, "n": 6, "refs": ["mon/estilo-praca.png"], "p": BASE + (
    "The sheet shows the sound waves of a mighty roar in 3 separate pieces standing in one row from left to right, evenly spaced with wide empty gaps, all centred on the same height: 1) one short thick curved stroke like a closing parenthesis, bulging to the right, "
    "2) one taller curved stroke like a closing parenthesis, bulging to the right, thick in the middle and pointed at both ends, 3) one very tall curved stroke like a closing parenthesis, bulging to the right, broken into three parts. "
    "Every stroke is a gust of warm golden amber air with pale yellow light on its outer side and dark orange on its inner side, with a rough brushed edge.") + FIM.format(f='medium slate blue')}
EST = "One square ability icon of a video game, painted edge to edge in the same hand-pixeled art style, brush language and colours as image 1: chunky clustered shapes in three tones, clear dark outline around the subject, light from the upper left, crisp hard pixel edges, no blur. The icon shows one single big subject that fills almost the whole square and reads at a glance even when very small: {q}. "
COR = "Behind it a plain deep {c} background, darker in the corners and a little lighter around the subject. "
FI = "The background is empty and simple, with no pattern, no frame and no border. No text, no letters, no numbers, no person."
for k, c, q in [
    ('brasa', 'dark crimson red', "one tall roaring column of orange and yellow fire bursting out of the ground, white hot at its foot"),
    ('mare', 'dark navy blue', "one big curling blue ocean wave with thick white foam on its crest, about to break"),
    ('folha', 'dark forest green', "three thick green thorny vines curling up out of the ground like claws, with bright leaves"),
    ('raio', 'dark indigo blue', "one thick crooked golden yellow lightning bolt with branches striking down into a white burst"),
    ('sombra', 'dark purple', "one big glowing violet eye with a narrow slit pupil wide open in curling black and violet smoke"),
    ('rocha', 'dark warm brown', "one crown of tall pointed grey stone slabs bursting up out of the cracked ground"),
    ('neutro', 'dark olive gold', "one big bright golden star exploding into long white and golden rays")]:
    P['poder-' + k] = {"cru": 1, "w": 512, "h": 512, "n": 6, "refs": ["mon/estilo-praca.png"], "p": EST.format(q=q) + COR.format(c=c) + FI}
json.dump(P, open('p230.json', 'w'), ensure_ascii=False); print(len(P), list(P))
