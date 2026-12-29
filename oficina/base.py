import sys;sys.path.insert(0,'/tmp/claude-1000/s/905935378736/scratchpad')
import numpy as np
from PIL import Image,ImageDraw
src=open('/tmp/claude-1000/s/905935378736/scratchpad/fim.py').read()
exec(src[src.index('def pal('):src.index("o=Image.new('RGB',(4*382")],globals())
def reduz(im):
    x=np.array(im);p=pal(im,170);r,e=perto(x,p);w=x.reshape(-1,3)[np.argsort(-e)[:4200]].reshape(60,70,3)
    p=np.vstack([p,pal(Image.fromarray(w),70)]);r,e=perto(x,p);return Image.fromarray(p[r].reshape(x.shape).astype('uint8'))
a=Image.open('r5/txt3_52.png').convert('RGB')
# o ponto do meio de cada célula, com a mediana 3x3: guarda a borda dura
x=np.array(a);H,W=600,376
ys=((np.arange(H)+.5)*x.shape[0]/H).astype(int);xs=((np.arange(W)+.5)*x.shape[1]/W).astype(int)
st=np.stack([x[np.clip(ys+dy,0,x.shape[0]-1)][:,np.clip(xs+dx,0,x.shape[1]-1)] for dy in(-1,0,1) for dx in(-1,0,1)]).astype(int)
lum=st.sum(3);k=np.argsort(lum,0)[4];med=np.take_along_axis(st,k[None,...,None],0)[0].astype('uint8')
globals().update(K1=150,K2=70);im=reduz(Image.fromarray(med));im.save('bosque-base.png')
box=a.resize((W,H),Image.BOX)
o=Image.new('RGB',(1500,900));o.paste(im.crop((180,40,376,260)).resize((784,880),0),(0,0));o.paste(box.crop((180,40,376,260)).resize((784,880),0),(790,0));o.save('z.png')
g=im.resize((1128,1800),0);d=ImageDraw.Draw(g)
for i in range(0,376,25):d.line((i*3,0,i*3,1800),fill=(255,0,0) if i%100==0 else (255,255,255));d.text((i*3+2,2),str(i),fill='red')
for i in range(0,600,25):d.line((0,i*3,1128,i*3),fill=(255,0,0) if i%100==0 else (255,255,255));d.text((2,i*3+2),str(i),fill='red')
g.crop((0,0,1128,900)).save('g1.png');g.crop((0,900,1128,1800)).save('g2.png')
