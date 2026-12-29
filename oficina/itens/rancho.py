"""os itens do rancho: coisa de roça no comum, coisa de quem viajou no incomum, de quem construiu no raro, de sonho no épico e do tempo antigo no lendário (docs/bichinho-lore/lugares/rancho.md). uso: rancho.py pNNN.json [chaves]"""
import json, sys
EST = ("Video game farm prop sprite painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1: big chunky pixels, simple clean clusters of three or four tones, "
       "warm late afternoon light from the upper left, soft purple-tinted shadows, a thin very dark warm outline. Large simple shapes that read at a very small size, no tiny details. It is used and cared for: worn wood, moss on stone, mended cloth. ")
FIM = (" One single object, standing upright, seen from the front and slightly from above, complete, alone and centred, filling most of the picture, with a little empty space around it. %sNo creature, no person. "
       "The background is one plain flat %s colour, completely empty: no floor, no grass field, no cast shadow, no frame, no lines and no text.")
MATO = "A few short tufts of green grass grow against its foot. "
L, P = "pale lavender", "pale peach"
R = {
 'bau': (L, MATO, "An old wooden storage chest, closed, wide and squat, with a rounded lid of worn brown planks, two dark iron bands with rivets and one round golden lock plate."),
 'chocadeira': (P, "", "An egg incubator: a warm brown wooden box with golden metal corners, one small round glowing orange lamp in its front and a little crank on its right side, filled with golden straw, covered by one big clear empty glass dome with a thin golden rim and a small golden knob on top. There are no eggs inside."),
 'cama': (L, MATO, "A small rustic bed seen from its long side: a frame of short brown logs, a thick mattress of loose golden straw, one cream cloth pillow on the left and one folded patchwork blanket of red, teal and yellow squares on the right."),
 'comedouro': (L, MATO, "A feeding trough: one long hollowed brown log lying on two grey stones, heaped with golden brown kibble and one shiny red apple."),
 'bola': (L, "", "One round cloth ball sewn from wide curved panels of red, cream and teal, with visible stitches, plump and soft."),
 'forno': (P, MATO, "A small round clay oven, a terracotta dome with soft brick pattern, an arched mouth framed in grey stone with bright orange fire inside, a short thick chimney on its right top, standing on a row of grey stones, with two pieces of firewood beside it."),
 'rede': (L, MATO, "A hammock hanging between two short thick brown wooden posts, made of striped cream and teal cloth that sags in the middle, tied with rope, with one small yellow pillow on it."),
 'brinquedos': (P, MATO, "An open wooden toy box painted violet with a golden edge, its lid standing open behind, and inside it one yellow rubber duck, one red ball and one blue wooden block peeking over the edge."),
 'ervas': (P, MATO, "A herb planter: half of an old brown wooden barrel with one dark iron hoop, full of dark soil, with tall purple lavender, a round bush of green mint and three small white daisies."),
 'braseiro': (L, MATO, "A brazier: one wide round black iron bowl on three short iron legs, full of glowing orange coals, with tall bright orange and yellow flames, and a few grey stones around its feet."),
 'aquario': (P, MATO, "A fish bowl: one big round clear glass bowl full of clear blue water, with pale sand and one green water plant inside, no fish, standing on a small brown wooden stool with three legs."),
 'bonsai': (P, "", "A bonsai tree in a wide low glazed teal pot: a thick twisted brown trunk with three round cushions of green leaves like small clouds, and a few tiny pink flowers."),
 'pararaios': (L, MATO, "A lightning rod: a tall wooden pole wrapped in a shiny copper wire spiral, with a round teal glass insulator in the upper half and a copper three-pointed fork at the very top, standing in one big grey stone."),
 'lanterna': (P, MATO, "A purple lantern: one tall crooked brown wooden post with a short arm at the top, and from the arm hangs one big black iron lantern with glowing bright violet glass."),
 'pedras': (L, "", "A small rock garden: a low wide round mound of pale raked sand with curved lines, and three round grey stones of different sizes with green moss on top."),
 'fonte': (P, MATO, "A small stone fountain: a wide round basin of rough grey stones with green moss, full of clear blue water, with a short column of stacked round stones in the middle, and clear water falling in soft curves from its top on both sides."),
 'horta': (P, MATO, "A raised vegetable bed: a wide low box made of brown logs full of dark soil, with one round green cabbage in the middle, a tomato plant with red tomatoes tied to a stick on the left, the orange tops of two carrots with green leaves, and one tall yellow sunflower on the right."),
 'balanco': (L, MATO, "A garden swing: a strong frame of two A-shaped legs made of thick brown logs joined by one log on top, and between them one wide wooden board seat that hangs from two long yellow ropes, with empty space around the seat."),
 'boneco': (L, MATO, "A training dummy: a thick wooden post with two short stick arms, a body made of a stuffed burlap sack with a red and cream target painted on it, a round burlap head with two black buttons sewn on it and a little straw hat, with straw coming out of the seams."),
 'nuvem': (P, "", "A cloud bed: one big puffy white and pale lilac cloud, soft and round like a mattress, floating, with one soft pink pillow on its left side and a small golden star hanging from its right side."),
 'musica': (P, MATO, "An open music box: a small polished brown wooden box with a golden border and a little golden crank on its right side, its lid open behind and lined with violet velvet and a round mirror, and one tiny ballerina figurine in a pink dress standing in the middle."),
 'pomar': (P, MATO, "An enchanted fruit tree: a short thick twisted brown trunk with strong roots, a big round crown made of a few clusters of teal-green leaves, and seven big glowing golden round fruits."),
 'juventude': (P, MATO, "An ancient fountain of youth: a wide old basin of pale carved stone with moss, full of bright glowing turquoise water, a carved column with a golden bowl on top, thin threads of shining water falling from the bowl, and one big glowing golden drop of light floating above it."),
 'observatorio': (L, MATO, "A tiny ancient observatory: a short round tower of old grey stone with one arched wooden door and one small lit yellow window, a big round dome of green aged copper with ribs, open by a dark slit, and one big golden brass telescope that points out of the dome to the upper right."),
}
if __name__ == '__main__':
    ks = sys.argv[2].split(',') if len(sys.argv) > 2 else list(R)
    D = {k: dict(cru=1, w=576, h=576, n=8, refs=['mon/estilo-praca.png'], p=EST + R[k][2] + FIM % (R[k][1], R[k][0])) for k in ks}; json.dump(D, open(sys.argv[1], 'w'), indent=1); print(len(D))
