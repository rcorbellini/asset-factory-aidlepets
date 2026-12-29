"""o equipamento: 18 formas x 5 raridades. A forma é a de sempre; a raridade muda do que ela é feita e como foi feita. uso: equip.py pNNN.json [raridades] [formas]"""
import json, sys
EST = ("Video game item icon painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1: big chunky pixels, simple clean clusters of three or four tones, "
       "rich warm colours with soft purple-tinted shadows, light from the upper left, a thin very dark warm outline. Large simple shapes that read at a very small size, no tiny details. ")
PATA = "It was made for a small round forest creature with paws, so its proportions are short, chubby and toy-like. "
FIM = ("There is exactly one green thing in the picture, the gem, and no other green anywhere. One single object, alone and centred, filling most of the picture, with a little empty space around it. "
       "Nobody wears it: no person, no animal, no face, no eyes, no hand. The background is one plain flat pale lavender colour, completely empty: no floor, no cast shadow, no frame, no lines and no text.")
G = "one single big round emerald-green gem"
# o jeito de fazer, por raridade: a peça dura, a de pano e o fio
DURO = {1: "made of thick brown leather, hand-sewn with thick pale stitches, with one small square patch", 2: "made of hammered warm orange-brown bronze, with a rolled rim and a few big round rivets",
        3: "made of polished pale silver, with clean bevelled edges and one engraved line", 4: "made of clear periwinkle-blue crystal with wide facets, bright white edges and a soft inner glow",
        5: "made of rich yellow gold, ornate, with warm bright highlights"}
PANO = {1: "made of rough brown cloth, hand-sewn with thick pale stitches along the border, with one small square patch", 2: "made of rows of big overlapping hammered orange-brown bronze scales, with a rolled bronze border",
        3: "made of soft pale silver cloth like moonlight, in wide clean folds, with a polished silver border", 4: "made of rows of big overlapping periwinkle-blue crystal scales, with bright white edges and a soft inner glow",
        5: "made of heavy golden cloth in wide clean folds, with an ornate bright gold border"}
