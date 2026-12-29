import sys; sys.path[:0]=['chf','mon','.']
import numpy as np
from PIL import Image
import rainha_nova as R
bg=(104,126,92,255); out=[]
for jeito, g, x, y, bo in (('erguida',-6,46,-8,'calmo'),('batida',-36,48,-20,'bote'),('batida',-46,50,-26,'bote')):
    R.CAUDA[jeito]=(g,x,y); q,(px,py)=R.cauda(jeito); s=R.prova('mamute',[('kraken',False),('dragao',False)],fundo=(0,0,0,0),bote=bo); f=Image.new('RGBA',(s.width,s.height),bg); l=Image.new('RGBA',f.size); l.paste(Image.fromarray(q),(R.PX-px,R.PY-py)); f.alpha_composite(l); f.alpha_composite(s); out.append(f)
    ys,xs=np.nonzero(q[...,3]); print(jeito,g,'x',xs.min()-px,xs.max()-px,'y',ys.min()-py,ys.max()-py)
w,h=out[0].size; z=Image.new('RGB',(w*len(out),h-40)); [z.paste(o.convert('RGB').crop((0,40,w,h)),(i*w,0)) for i,o in enumerate(out)]; z=z.resize((z.width*2,z.height*2),0); z.save(sys.argv[1]); print(z.size)
