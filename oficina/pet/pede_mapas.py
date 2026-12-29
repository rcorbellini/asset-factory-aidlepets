"""O pedido do mapa das partes: a mesma pintura em cor chapada, uma cor por peça que mexe. uso: pede_mapas.py SAIDA.json nome=pintura.png …
nome é corpo-elemento (ou corpo-elemento-idade); a pintura é a que vai de referência."""
import sys, json
# o que fica magenta (o que sai da cabeça e balança), amarelo (a cauda, a capa) e roxo (braços ou asas) em cada espécie
ALTO = {
 'bolota-brasa': 'the two flame ears and the candle wick with its flame', 'bolota-mare': 'the two big fan fins at the sides and the curled drop on top of the head', 'bolota-folha': 'the two big leaves on top of the head with their stem', 'bolota-raio': 'the whole tall purple crest',
 'bolota-sombra': 'the two small round ears', 'bolota-rocha': 'the two stone ears', 'bolota-neutro': 'the two long ears',
 'bipede-brasa': 'the whole spiky hair crest and the two ears', 'bipede-mare': 'the two tiny ears and the curl of hair on top of the head', 'bipede-folha': 'only the two round ears (the leafy mane is part of the head and stays pure red)', 'bipede-raio': 'the two ears', 'bipede-sombra': 'the two big round ears', 'bipede-rocha': 'the swept-back crest on top of the head', 'bipede-neutro': '',
 'quadrupede-brasa': 'the two big ears', 'quadrupede-mare': 'the two tiny ears (the puddle and the lily pad stay pure red like the head)', 'quadrupede-folha': 'the two big ears', 'quadrupede-raio': 'the two round ears', 'quadrupede-sombra': 'the two tiny ears', 'quadrupede-rocha': 'the two horns and the two ears', 'quadrupede-neutro': 'the two ears',
 'ave-brasa': '', 'ave-mare': 'the spiky crest on top of the head', 'ave-folha': '', 'ave-raio': 'the golden crest on top of the head', 'ave-sombra': 'the two little feather tufts on top of the head', 'ave-rocha': '', 'ave-neutro': '',
 'serpente-brasa': 'the flames on top of the head and along the back of the neck', 'serpente-mare': 'the two fan fins at the sides of the head', 'serpente-folha': 'the hood of big leaves around the head', 'serpente-raio': 'the two small horns', 'serpente-sombra': 'the two antennae', 'serpente-rocha': '', 'serpente-neutro': '',
 'fantasma-brasa': 'the brass lid with its ring on top of the head', 'fantasma-mare': 'the wave curl on top of the head', 'fantasma-folha': 'the pointed red cap', 'fantasma-raio': '', 'fantasma-sombra': 'the two antennae', 'fantasma-rocha': 'the two little ears', 'fantasma-neutro': '',
 'golem-brasa': 'the milky quartz crystals on the shoulders', 'golem-mare': 'the coral branch on top', 'golem-folha': 'the sprout with the flower on top', 'golem-raio': 'the three pointed crystals on top', 'golem-sombra': 'the two horns', 'golem-rocha': 'the bushes and the little tree on top', 'golem-neutro': 'the little cup on top',
 'anfibio-brasa': 'the tiny curl of flame on the brow', 'anfibio-mare': '', 'anfibio-folha': 'the two leaves over the brows', 'anfibio-raio': '', 'anfibio-sombra': 'all the feathery gills', 'anfibio-rocha': '', 'anfibio-neutro': '',
}
CAUDA = {'bipede-brasa': 'the whole cape hanging behind its back', 'bipede-neutro': '', 'bolota-folha': '', 'bolota-raio': '', 'bolota-rocha': '', 'anfibio-mare': 'the whole long raised tail together with the bowl of water at its tip', 'anfibio-sombra': 'the whole long tail',
         'anfibio-brasa': '', 'anfibio-folha': '', 'anfibio-raio': '', 'anfibio-rocha': '', 'anfibio-neutro': ''}
