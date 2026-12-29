"""perto.py SAIDA zoom chave:pose,…: células ampliadas, lado a lado, aparadas"""
import json, sys, os
from PIL import Image, ImageDraw
R=os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); rec=json.load(open(R+'/receita.json'))['bichos']; N='a e b c d r fa fe fb fc fd x'.split(); out,z=sys.argv[1],float(sys.argv[2]); ims=[]
for j in sys.argv[3].split(','):
    k,p=j.split(':'); r=rec[k]; w,h=r['celula']; im=Image.open(f'{R}/{k}.png').convert('RGBA'); i=N.index(p); c=im.crop((i%6*w,i//6*h,i%6*w+w,i//6*h+h)); c=c.crop(c.getbbox()); ims.append((j,c.resize((int(c.width*z),int(c.height*z)),Image.NEAREST)))
C=int(sys.argv[4]) if len(sys.argv)>4 else len(ims); W=max(i.width for _,i in ims)+8; H=max(i.height for _,i in ims)+18; o=Image.new('RGB',(C*W,-(-len(ims)//C)*H),(120,140,110)); d=ImageDraw.Draw(o)
for n,(j,i) in enumerate(ims): o.paste(i,(n%C*W+4,n//C*H+16),i); d.text((n%C*W+3,n//C*H+2),j,fill=(255,255,0))
o.save(out); print(o.size)
