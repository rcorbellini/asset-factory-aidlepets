"""remendos.py: o que a pintura do jogo tem e a original em 752 × 1200 não: o tom da Feira, o lampião da Pedreira. E o terceiro boneco da Arena no sol. Grava ref/ e o sol de cada um."""
import sys,os,json;sys.path[:0]=['/home/rcorbellini/gerador-cenarios','/home/rcorbellini/gerador-cenarios/sol']
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from tom_quente import lab,rgb
G='/home/rcorbellini/gerador-cenarios/sol/';C=os.environ.get('CENAS','docs/cenas/')
arr=lambda f:np.asarray(Image.open(f).convert('RGB'),float)
def tom(t,sig=5,fora=None):  # o tom do jogo, por cima do detalhe da pintura grande
    a=arr(G+f'ref/{t}.png');b=arr(C+f'{t}/pintura.png')if arr(C+f'{t}/pintura.png').shape[0]==600 else None
    s=np.asarray(Image.fromarray(a.astype('uint8')).resize((376,600),Image.BOX),float);v=np.ones((600,376)) if fora is None else 1.-nd.binary_dilation(fora,iterations=2);v=v[...,None];d=nd.gaussian_filter((b-s)*v,(sig,sig,0))/np.maximum(nd.gaussian_filter(v,(sig,sig,0)),.05)
    return np.clip(a+d.repeat(2,0).repeat(2,1),0,255)
def salva(x,f): Image.fromarray(np.clip(x+.5,0,255).astype('uint8')).save(f)
def chao(x,cx,cy,rx,ry,dx,dy=0):  # copia o chão do lado, com a borda macia
    Y,X=np.mgrid[0:1200,0:752];m=np.clip(1.6-1.6*np.hypot((X-cx)/rx,(Y-cy)/ry),0,1)[...,None];return x*(1-m)+np.roll(x,(-dy,-dx),(0,1))*m
salva(tom('feira'),G+'base-feira.png')
# o lampião da Pedreira é o do Bosque
bl=np.array(Image.open(C+'bosque/camadas.png'));pl=np.array(Image.open(C+'pedreira/camadas.png'))
ys,xs=np.nonzero(pl==9);P=pl[ys.min():ys.max()+1,xs.min():xs.max()+1]==9
for n in(9,10):
    y,x=np.nonzero(bl==n);B=bl[y.min():y.max()+1,x.min():x.max()+1]==n;print(n,B.shape,P.shape,B.shape==P.shape and (B==P).mean())
    if B.shape==P.shape and (B==P).mean()>.97: o=(y.min(),x.min());break
m=P.repeat(2,0).repeat(2,1)[...,None];h,w=m.shape[:2];Y,X=2*ys.min(),2*xs.min()
for src,base,out in(('bosque/pintura.png',tom('pedreira',5,pl==9),'base-pedreira.png'),('bosque/sol.png',chao(arr(G+'pedreira.png'),594,704,22,34,-46),'pedreira.png')):
    l=arr(C+src)[2*o[0]:2*o[0]+h,2*o[1]:2*o[1]+w];base[Y:Y+h,X:X+w]=np.where(m,l,base[Y:Y+h,X:X+w]);salva(base,G+out)

# o terceiro boneco da Arena, que a manhã não pintou
al=np.array(Image.open(C+'arena/camadas.png'));r=json.load(open(C+'arena/receita.json'))['pieces']['dummy_2'];n=r['body'][0]
q=nd.binary_dilation((al==n).repeat(2,0).repeat(2,1),iterations=1);z=arr(G+'arena.png');v=lab(arr(G+'p/arenaV_1.png'));v[...,0]*=1.04;v[...,1:]*=1.15
z=chao(z,563,1022,30,24,0,46);salva(np.where(q[...,None],rgb(v).astype(float),z),G+'arena.png')
