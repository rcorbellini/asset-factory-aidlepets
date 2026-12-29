"""passo 2: as quatro poses que faltam de cada bicho, uma por imagem, a partir do desenho escolhido. uso: poses.py pNN.json chave1,chave2 [so=b,c]"""
import json, os, sys
import numpy as np
from PIL import Image
from mon.fichas import F, B, C, D, E_
from mon.ref import referencia
os.makedirs('mon/ref', exist_ok=True)
def pedido(t): return f"The same small monster of image 1, in exactly the same hand-pixeled art style, brush language, pixel density, thin dark blue outlines and colours as image 1, exactly the same creature with the same face, the same proportions and the same size, facing right, now in a new pose: {t}. The whole creature is visible with empty space around it. The background stays one plain flat colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines. No text."
def monta(ks, so='bcde'):
    P = {}
    for k in ks:
        if not F.get(k): print('sem desenho:', k); continue
        f, i, esp, anda, ataca, troca = F[k]; n = k.replace('.', '_'); referencia(f + '.png', i, esp, f'mon/ref/{n}.png')
        base = dict(b=B[anda], c=C[ataca], d=D[ataca], e=E_)
        for p in so: P[f'{n}-{p}'] = dict(cru=1, w=384, h=320, n=6, refs=[f'mon/ref/{n}.png'], p=pedido(troca.get(p, base[p])))
    return P
if __name__ == '__main__':
    ks = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != 'todos' else [k for k in F if F[k]]
    P = monta(ks, sys.argv[3] if len(sys.argv) > 3 else 'bcde'); json.dump(P, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1); print(len(P), 'poses de', len(ks))
