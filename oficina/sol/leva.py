"""leva.py: põe a pintura grande e a do sol, com 240 cores, em docs/cenas/<lugar> (rodar da raiz do aidlepets)."""
import sys,os;sys.path.insert(0,'/home/rcorbellini/gerador-cenarios')
import numpy as np
from PIL import Image
from reduz import pal,perto
G='/home/rcorbellini/gerador-cenarios/sol/'
def p240(im):
    x=np.array(im.convert('RGB'));p=pal(im.convert('RGB'),170);r,e=perto(x,p);far=x.reshape(-1,3)[np.argsort(-e)[:16800]].reshape(240,70,3);p=np.vstack([p,pal(Image.fromarray(far),70)]);r,_=perto(x,p)
    return Image.fromarray(p[r].reshape(x.shape).astype('uint8'))
for t in sys.argv[1:]:
    base=G+f'base-{t}.png';base=base if os.path.exists(base) else G+f'ref/{t}.png'
    for f,o in((base,'pintura'),(G+t+'.png','sol')):p240(Image.open(f)).save(f'docs/cenas/{t}/{o}.png',optimize=True)
    print(t,flush=True)