F = {
 'elmo-0': ("a round beanie cap with a thick folded brim, two short round ear flaps at the sides and one round ball on the very top", DURO, "in the middle of the brim",
            {4: "The ball on top is a cluster of three short pointed crystals.", 5: "The ball on top is a little golden sun."}),
 'elmo-1': ("a knight helmet seen from the front, round, with two rounded ear-shaped bumps on top, one dark T-shaped opening and two wide cheek guards", DURO, "on the forehead",
            {4: "The two ears are tall pointed crystals.", 5: "A golden crest shaped like a rising sun stands between the two ears."}),
 'elmo-2': ("a short wide royal crown seen from the front", DURO, "in the middle of the front",
            {1: "It has three short blunt points.", 2: "It has three wide triangular points.", 3: "It has five slim points ending in little silver balls.", 4: "Its points are tall pointed crystal shards of different heights, growing out of a thin silver band.",
             5: "It has five tall curved points like flames, with a little golden arch above them."}),
 'oculos-0': ("a pair of big round goggles seen from the front, with two thick round frames side by side, a short bridge between them and two short side straps, the two lenses are pale sky-blue glass with one white shine", DURO, "in the middle of the bridge",
            {4: "The frames are faceted, with one small pointed crystal on each outer corner.", 5: "Each outer corner has one small golden leaf."}),
 'oculos-1': ("a wide visor seen from the front: one single wide curved band of shiny emerald-green glass with one long white shine, held in a thick frame with one big round cap at each end", DURO, None,
            {4: "Pointed crystal shards grow from the two ends like small wings.", 5: "A small golden sun sits in the middle of the upper frame."}),
 'oculos-2': ("a monocle for one eye: one big round lens of pale sky-blue glass with one white shine in a very thick round frame, and a loose chain of big round links that falls from the right side of the frame in a long soft S curve down to the bottom; it has no handle", DURO, "on the very top of the frame",
            {4: "The frame is an octagon of facets.", 5: "Small golden sun rays go around the frame."}),
 'lenco-0': ("a neckerchief bandana seen from the front: a wide thick folded band on top, with the two tied ends sticking out at the sides, and one big triangle of cloth pointing down", PANO, "used as a brooch in the middle of the band",
            {4: "A fringe of small hanging crystal drops borders the triangle.", 5: "A golden tassel hangs from the tip of the triangle."}),
 'lenco-1': ("a thick chubby scarf wrapped once in a wide ring, seen from the front, with one long end hanging down on the right side", PANO, "used as a pin where the scarf crosses",
            {1: "The hanging end finishes in a short thick fringe.", 4: "The hanging end finishes in a fringe of pointed crystals.", 5: "The hanging end finishes in three golden tassels."}),
 'lenco-2': ("a short cape seen from the front, with a high collar, closed at the neck and spreading very wide to the bottom like a bell, with a scalloped hem", PANO, "used as the clasp at the neck",
            {4: "The collar is made of tall pointed crystals and the hem ends in crystal points.", 5: "The collar is tall and ornate and the hem ends in golden sun rays."}),
 'amuleto-0': ("a necklace laid open: a thick string of many big round beads that makes one wide complete letter U from the upper left to the upper right, with one very big drop-shaped emerald-green gem hanging in the middle at the bottom", DURO, None,
            {1: "The string is a braided leather cord with a few wooden beads.", 4: "One pointed crystal stands on each side of the gem.", 5: "A little golden sun holds the gem."}),
 'amuleto-1': ("an amulet: one big thick round disc hanging from a short loop of cord", DURO, "in the middle of the disc",
            {4: "The disc is a star of six short pointed crystals.", 5: "The disc is a golden sun with short thick rays."}),
 'amuleto-2': ("a medal: a short wide ribbon with one red stripe and one blue stripe, and below it one thick medal with a scalloped edge like a flower", DURO, "in the middle of the medal",
            {4: "The medal is a five-pointed star of crystal.", 5: "Two little golden wings open at the sides of the medal."}),
 'luvas-0': ("one plush paw mitten, shaped like the round paw of a toy bear: a big round shape with three short round bumps on the top instead of fingers, one small round thumb bump on the left, and a wide thick cuff below, standing upright", DURO, "in the middle of the paw",
            {4: "Each bump ends in one short pointed crystal claw.", 5: "The cuff is wide and flared like a little sun."}),
 'luvas-1': ("one forearm guard, a thick curved plate shaped like a shield: wide at the top and narrow at the bottom, with a raised rim, and two brown leather straps with buckles that stick out at the left and at the right side, seen from the front", DURO, "in the middle of the plate",
            {4: "Three pointed crystals grow from its upper edge.", 5: "A little golden wing opens on each side of the upper edge."}),
 'luvas-2': ("one big armoured closed paw, round and chubby like a boxing glove, without separate fingers, in three-quarter view punching up to the right, with four short thick spikes in a row over the knuckles and a wide thick cuff at the lower left", DURO, "on the back of the fist",
            {4: "The three spikes are tall pointed crystals.", 5: "The three spikes are curved golden claws."}),
 'botas-0': ("one very short chubby boot with a big round toe and a thick folded top, seen from the side with the toe pointing to the right", DURO, "on the ankle",
            {4: "A cluster of three pointed crystals grows from the heel.", 5: "One little golden wing opens at the heel."}),
 'botas-1': ("one short chubby open sandal with a very thick sole and three wide straps, seen from the side with the toe pointing to the right, empty inside", DURO, "on the middle strap",
            {4: "The thick sole is one block of faceted crystal.", 5: "A small golden sun holds the gem on the strap."}),
 'botas-2': ("one armoured greave: a tall wide shin guard with a round knee plate on top and a big round chubby foot plate below, seen from the side with the toe pointing to the right", DURO, "on the knee plate",
            {4: "Two pointed crystals grow up from the knee plate.", 5: "The knee plate is a golden sun with short rays."}),
}
FUNDO = {3: "pale peach", 4: "pale peach"}  # a prata e o cristal são da cor do fundo lilás: o recorte comia o objeto
def pedido(f, r):
    desc, jeito, onde, extra = F[f]; t = f"The object is {desc}. All of it is {jeito[r]}. {extra.get(r, '')} "
    if onde: t += f"It has {G} set {onde}. "
    else: t += "The emerald-green part is bright and clear. "
    return EST + PATA + t + FIM.replace('pale lavender', FUNDO.get(r, 'pale lavender'))
if __name__ == '__main__':
    rs = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [1, 2, 3, 4, 5]; fs = sys.argv[3].split(',') if len(sys.argv) > 3 else list(F)
    D = {f'{f}-{r}': dict(cru=1, w=512, h=512, n=8, refs=['mon/estilo-praca.png'], p=pedido(f, r)) for r in rs for f in fs}
    json.dump(D, open(sys.argv[1], 'w'), indent=1); print(len(D))
