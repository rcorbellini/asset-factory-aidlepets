"""piloto: a coroa e as luvas nas cinco raridades. uso: pedidos1.py pNNN.json"""
import json, sys
EST = "Video game item icon painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1: big chunky pixels, simple clean clusters of three or four tones, clean luminous colours, light from the upper left, a thin very dark warm outline. Large simple shapes that read at a very small size, no tiny details. "
FIM = " One single object, alone and centred, filling most of the picture, with a little empty space around it. Nobody wears it: no person, no animal, no face, no hand. The background is one plain flat pale lavender colour, completely empty: no floor, no cast shadow, no frame, no lines and no text."
GEMA = "one single round emerald-green gem"
P = {
 'coroa-1': "A humble toy crown for a small forest creature: a wide band of thick brown leather with four short blunt leather points, sewn with thick pale stitches, one small patch on the side, and " + GEMA + " tied to the middle of the front with string.",
 'coroa-2': "A small crown for a forest creature made of hammered warm orange-brown bronze: a thick band with a rolled rim and round rivets, four wide triangular points, and " + GEMA + " set in the middle of the front.",
 'coroa-3': "A small elegant crown for a forest creature made of polished pale silver: a smooth band with clean bevelled edges, five slim points ending in little silver balls, and " + GEMA + " set in the middle of the front.",
 'coroa-4': "A small crown for a forest creature carved from clear periwinkle-blue crystal: tall pointed crystal shards of different heights with wide facets, bright white edges and a soft inner glow, growing out of a thin silver band, and " + GEMA + " set in the middle of the front.",
 'coroa-5': "A majestic small crown for a forest creature made of rich yellow gold: a wide ornate band, five tall curved points like flames, a little arch of gold above them, warm bright highlights, and " + GEMA + " set in the middle of the front.",
 'luvas-1': "One humble mitten glove for a small forest creature, standing upright with the thumb on the left: thick brown leather, sewn with thick pale stitches, one small patch, a folded cuff, and " + GEMA + " used as the button of the cuff.",
 'luvas-2': "One sturdy work glove for a small forest creature, standing upright with the thumb on the left: brown leather mitten with hammered warm orange-brown bronze plates over the knuckles and a wide bronze cuff with round rivets, and " + GEMA + " set in the back of the hand.",
 'luvas-3': "One elegant glove for a small forest creature, standing upright with the thumb on the left: polished pale silver plates over dark blue cloth, a flared silver cuff with clean bevelled edges, and " + GEMA + " set in the back of the hand.",
 'luvas-4': "One magic glove for a small forest creature, standing upright with the thumb on the left: made of clear periwinkle-blue crystal with wide facets, bright white edges and a soft inner glow, three short crystal spikes over the knuckles, a crystal cuff, and " + GEMA + " set in the back of the hand.",
 'luvas-5': "One majestic glove for a small forest creature, standing upright with the thumb on the left: made of rich yellow gold plates with warm bright highlights, a wide flared ornate cuff like a little sun, and " + GEMA + " set in the back of the hand.",
}
D = {k: dict(cru=1, w=512, h=512, n=8, refs=['mon/estilo-praca.png'], p=EST + t + FIM) for k, t in P.items()}
if __name__ == '__main__': json.dump(D, open(sys.argv[1], 'w'), indent=1); print(len(D))
