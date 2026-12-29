"""todas.py: as oito pinturas do sol, da mistura de duas da mesma planta, com os remendos (x, y, raio, de qual pintura) na grade de 752 × 1200."""
import sys;sys.path[:0]=['/home/rcorbellini/gerador-cenarios','/home/rcorbellini/gerador-cenarios/sol']
import numpy as np
from PIL import Image
from tom_quente import lab,rgb
from reduz import pal,perto
G='/home/rcorbellini/gerador-cenarios/sol/'
F={ # forma, cor, k, kl, teto, remendos, bandeiras azuis de
'praca':('V_3','M_1',.45,.15,0,[(670,410,62,'M_1'),(6,60,40,'M_1')],None),
'praia':('M_1','V_1',.35,.3,.95,[],None),
'dunas':('M_3','V_3',.45,.45,.93,[],None),
'campo':('M_3','V_3',.45,.45,.93,[],None),
'arena':('M_1','V_1',.4,0,.92,[],None),
'forte':('M_2','V_1',.25,.1,.92,[],'V_3'),
'pedreira':('V_3','M_1',.35,.15,.93,[],None),
'feira':('M_3','V_1',.45,.35,.92,[],None)}
def abre(t,n): return lab(np.asarray(Image.open(G+f'p/{t}{n}.png').convert('RGB'),float))
def faz(t):
    f,c,k,kl,teto,rem,azul=F[t];A,B=abre(t,f),abre(t,c)
    z=A.copy();z[...,1:]=A[...,1:]*(1-k)+B[...,1:]*k;z[...,0]=A[...,0]*(1-kl)+B[...,0]*kl
    Y,X=np.mgrid[0:1200,0:752]
    for x,y,r,n in rem:
        m=np.clip((r-np.hypot(X-x,Y-y))/14,0,1)[...,None];z=z*(1-m)+abre(t,n)*m
    if azul:
        q=abre(t,azul);m=(np.clip((-q[...,2]-.012)/.02,0,1)*(Y<330))[...,None];z[...,1:]=z[...,1:]*(1-m[...])+q[...,1:]*m
    if t=='praca':  # a flâmula é vermelha, como na pintura de sempre
        q=lab(np.asarray(Image.open(G+'ref/praca.png').convert('RGB'),float));m=((q[...,1]>.05)&(X>470)&(X<530)&(Y>1010)&(Y<1110))[...,None];z=np.where(m,q*[1.08,1,1]+[0,0,.02],z)
    if t=='campo': z[...,2]+=.014*np.clip(-z[...,1]/.03,0,1)  # a grama menos menta
    if teto:
        L=z[...,0];q=np.clip((L-(teto-.12))/.12,0,None);z[...,0]=np.where(L>teto-.12,teto-.12+.12*(1-np.exp(-q)),L)
    x=rgb(z);p=pal(Image.fromarray(x),170);r,e=perto(x,p);far=x.reshape(-1,3)[np.argsort(-e)[:16800]].reshape(240,70,3);p=np.vstack([p,pal(Image.fromarray(far),70)]);r,_=perto(x,p)
    im=Image.fromarray(p[r].reshape(x.shape).astype('uint8'));im.save(G+t+'.png');return im
if __name__=='__main__':
    O=[faz(t) for t in F];o=Image.new('RGB',(4*504,2*804))
    for i,p in enumerate(O):o.paste(p.resize((500,798),Image.LANCZOS),(i%4*504,i//4*804))
    o.save(sys.argv[1])
