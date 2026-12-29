import sys; sys.path.insert(0,'.')
import numpy as np
from PIL import Image
from recorte import folha
from ver_feira import tom
S='/tmp/claude-1000/s/905935378736/scratchpad/fum/'
B=Image.open('/home/rcorbellini/aidlepets-bosque/docs/cenas/bosque/pintura.png').convert('RGBA')
V=Image.open('/home/rcorbellini/aidlepets-bosque/docs/cenas/vulcao/pintura.png').convert('RGBA')
P=Image.open('/home/rcorbellini/aidlepets-bosque/docs/cenas/praia/pintura.png').convert('RGBA')
def bicho(f,k):
    im=Image.open(f); return Image.fromarray(folha(f,round(im.width/k),round(im.height/k)))
rows=[]
for k in (4.5,5.4,6.4):
    for key,bg,ys in (('joaninha',B,(300,520)),('magmazinho',V,(300,520)),('caranguejo',P,(300,520))):
        crop=bg.crop((0,ys[0]-60,376,ys[0]+20)).copy()
        x=4
        for f in [f'mon/{key}-1.png']+[f'r82/U{key}{j}_81.png' for j in (1,2,3,4)]:
            b=tom(bicho(f,k),.92,(.95,.93,1.0),1.04); bb=b.getbbox(); b=b.crop(bb)
            crop.alpha_composite(b,(x,max(0,76-b.height))); x+=72
        rows.append(crop)
q=Image.new('RGB',(376*3+8,(80+4)*3),(20,20,24))
for i,r in enumerate(rows): q.paste(r.convert('RGB'),((i%3)*380,(i//3)*84))
q=q.resize((q.width*2,q.height*2),Image.NEAREST); q.save(S+'esc1.png'); print(q.size)
