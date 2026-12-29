import sys; sys.path[:0]=['chf','mon','.']
import numpy as np
from PIL import Image, ImageDraw
import rainha_nova as R
ks=[k for k in R.E.CABECAS]; print(ks)
w,h=150,190; z=Image.new('RGB',(w*len(ks),h*2),(104,126,92))
for i,k in enumerate(ks):
    for j,b in enumerate(('calmo','bote')):
        q=Image.fromarray(R.da_fase(k,b).jogo()).crop((180,60,180+w,60+h)); z.paste(q,(i*w,j*h),q); ImageDraw.Draw(z).text((i*w+2,j*h+2),k,fill=(255,255,255))
z.crop((0,0,w*6,h*2)).resize((w*12,h*4),0).save(sys.argv[1]); z.crop((w*6,0,w*len(ks),h*2)).resize((w*2*(len(ks)-6),h*4),0).save(sys.argv[2])
