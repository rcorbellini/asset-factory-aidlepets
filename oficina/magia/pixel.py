"""o tamanho do pixel da pintura: a distância mais comum entre bordas fortes. uso: pixel.py arquivos"""
import sys, numpy as np
from PIL import Image
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGB')).astype(float); out=[]
    for eixo in (1,0):
        d=np.abs(np.diff(a,axis=eixo)).max(2); p=d.sum(1-eixo); p=p-np.convolve(p,np.ones(21)/21,'same'); ac=[(p[:-k]*p[k:]).mean()/(p*p).mean() for k in range(2,14)]; out.append(' '.join(f'{k}:{v:.2f}' for k,v in zip(range(2,14),ac)))
    print(f.split('/')[-1]); print('  x',out[0]); print('  y',out[1])
