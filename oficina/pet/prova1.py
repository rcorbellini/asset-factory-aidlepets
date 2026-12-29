"""prova da linguagem: seis bichinhos adultos no tom dos lugares, com e sem o laço"""
import json
EST = "mon/estilo-praca.png"
def pede(bicho, laco=True, fundo="pale grey-lilac"):
    l = " Around its neck it wears a soft knotted scarf made of plain cream cloth with two short loose ends that hang behind it." if laco else " It wears nothing at all."
    return ("One single creature standing alone in the middle of an empty picture: " + bicho + l +
     " It is the hero of a cozy adventure game, a beloved companion that lives with a family, friendly and brave. It has a big head, almost half of its whole height, and two very large round shiny eyes far apart, with a coloured iris and one white glint, wide awake and kind, and a small closed smile. Its body is short, soft and rounded, with big simple shapes that read at a small size. Its colours are clean, bright and luminous, with one light cream area on the belly and muzzle. "
     "Three-quarter view facing right, the whole body visible from the ears to the feet, the legs apart with a clear gap between them, the tail held away from the body. "
     "The sprite is painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1: big chunky pixels, simple clean clusters of three or four tones, light from the upper left and a thin warm rim of light along the upper edge. The thin outline is a dark tone of the colour of the body itself, warm and never black. "
     f"The background is one plain flat {fundo} colour, empty, with no floor, no cast shadow, no frame, no lines and no other objects. No text.")
B = dict(
 caramelo="a small short-haired mixed-breed street dog with honey-caramel fur, one ear up and the other folded, a slightly darker muzzle, a white patch on the chest and a curled tail",
 guara="a young maned wolf with bright orange-red fur, long slim dark-brown legs like socks, very tall pointed ears with cream insides, a dark mane on the back of the neck whose tips glow like small flames, and a bushy tail with a glowing ember tip",
 capivara="a baby capybara with smooth sea-blue fur, a big square gentle muzzle, tiny round ears, a rounded barrel body on four short webbed feet, and a small round pool of clear water with a floating lily pad on top of its head",
 tucano="a young toucan with a huge curved beak made of polished grey-blue stone with turquoise crystal veins, slate-grey feathers, a white cream chest, short strong legs and short wings slightly open",
 jiboia="a little green tree boa coiled once on the ground with its neck raised in an S, a wide soft head with two leaves growing from the back of it like a hood, leaf-shaped marks along the back, a cream belly and a pink flower bud at the tip of its tail",
 mico="a little golden-green tamarin monkey standing on two feet, with a big fluffy mane made of soft green leaves around its face, small hands, and a long thin vine tail that curls at the end",
)
d = {}
for k, b in B.items():
    d[k] = dict(cru=1, w=640, h=640, n=8, refs=[EST], p=pede(b))
json.dump(d, open('p152.json', 'w'), indent=1); print(len(d))
