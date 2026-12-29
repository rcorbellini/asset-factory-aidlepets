import sys; sys.path[:0]=['chf','mon','.']
import glob, numpy as np
from PIL import Image, ImageDraw
import rainha_nova as R
ks=['dragao','kraken','ent','golem','mamute','grifo','avetrovao','escorpiao','devoradorrei','saporei','sombra']
o=Image.new('RGB',(11*220,4*190),(104,126,92)); g=ImageDraw.Draw(o)
for i,k in enumerate(ks):
    fs=[f'chf/ref/tia-{k}-caido.png']+sorted(glob.glob(f'r14[567]/tia-{k}-caido_*.png'))
    for j,f in enumerate(fs):
        im=R.abre(f); m=R.inteiro(R.fina(im,70)); q=R.reduz(im,m,R.KT); o.paste(Image.fromarray(R.escuro(q)),(i*220,j*190),Image.fromarray(q[...,3])); g.text((i*220+2,j*190+2),f'{k} {j}',fill=(255,255,140))
o=o.resize((o.width,o.height)); o.save(sys.argv[1]); print(o.size)
