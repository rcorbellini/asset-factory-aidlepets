import sys; sys.path[:0]=['chf','mon','.']
from PIL import Image
import rainha_nova as R
L=[('dragao','calma','calmo',[('kraken',0),('ent',0)]),('golem','furia','bote',[('grifo',1),('saporei',0)]),('avetrovao','ferida','bote',[('mamute',1),('escorpiao',1)]),('kraken','cansada','calmo',[('devoradorrei',0),('sombra',0)]),('ent','cansada-ferida','calmo',[('dragao',1),('golem',1)])]
out=[R.prova(f,a,humor=h,bote=b) for f,h,b,a in L]; w,h=out[0].size; z=Image.new('RGB',(w*3,(h-40)*2),(104,126,92))
for i,o in enumerate(out): z.paste(o.convert('RGB').crop((0,40,w,h)),(i%3*w,i//3*(h-40)))
z=z.resize((z.width*2,z.height*2),0); z.save(sys.argv[1]); print(z.size)
