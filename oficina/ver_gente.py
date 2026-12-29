import numpy as np, sys
from PIL import Image
from bancas import pessoa
from monta_bancas import GENTE
from niveis import nivel, W, H, X, Y
S='/tmp/claude-1000/s/905935378736/scratchpad/'
z=4; ks=list(GENTE); lvs=[1,2,3,5,7,9]
cv=Image.new('RGB',(len(lvs)*92*z,4*76*z),(150,146,170))
for j,k in enumerate(ks):
    ps=pessoa(k,GENTE[k])
    for i,lv in enumerate(lvs):
        b,sm=nivel(k,lv); im=Image.new('RGBA',(W,H),(150,146,170,255)); q,cx,by=ps[i%4]
        im.alpha_composite(b); g=Image.new('RGBA',(W,H)); g.alpha_composite(q,(max(0,round(X-cx)),Y-14-by)); a=np.array(g); a[Y-19:,:,3]=0; im.alpha_composite(Image.fromarray(a))
        cv.paste(im.convert('RGB').crop((20,46,112,122)).resize((92*z,76*z),Image.NEAREST),(i*92*z,j*76*z))
cv.save(S+'gente.png'); print(cv.size,[ (q.size,cx,by) for q,cx,by in ps])
