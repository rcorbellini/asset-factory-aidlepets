import sys, time; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from limpa import mascara
from corta import encolhe, contorno, franja, fina
from recorte import recorta
def T(n, f):
    t=time.time(); r=f(); print(n, round(time.time()-t,2), flush=True); return r
im=Image.open('chf/ref/dragao.png').convert('RGB'); a=np.array(im)
m=T('recorta', lambda: recorta(a, buraco=70))
T('edt', lambda: ndi.distance_transform_edt(~m, return_indices=True)[1])
c=T('encolhe', lambda: encolhe(im, 225, 193))
al=np.array(Image.fromarray(m.astype('uint8')*255).resize((225,193), Image.BOX))>100
q=np.dstack([c, al.astype('uint8')*255]); bg=np.median(a[:10].reshape(-1,3),0)
q=T('franja', lambda: franja(q,bg,1,True))
T('contorno', lambda: contorno(q,.72))
