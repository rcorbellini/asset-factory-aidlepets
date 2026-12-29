"""ver_poses.py SAIDA chave[,chave] [zoom]: as cinco poses reduzidas, sobre um chão claro"""
import sys; sys.path.insert(0,'.')
from mon.escolhas import *
from mon.corta import *
from mon.fichas import F
from PIL import Image
Z=int(sys.argv[3]) if len(sys.argv)>3 else 4; L=[]
for k in sys.argv[2].split(','):
    r=monta(fontes(k),T[k],F[k][3] in ('voa','flutua'),escalas=ESCALAS.get(k),tiras=TIRAS.get(k),buraco=BURACO.get(k,70),preta=k in PRETA); w=sum(v[0].shape[1]+4 for v in r.values()); h=max(v[0].shape[0] for v in r.values())+6; im=Image.new('RGBA',(w,h),(150,180,200,255)); x=0
    for v in r.values(): im.alpha_composite(Image.fromarray(v[0]),(x,h-3-v[0].shape[0])); x+=v[0].shape[1]+4
    L.append(im)
o=Image.new('RGB',(max(i.width for i in L),sum(i.height for i in L)),(150,180,200)); y=0
for i in L: o.paste(i.convert('RGB'),(0,y)); y+=i.height
o.resize((o.width*Z,o.height*Z),0).save(sys.argv[1])
