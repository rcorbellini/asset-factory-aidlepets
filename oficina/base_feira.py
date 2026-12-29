"""A praça da Feira sem as bancas: a moldura (casas, plantas, portão) da pintura aprovada e o piso inteiro da versão sem bancas."""
import numpy as np, scipy.ndimage as ndi, subprocess, io
from PIL import Image
S='/tmp/claude-1000/s/905935378736/scratchpad/'
def antiga(n): return Image.open(io.BytesIO(subprocess.run(['git','-C','/home/rcorbellini/aidlepets-bosque','show','HEAD:docs/cenas/feira/'+n],capture_output=True,check=True).stdout))
A=np.array(antiga('pintura.png').convert('RGB')).astype(int); B=np.array(Image.open('corte/feiraChao_71.png').convert('RGB')).astype(int); L=np.array(antiga('camadas.png'))
corpo=np.isin(L,[2,3,4,5,6]); plantas=np.isin(L,range(7,90))
def piso(P):  # claro, sem saturação forte, do creme ao lilás
    mx,mn=P.max(2),P.min(2); return (P.sum(2)>330)&(mx-mn<62)
yy,xx=np.mgrid[0:600,0:376]
praca=(yy>=100)&(yy<=492)
def lilas(P): return (P[...,2]>P[...,0]+18)&(P[...,2]>P[...,1]+18)&(P.sum(2)>230)&(P[...,2]<190)  # a sombra das bancas antigas
pisoA=piso(A)|lilas(A)|ndi.binary_dilation(corpo,iterations=3)
ok=pisoA&piso(B)&praca&~plantas
ok=ndi.binary_opening(ok,iterations=1)
l,n=ndi.label(ok); alvo=l==l[300,188]
troca=ndi.binary_closing(np.pad(alvo,4),iterations=2)[4:-4,4:-4]&praca&~plantas&(piso(B)|ndi.binary_dilation(corpo,iterations=16))
troca=ndi.binary_fill_holes(troca)&~plantas
ruim=troca&~piso(B); print('não-piso dentro da troca',ruim.sum())
ref=troca&~ndi.binary_dilation(corpo,iterations=26)
d=np.median((A-B)[ref],axis=0); print('tom',d,troca.sum())
out=A.copy(); out[troca]=np.clip(B[troca]+d,0,255)
np.save('corte/feira_alvo.npy',troca)
Image.fromarray(out.astype('uint8')).save(S+'feira-base.png')
q=Image.new('RGB',(376*3+8,600)); q.paste(Image.fromarray(A.astype('uint8')),(0,0)); q.paste(Image.open(S+'feira-base.png'),(380,0)); v=out.copy(); e=troca^ndi.binary_erosion(troca); v[e]=[255,0,255]; v[ruim]=[255,0,0]; q.paste(Image.fromarray(v.astype('uint8')),(760,0)); q.resize((q.width*3//2,900),Image.NEAREST).save(S+'feira-base3.png')