SEM_ASA = {'inseto-brasa', 'inseto-folha', 'inseto-rocha', 'inseto-neutro'}


def cores(nome):
    corpo = nome.split('-')[0]; chave = '-'.join(nome.split('-')[:2]); alto = ALTO.get(chave, 'the two antennae' if corpo == 'inseto' else ''); cauda = CAUDA.get(chave, 'the whole tail'); p = []
    red, mag, yel, pur, blu, gre, cya = ('pure red (255,0,0)', 'pure magenta (255,0,255)', 'pure yellow (255,255,0)', 'pure purple (128,0,255)', 'pure blue (0,90,255)', 'pure green (0,200,0)', 'pure cyan (0,255,255)')
    if corpo in ('bolota', 'golem'): p.append(f'the whole block of the body together with the face, the cheeks, the nose, the mouth and the belly is one single {red}')
    elif corpo == 'fantasma': p.append(f'the whole head and upper body together with the face is one single {red}')
    else: p.append(f'the entire head, with its whole face, its fur, its cheeks, its muzzle, its nose{", its beak" if corpo == "ave" else ""} and its mouth, is one single {red}')
    if alto: p.append(f'{alto} {"is" if alto.split()[1] in ("whole", "swept-back", "spiky", "golden", "brass", "wave", "pointed", "coral", "sprout", "little", "hood", "tiny") and not alto.startswith("the two") else "are"} {mag}')
    p.append('each of the eyes is one pure white oval'); p.append(f'the {"scarf with its loose ends" if corpo not in ("bolota", "golem", "fantasma") else "ribbon with its loose ends"} is {cya}')
    if corpo in ('bipede', 'quadrupede', 'ave', 'anfibio'): p.append(f'the torso, with its back, its chest and its cream belly, is one single {gre}')
    if corpo == 'serpente': p.append(f'the raised neck between the head and the coil is {pur}'); p.append(f'the thick coil lying on the ground is one single {gre}'); cauda = 'the loose tip of the tail that sticks out of the coil'
    if corpo == 'inseto': p.append(f'the middle part of the body, where the legs come out, is {gre}'); cauda = {'inseto-folha': 'the domed shell on its back with the crystal and the leaves', 'inseto-rocha': 'the domed back made of stone plates', 'inseto-neutro': 'the last two round segments of the body, at the left end,'}.get(chave, 'the whole abdomen at the left')
    if corpo == 'fantasma': cauda = 'the lower wisp of the body that tapers into a tail'
    if cauda: p.append(f'{cauda} is {yel}')
    if corpo in ('ave',) or (corpo == 'inseto' and chave not in SEM_ASA): p.append(f'the wings are {pur}')
    elif corpo in ('bolota', 'bipede', 'golem', 'fantasma'): p.append(f'both arms, from the shoulder to the hand, are {pur}')
    if corpo not in ('serpente', 'fantasma'): p.append(f'{"both legs with their feet" if corpo in ("bolota", "bipede", "ave", "golem") else "all four legs with their feet, from the hip and the shoulder down," if corpo != "inseto" else "all the legs"} are {blu}')
    return '; '.join(p)


def pedido(nome, pintura):
    return dict(cru=1, w=640, h=640, n=6, refs=[pintura], p='Image 1 turned into a flat colour part map for an animator. Exactly the same creature, in exactly the same pose, the same size and the same place on the canvas as image 1, with exactly the same silhouette, '
                f'but every part is now filled with one single pure flat colour, with no shading, no texture, no outline, no gradient and no face drawing: {cores(nome)}. The background is pure black. Hard clean edges between the parts. No text.')


if __name__ == '__main__':
    J = {}
    for a in sys.argv[2:]: n, p = a.split('=', 1); J[n] = pedido(n, p)
    json.dump(J, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1); print(len(J)); print(cores(next(iter(J))))
