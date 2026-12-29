import sys;sys.path.insert(0,'/home/rcorbellini/gerador-cenarios')
import numpy as np
from PIL import Image
from tom_quente import lab,rgb
R='/home/rcorbellini/gerador-cenarios/r240/';S='/tmp/claude-1000/s/877454578875/scratchpad/rosto/'
A,B=[lab(np.asarray(Image.open(R+f'{n}_3.png').convert('RGB'),float)) for n in('manha','verao')]
O=[]
for k in(.35,.55):
    z=A.copy();z[...,1:]=A[...,1:]*(1-k)+B[...,1:]*k;z[...,0]=A[...,0]*(1-k*.6)+B[...,0]*k*.6
    Y,X=np.mgrid[0:1200,0:752];m=np.clip((70-np.hypot(X,Y*1.0))/20,0,1)[...,None]  # o cacho cor-de-rosa que a manhã inventou no canto
    z=z*(1-m)+B*m;im=Image.fromarray(rgb(z));im.save(R+f'junta_{int(k*100)}.png');O.append(im)
o=Image.new('RGB',(2270,1200))
for i,p in enumerate([Image.open('/home/rcorbellini/gerador-cenarios/r8/rancho_81.png').convert('RGB')]+O):o.paste(p,(i*759,0))
o.save(S+'junta.png')
