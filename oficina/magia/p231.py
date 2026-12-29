"""os combos que voltaram: o pântano (saiu cortado como maquete), o fogo-fátuo (com corações) e a poça elétrica (virou chafariz)."""
import json
exec(open('magia/p230.py').read().split("P = {}")[0])
P = {}
P['combo-folha+mare'] = combo('a swamp that rises', (
    "Upper left: a low round puddle of murky green water with an uneven natural edge, a few bubbles and two short green reeds. Upper right: a thick dome of murky green water swelling up out of the round puddle, with tall green reeds and brown cattails standing in it, "
    "round lily pads on it and big pale green bubbles rising. Lower left: the same swollen swamp water splashing over to the other side, the reeds and cattails bent, big bubbles bursting. Lower right: a small flat murky puddle with an uneven edge, one bent reed and one lily pad. "
    "The water always ends in a soft uneven round edge on the empty background: no square of ground, no block of earth, no cut edge."), 'pale lavender')
P['combo-brasa+sombra'] = combo('a dance of ghost fires', (
    "Upper left: a round puddle of dark violet shadow with one small violet flame. Upper right: six floating violet ghost flames with a glowing orange and yellow middle, each one a simple flame with a long thin tail of violet smoke, circling around in the air over a round dark violet puddle of shadow. "
    "Lower left: the same six ghost flames turned further around the circle, bigger and brighter, their smoke tails drawing a spiral. Lower right: two small ghost flames going out in violet smoke over the fading round puddle."), 'pale peach')
P['combo-raio+mare'] = combo('an electrified puddle', (
    "Upper left: a small flat puddle of blue water with an uneven natural edge and two short yellow sparks. Upper right: a wide flat puddle of blue water with an uneven natural edge, water splashing up all around like a crown, and bright yellow crooked lightning with dark outlines crawling over the water from the middle to the edge and leaping up. "
    "Lower left: the same puddle and splashes, with the yellow lightning crawling and leaping in other places. Lower right: a flat blue puddle with an uneven natural edge and three small crooked yellow sparks. "
    "Only water lying on the empty background: no basin, no stone rim, no fountain."), 'pale peach')
json.dump(P, open('p231.json', 'w'), ensure_ascii=False); print(len(P), list(P))
