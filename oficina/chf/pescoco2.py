"""as cabeças dos outros dez filhos no pescoço da Rainha, nos três jeitos. uso: pescoco2.py pNN.json calmo=ARQ bote=ARQ caido=ARQ [chaves]"""
import json, sys
sys.path.insert(0, '.')
FUNDO = " Only the neck and the head are in the picture, no body, no legs, no wings, no arms. The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
JEITO = "in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours as image 1"
CAB = {
 'kraken': ("octopus", "a big round purple octopus mantle leaning backwards with two pale barnacles, one big golden eye with a horizontal black pupil under a heavy eyelid, and four short thick curled purple tentacles with pale suckers hanging under it like a beard"),
 'ent': ("tree", "an old tree face carved in brown bark with deep-set glowing amber eyes under a heavy brow, a knot of wood as a nose and a cracked mouth, a thick crown of dark green leaves with two dry bare branches on top like antlers, and a short beard of green moss"),
 'avetrovao': ("thunder bird", "a storm-blue bird of prey head with a big golden hooked beak, a fierce yellow eye, a jagged golden lightning-bolt crest swept back and a ruff of dark blue feathers"),
 'sombra': ("dark shadow", "a head of living almost black indigo shadow with three glowing yellow eyes of different sizes, a crooked mouth with uneven teeth, a glowing lilac light along its top and torn dark veil strips flowing back"),
 'saporei': ("toad king", "a fat moss-green toad head with two big bulging golden eyes, a very wide mouth, dark warts, a swollen pink throat sac and a crown of pointed fresh green leaves"),
 'mamute': ("woolly mammoth", "a woolly mammoth head with a tall domed forehead, shaggy dark grey-brown fur, two long curved ivory tusks, a thick hanging trunk, a small ear and a plate of glowing pale blue ice on its forehead"),
 'escorpiao': ("scorpion", "a shiny almost black chestnut scorpion head like a helmet with thin golden trim, two small glowing amber eyes, two short strong pincers beside its mouth and an ancient golden three-pointed crown with one blue stone on top"),
 'grifo': ("griffin", "a proud cream-white eagle head with lilac shadows, a golden hooked beak, long pointed feathered ears, a pale eye under a heavy brow and a thick ruff of cream feathers"),
 'devoradorrei': ("angler fish", "a gigantic abyssal angler fish head that is almost all mouth, with long crossed ivory fangs, slate-blue skin with armour plates, a pale jaw, one small mean eye under a bone brow and a thin curved stalk with a glowing amber lantern hanging in front"),
 'golem': ("stone golem", "a big square head carved from grey stone blocks with cracks, two glowing teal eyes in deep sockets, a heavy stone jaw, green moss on top and a glowing teal diamond rune on its forehead"),
}
JEITOS = {
 'calmo': "looking to the right, proud and calm, its mouth closed",
 'bote': "attacking to the right with its mouth wide open, furious",
 'caido': "hanging down asleep, its eyes closed, its mouth closed",
}
arq = dict(a.split('=') for a in sys.argv[2:] if '=' in a); ks = next((a.split(',') for a in sys.argv[2:] if '=' not in a), list(CAB))
P = {}
for j, f in arq.items():
    for k in ks:
        n, d = CAB[k]
        P[f'{k}-{j}'] = dict(cru=1, w=640, h=640, n=8, refs=[f, f'chf/ref/{k}.png'], p=f"The same long thick wine-red serpent neck with nacre belly plates, one golden ring and one wide golden collar of image 1, {JEITO}, exactly the same neck in exactly the same place, size and pose. But the dragon head is gone: from the golden collar grows now the head of the {n} of image 2: {d}. The new head is as big as the dragon head of image 1 and in the same place, {JEITOS[j]}. No horns of a dragon." + FUNDO)
json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
