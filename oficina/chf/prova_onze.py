"""os onze filhos na frente, dois de cada vez atrás. uso: prova_onze.py SAIDA [calmo|bote] [humor]"""
import sys; sys.path[:0]=['chf','mon','.']
from PIL import Image
import rainha_nova as R
ks=['dragao','kraken','ent','golem','mamute','grifo','avetrovao','escorpiao','devoradorrei','saporei','sombra']; bo=sys.argv[2] if len(sys.argv)>2 else 'calmo'; hu=sys.argv[3] if len(sys.argv)>3 else 'calma'
out=[]
for i,k in enumerate(ks):
    tr=[(ks[(i+1)%11],hu!='calma'),(ks[(i+2)%11],hu=='ferida')]
    out.append(R.prova(k,tr,humor=hu,bote=bo))
w,h=out[0].size; z=Image.new('RGB',(w*6,(h-40)*2),(104,126,92))
for i,o in enumerate(out): z.paste(o.convert('RGB').crop((0,40,w,h)),(i%6*w,i//6*(h-40)))
z.save(sys.argv[1]); print(z.size)
