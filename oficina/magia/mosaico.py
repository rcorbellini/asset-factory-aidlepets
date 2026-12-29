"""mosaico de folhas: mosaico.py saida.png larg arquivos..."""
import sys
from PIL import Image, ImageDraw
out, w, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims=[]
import os
for f in [f for f in fs if os.path.exists(f)]:
    im=Image.open(f).convert('RGB'); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); d=ImageDraw.Draw(im); d.rectangle((0,0,8+7*len(f.split('/')[-1]),14),fill='white'); d.text((3,1),f.split('/')[-1],fill='black'); ims.append(im)
H=sum(i.height+4 for i in ims); S=Image.new('RGB',(w,H)); y=0
for i in ims: S.paste(i,(0,y)); y+=i.height+4
S.save(out)
