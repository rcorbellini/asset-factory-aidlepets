import sys; sys.path[:0]=['chf','mon','.']
from PIL import Image
import rainha_nova as R
L=[('mamute','bate','calmo',[('kraken',0),('ent',0)]),('golem','bate-furia','calmo',[('dragao',1),('ent',0)]),('ent','bate-ferida','calmo',[('dragao',1),('golem',1)]),('sombra','cansada-ferida','calmo',[('dragao',1),('kraken',1)]),('grifo','cansada','calmo',[('golem',1),('mamute',0)]),('escorpiao','furia','bote',[('sombra',1),('saporei',0)])]
out=[R.prova(f,[(k,bool(c)) for k,c in a],h,bote=b) for f,h,b,a in L]
w,h=out[0].size; z=Image.new('RGB',(w*3,(h-40)*2)); [z.paste(o.convert('RGB').crop((0,40,w,h)),(i%3*w,i//3*(h-40))) for i,o in enumerate(out)]; z.resize((z.width*2,z.height*2),0).save(sys.argv[1]); print(z.size)
