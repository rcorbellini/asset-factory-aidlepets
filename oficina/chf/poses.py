"""as poses de cada filho, uma por imagem, a partir da referência. uso: poses.py pNN.json chave1,chave2 [letras]"""
import json, sys
sys.path.insert(0, '.')
from chf.fichas import QUEM, POSE
FIM = " The background stays one plain flat colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
EST = "in exactly the same hand-pixeled art style, brush language, pixel density, thin dark navy outlines and colours as image 1"
def pedido(k, l, t):
    q = QUEM[k]
    if l == 'r': return f"A treasure prop for a video game, {EST}, which shows a {q}. There is no creature in the new picture, {t}. Small, alone and centred in the lower half of the picture, about half as wide as the creature of image 1." + FIM
    if l == 'f': return f"The same {q} of image 1, {EST}, exactly the same creature with the same face, the same proportions, the same size, the same place in the picture and the same pose, facing right, but now {t}. The whole creature is visible with empty space around it." + FIM
    return f"The same {q} of image 1, {EST}, exactly the same creature with the same face, the same proportions and the same size, facing right, now in a new pose: {t}. The whole creature is visible with empty space around it." + FIM
if __name__ == '__main__':
    ks = sys.argv[2].split(','); so = sys.argv[3] if len(sys.argv) > 3 else 'bcdefr'
    P = {f'{k}-{l}': dict(cru=1, w=672, h=576, n=8, refs=[f'chf/ref/{k}.png'], p=pedido(k, l, POSE[k][l])) for k in ks for l in so}
    json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
