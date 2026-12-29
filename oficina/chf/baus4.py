"""o baú abrindo e aberto, a partir do fechado escolhido (chf/baus/<dono>-0.png). uso: baus4.py pNN.json [donos]"""
import json, sys; sys.path[:0] = ['chf']
from baus3 import ESC, W, H
Q = dict(
 reigosma=('pearly lilac jelly treasure chest with a pearl on the lid', 'the round pearl stays on the lid'),
 dragao=('charcoal dragon treasure chest with two black horns on the lid and a glowing ember heart as the lock', 'the two black horns stay on the lid and tilt back with it'),
 kraken=('dark blue-green wooden treasure chest held by two purple octopus tentacles, with a golden eye as the lock', 'the two purple tentacles have let go of the lid and hang down at the two sides of the box'),
 ent=('tree stump treasure chest with a round mossy top and a small sprout, with an amber drop as the lock', 'the lid is the round mossy top of the stump with its sprout: it is tilted back like a lid and the stump below is hollow'),
 avetrovao=('round woven basket treasure chest with a lid of blue feathers with yellow tips and a golden lightning bolt as the lock', 'the lid is the round feathered top of the basket: it is tilted back like a lid'),
 sombra=('black shadow treasure chest with lilac crystals on the corners and two round yellow eyes on the front', 'the two yellow eyes stay on the front of the box'),
 saporei=('green toad skin treasure chest with a pink lotus flower on the lid and a pink tongue hanging on the front', 'the pink lotus stays on the lid and the pink tongue still hangs over the front of the box'),
 mamute=('pale blue ice treasure chest with a lid of dark woolly fur with snow and two ivory tusks on the front', 'the woolly fur stays on the lid'),
 escorpiao=('lapis blue and gold treasure chest with a small golden crown on the lid, small brown claws and a green bulb as the lock', 'the golden crown stays on the lid'),
 grifo=('cream marble treasure chest with golden lion paws and two indigo wings on the lid', 'the two indigo wings stay on the lid, spread'),
 devoradorrei=('slate blue fish scale treasure chest with a row of pale teeth along the lid and a small glowing lantern hanging from a curved stalk on the lid', 'the row of pale teeth hangs from the edge of the open lid like the upper jaw of a huge mouth, and the lantern stays on the lid'),
 golem=('grey-blue stone treasure chest with rusty iron bands, moss and a glowing teal spiral as the lock', 'the rusty bands and the moss stay on the lid'),
 rainha=('wine-red serpent scale treasure chest with mother-of-pearl corners, coloured jewels on the lid, a golden serpent body around the base and an amber eye as the lock', 'the coloured jewels stay on the lid'),
 reuniao=('dark red scale treasure chest with silver corners, a small silver crown on the lid and three round seals, grey, green and red, on the front', 'the silver crown stays on the lid and the three seals stay on the front of the box'),
 hora=('dark blue wooden treasure chest with golden corners, a small golden bell on the lid and a golden clock on the front', 'the golden bell stays on the lid and the clock stays on the front of the box'),
 ruptura=('black stone treasure chest with glowing violet cracks, violet crystals on the corners and a violet crystal as the lock', 'the violet crystals stay on the corners'))
def frase(t): return f"The same picture as image 1, in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours: the same {t}, in exactly the same place, at the same size and seen from the same point of view, with the same box, the same feet and the same front. The only change: "
FIM = " The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no coins on the ground, no sparkles, no frame and no text."
P = {}
for k in (sys.argv[2].split(',') if len(sys.argv) > 2 else Q):
    t, fica = Q[k]
    P[f'{k}-1'] = dict(cru=1, w=W, h=H, n=8, refs=[f'chf/baus/{k}-0.png'], p=frase(t) + f"the lid is slightly open. It is lifted a little at the front and stays hinged at the back, so there is a dark gap between the lid and the box, and a bright warm golden light shines out of that gap. The chest is almost closed; {fica}." + FIM)
    P[f'{k}-2'] = dict(cru=1, w=W, h=H, n=8, refs=[f'chf/baus/{k}-0.png'], p=frase(t) + f"the lid is now wide open. It is swung up and back on the hinges behind the box and stands upright above the back edge of the box, so we see the dark inside of the lid, and the open box is full to the brim with a big heap of shining gold coins with one red gem and one green gem, lit by a warm golden light; {fica}." + FIM)
json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
