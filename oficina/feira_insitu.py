import sys, numpy as np
from PIL import Image
from bancas import pessoa
from monta_bancas import GENTE
from niveis import nivel, W, H, X, Y
from ver_feira import BASE, ORIG, PES, tom
S='/tmp/claude-1000/s/905935378736/scratchpad/'
SOMBRA=(84,66,141,115)
def banca(k, lv, pose=0):
    b,sm=nivel(k,lv); cv=Image.new('RGBA',(W,H)); q=np.zeros((H,W,4),'uint8'); q[sm]=SOMBRA; cv.alpha_composite(Image.fromarray(q)); cv.alpha_composite(b)
    p,cx,by=pessoa(k,GENTE[k])[pose]; g=Image.new('RGBA',(W,H)); g.alpha_composite(tom(p,.9,(.95,.93,1.0),1.05),(max(0,round(X-cx)),Y-14-by)); a=np.array(g); a[Y-19:,:,3]=0; cv.alpha_composite(Image.fromarray(a)); return cv
if __name__=='__main__':
    lvs=[int(v) for v in sys.argv[1].split(',')]; im=Image.new('RGB',(len(lvs)*380,600))
    for i,lv in enumerate(lvs):
        cv=BASE.copy().convert('RGBA')
        for k,(x,y) in PES.items():
            b=banca(k,lv,i%2); ox,oy=x-X,y-Y; c=b.crop((max(0,-ox),0,W,H)); cv.alpha_composite(c,(max(0,ox),oy))
        im.paste(cv.convert('RGB'),(i*380,0))
    im.save(S+sys.argv[2])
