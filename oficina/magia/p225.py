import json
exec(open('magia/p217.py').read().split("SEIS = ")[0])
BOLAS = "The sheet shows {n} separate round magic projectiles in one single row from left to right, evenly spaced with wide empty gaps between them, all the same size, each one a compact ball that looks the same from every side, with no tail and no trail: {q}. "
BATE = "The sheet shows one single small magic impact, {nome}, as an animation in four steps standing in one row from left to right, evenly spaced, every step centred on the same height in the middle of the picture: 1) {a}; 2) {b}; 3) {c}; 4) {d}. "
FIM = "Clear three-tone cel shading. Only the effect itself, no character, no creature, no person, no hands. The background is one plain flat {fundo} colour, empty, with no floor, no shadows, no frames, no lines between the steps. No text, no letters, no numbers."
P = {}
T = {
 'tiro-quente': (4, "1) a ball of fire, white-yellow in the middle with short orange and red flames licking around it, 2) the same ball of fire with the flames turned to the other side, 3) a ball of golden starlight, almost white in the middle with four soft points, 4) the same ball of starlight turned with smaller points", 'pale lavender'),
 'tiro-agua': (4, "1) a ball of swirling clear blue water with a white highlight on the upper left and two small drops around it, 2) the same ball of water with the swirl turned, 3) a dark violet ball of ghost smoke with two glowing pale violet eyes, 4) the same ball of ghost smoke with the smoke turned and the eyes narrowed", 'pale peach'),
 'tiro-terra': (4, "1) a tight whirl of green leaves spinning into a ball, light green and dark green, 2) the same whirl of leaves turned, 3) a chunky ball of grey-brown rock, pale on the upper left and dark on the lower right, with one deep crack, 4) the same rock turned, showing another face", 'pale lavender'),
}
for k, (n, q, f) in T.items(): P[k] = dict(cru=1, w=1536, h=512, n=6, refs=['mon/estilo-praca.png'], p=EST+BOLAS.format(n=n, q=q)+FIM.format(fundo=f))
B = {
 'acerto-brasa': (dict(nome='a burst of fire', a='a small white-yellow flash with short orange points', b='a round burst of orange and yellow flame with curling red tongues all around', c='the burst opened into a ragged ring of separate orange and red flames with a dark middle', d='a few loose embers and one small wisp of dark smoke'), 'pale lavender'),
 'acerto-mare': (dict(nome='a splash of water', a='a small white and pale blue flash of foam', b='a round splash of blue water with a crown of long drops thrown out all around', c='the splash opened into a ragged ring of separate blue drops', d='a few small falling drops'), 'pale peach'),
 'acerto-folha': (dict(nome='a burst of leaves', a='a small pale green flash with short points', b='a round burst of green leaves and short thorny vines thrown out all around', c='a ragged ring of separate green leaves flying away', d='three small leaves falling'), 'pale lavender'),
 'acerto-raio': (dict(nome='an electric discharge', a='a small white flash with uneven sharp points', b='a round burst of crooked yellow and white lightning arcs thrown out all around', c='a ragged ring of separate short crooked yellow arcs', d='a few tiny yellow sparks'), 'medium slate blue'),
 'acerto-sombra': (dict(nome='a burst of ghost smoke', a='a small pale violet flash with curling points', b='a round burst of dark violet smoke with curling claws all around and a pale violet middle', c='a ragged ring of separate curling violet wisps', d='two small fading violet wisps'), 'pale peach'),
 'acerto-rocha': (dict(nome='a blow of stone', a='a small pale sand coloured flash with blunt points', b='a round burst of grey-brown stone splinters and sand coloured dust thrown out all around', c='a ragged ring of separate stone splinters and small puffs of dust', d='a few small pebbles and one low puff of dust'), 'pale lavender'),
 'acerto-neutro': (dict(nome='a burst of golden starlight', a='a small white flash with four soft points', b='a round burst of golden light with small four pointed stars thrown out all around', c='a ragged ring of separate small golden stars', d='a few tiny golden sparkles'), 'medium slate blue'),
 'acerto-ferro': (dict(nome='the clash of a steel blade', a='a small white flash with sharp uneven points', b='a wide white crescent slash with pale blue edges and short yellow sparks', c='the thin rest of the crescent with separate yellow sparks', d='a few tiny pale sparks'), 'medium slate blue'),
}
for k, (m, f) in B.items(): P[k] = dict(cru=1, w=1536, h=448, n=6, refs=['mon/estilo-praca.png'], p=EST+BATE.format(**m)+FIM.format(fundo=f))
json.dump(P, open('p225.json','w'), indent=1); print(len(P))
