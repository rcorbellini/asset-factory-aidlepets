"""ver12.py CHAVE [zoom]: as doze células da folha de um chefão, ampliadas"""
import json, sys, os
from PIL import Image, ImageDraw
R=os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); r=json.load(open(R+'/receita.json'))['bichos']; S='/tmp/claude-1000/s/877454578875/scratchpad/chef/'
k=sys.argv[1]; z=int(sys.argv[2]) if len(sys.argv)>2 else 2; w,h=r[k]['celula']; im=Image.open(f'{R}/{k}.png').convert('RGBA'); N='a e b c d r fa fe fb fc fd x'.split()
g=im.resize((im.width*z,im.height*z),Image.NEAREST); o=Image.new('RGB',g.size,(120,140,110)); o.paste(g,(0,0),g); d=ImageDraw.Draw(o)
for i,n in enumerate(N): d.text((i%6*w*z+3,i//6*h*z+3),n,fill=(255,255,0))
o.save(f'{S}v12-{k}.png'); print(o.size)
