"""O pedido das outras idades a partir da pintura adulta escolhida. uso: pede_idades.py SAIDA.json idade[,idade] [corpos ou chaves]
A pintura adulta (escolhas.json) é a única referência: a espécie é a mesma, muda a proporção do corpo."""
import sys, json, os; sys.path.insert(0, 'pet')
from especies import *
A = json.load(open('pet/escolhas.json'))['adulto']
CURTO = {  # a silhueta que a família promete, com as medidas da idade
 'bolota': ('The whole baby is one single tiny round ball with the face on the ball itself, no neck and no separate torso, two very short feet under it and two very tiny arms at the sides',
            'The whole body is one single round ball with the face on the ball itself, no neck and no separate torso, two short legs with round feet apart from each other and two small arms at the sides'),
 'bipede': ('It stands upright on two very short stubby legs apart from each other, with an enormous round head bigger than all the rest of the body, a tiny round torso, and two tiny arms held away from the body',
            'It stands upright on two legs apart from each other with a clear gap between them, with a very big head, a small slim torso, and two arms held away from the body'),
 'quadrupede': ('It stands on four very short stubby legs, clearly apart from each other with gaps between them, with an enormous round head at the right end bigger than all the rest of the body, a tiny round body, and a tiny short tail held up at the left end',
                'It stands on all four slim legs, clearly apart from each other with gaps between them, with a very big head at the right end, a small light body with a horizontal back, and the tail held up and away from the body at the left end'),
 'ave': ('It is a tiny fluffy round chick standing on two very short thin legs, with an enormous round head bigger than all the rest of the body, a small short beak pointing right, two tiny stubby wings held away from the body, and a very short tail sticking out to the left',
         'It is a small round young bird standing on two thin legs, with a very big head, the beak pointing right, two small wings slightly open and held away from the body, and a short tail sticking out to the left'),
 'serpente': ('It is a tiny limbless baby snake with absolutely no arms and no legs: a short thick body lying on the ground in one single small flat coil like a plate, a very short neck rising from the coil, an enormous round head bigger than the coil, and the tiny tip of the tail coming out of the coil at the left, lifted up',
              'It is a limbless young snake with absolutely no arms and no legs: the lower half of its body lies on the ground in one flat coil like a plate, a neck rises from the coil in a gentle S curve and holds up a very big round head, and the tip of the tail comes out of the coil at the left, lifted up'),
 'fantasma': ('It is a tiny floating baby spirit hovering in the air: one single round ball that is its head and its whole body, with the face on the ball itself, narrowing straight into one single very short curved tail at the bottom, like a comma, with two very tiny arms at the sides, absolutely no neck, no legs and no feet, and the ribbon is tied around the thin base of the tail',
              'It is a small floating young spirit hovering in the air: one single big round ball that is its head and its whole body, with the face on the ball itself, narrowing straight into one single short curved tail at the bottom, like a comma, with two tiny arms at the sides, absolutely no neck, no legs and no feet, and the ribbon is tied around the thin base of the tail'),
 'inseto': ('It is a tiny chunky baby insect seen from the side, low to the ground: an enormous round head at the right bigger than all the rest, a tiny round body at the left, six very short stubby legs all touching the ground with gaps between them, and two short antennae',
            'It is a small chunky young insect seen from the side, low to the ground: a very big round head at the right, a small middle and a round abdomen at the left, six short legs all touching the ground with gaps between them, and two antennae'),
 'golem': ('It is a tiny chunky living statue: one small round block of a body with a big face on it and no neck, two short thick arms with round fists held away from the body, and two very short thick legs apart from each other',
           'It is a small chunky living statue: one broad block of a body with the face on its upper part and no neck, two thick arms with round fists held away from the body, and two short thick legs apart from each other'),
 'anfibio': ('It is a tiny round baby frog sitting on the ground: an enormous wide round head bigger than all the rest of the body, with a wide mouth and two big round eyes bulging on top of the head, two tiny folded hind legs at the left, and two tiny front legs at the right',
             'It is a small low wide young frog sitting on the ground: a very wide flat head-body with a wide mouth, two big round eyes bulging on top of the head, two folded hind legs with feet at the left, and two front legs at the right'),
}
PROPRIO = {  # o que cada idade muda em quem não segue a regra da família
 'anfibio.mare': ('It is a tiny round baby amphibian standing on four tiny short legs apart from each other, with an enormous wide round head bigger than all the rest of the body, two big round eyes on top of the head, and the same tail raised at the left, short, opening at the tip into a small round bowl full of clear blue water',
                  'It is a small young amphibian standing on four short legs apart from each other, with a very wide head, two big round eyes on top of the head, and the same tail raised high at the left, opening at the tip into a round bowl full of clear blue water'),
 'anfibio.sombra': ('It is a tiny round baby salamander standing on four tiny short legs apart from each other, with an enormous wide round head bigger than all the rest of the body, two big round eyes, very short feathery gills at the sides of the head, and a short tail lifted at the left',
                    'It is a small young salamander standing on four short legs apart from each other, with a very wide head, two big round eyes, feathery gills at the sides of the head, and a flat tail lifted at the left'),
 'inseto.neutro': ('It is a tiny baby caterpillar seen from the side, low to the ground: an enormous round head at the right bigger than all the rest, two tiny round body segments in a row to the left, and four very short legs touching the ground with gaps between them',
                   'It is a small young caterpillar seen from the side, low to the ground: a very big round head at the right, three round body segments in a row to the left, and short legs touching the ground with gaps between them'),
}
MUDA = {
 'filhote': 'Image 1 redrawn as a tiny newborn baby of the very same species, with the same colours, the same markings and the same materials. {p}. Everything that grows on it (ears, horns, crest, mane, fins, leaves, crystals, shell, tail) is still very small, short and rounded, like little buds. Chubby cheeks, very cute and curious. It wears the same cream {l}, very small. ',
 'jovem': 'Image 1 redrawn as a half-grown youngster of the very same species, with the same colours, the same markings and the same materials. {p}. Everything that grows on it (ears, horns, crest, mane, fins, leaves, crystals, shell, tail) is about half as big as in image 1. Lively, light and playful. It wears the same cream {l}, small. ',
 'veterano': 'Image 1 redrawn as the grand old veteran of the very same species, with the same colours, the same markings and the same materials, in the same pose. {p}. It is bigger, broader and sturdier than in image 1, and everything that grows on it (ears, horns, crest, mane, fins, leaves, crystals, shell, tail) is longer, fuller and more majestic. Its eyebrows, cheeks and chin have a touch of silver-white. Kind, calm and proud. It wears the same cream {l}, longer, with long loose ends, and one small round golden brooch pinned on the knot. ',
}
IGUAL = ('The face has two very large round shiny eyes far apart, exactly like the eyes in image 1, with a coloured iris and one white glint, and a small closed mouth. Friendly and brave, never scary. Three-quarter view, facing right like image 1, the whole body visible, filling most of the picture with a small empty margin all around. '
         'It is painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1, with clean, bright and luminous colours and a thin outline in a dark tone of the colour of the body itself. ' + FUNDO)


def pedido(chave, idade):
    corpo = chave.split('.')[0]; i = {'filhote': 0, 'jovem': 1}.get(idade)
    p = POSTURA[corpo] if i is None else PROPRIO.get(chave, CURTO[corpo])[i]
    if i is None and chave in PROPRIO: p = adulto(chave).split('. ')[1]
    return MUDA[idade].format(p=p, l='ribbon' if corpo in ('bolota', 'golem', 'fantasma') else 'scarf') + IGUAL


if __name__ == '__main__':
    so = sys.argv[3].split(',') if len(sys.argv) > 3 else None; J = {}
    for idade in sys.argv[2].split(','):
        for k in E:
            n = k.replace('.', '-')
            if n in A and (not so or n in so or k.split('.')[0] in so): J[f'{n}-{idade}'] = dict(cru=1, w=640, h=640, n=8, refs=[A[n]], p=pedido(k, idade))
    json.dump(J, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1); print(len(J))
