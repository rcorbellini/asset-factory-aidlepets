"""O acabamento das idades que cresceram do adulto: a pintura por cima do rascunho de pet/cresce.py, sem mexer na pose nem na proporção.
uso: pede_acabamento.py SAIDA.json PASTA idade[,idade] [corpos ou chaves]"""
import sys, json, os; sys.path.insert(0, 'pet')
from especies import *
E_ = json.load(open('pet/escolhas.json'))['adulto']
MUDA = {
 'filhote': 'Image 1 cleaned up and finished as a polished painting of a tiny newborn baby. Keep exactly the same creature, the same pose, the same proportions with the enormous head and the very short limbs, the same silhouette, the same size and the same place on the canvas as image 1. Only the finish changes: its surface is softer, plainer and fluffier, with simpler and fewer markings, rounder edges, chubby rosy cheeks and an innocent, curious look. Nothing new grows on it. ',
 'veterano': 'Image 1 cleaned up and finished as a polished painting of a grand old veteran. Keep exactly the same creature, the same pose, the same proportions, the same silhouette, the same size and the same place on the canvas as image 1. Only the finish changes: its eyebrows, its cheeks and its chin have turned silver-white with age, its surface has a richer and more worn texture, its look is kind, calm and proud, and one small round golden brooch is pinned on the knot of its cream ribbon. Nothing new grows on it. ',
}
RESTO = ('The two eyes stay exactly where they are in image 1, very large, round and shiny, with a coloured iris and one white glint, and the mouth is small and closed. '
         'It is painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1, with clean, bright and luminous colours and a thin outline in a dark tone of the colour of the body itself. ' + FUNDO)
if __name__ == '__main__':
    so = sys.argv[4].split(',') if len(sys.argv) > 4 else None; J = {}
    for i in sys.argv[3].split(','):
        for k in E_:
            f = f'{sys.argv[2]}/{k}-{i}.png'
            if os.path.exists(f) and (not so or k in so or k.split('-')[0] in so): J[f'{k}-{i}'] = dict(cru=1, w=640, h=640, n=8, refs=[f], p=MUDA[i] + RESTO)
    json.dump(J, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1); print(len(J))
