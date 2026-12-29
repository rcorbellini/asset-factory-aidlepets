"""tom_mapas.py: puxa os dois mapas para o tom dos lugares (menos cor, a sombra lilás, a luz quente). Guarda a pintura crua em corte/"""
import os, sys, shutil, numpy as np
from PIL import Image
R='/home/rcorbellini/aidlepets-bosque/docs/cenas/mapas/'
def grade(a, sat=.74, roxo=.25, quente=.08, esc=.02):
    a=np.asarray(a).astype(float)/255; l=(a@[.3,.59,.11])[...,None]; c=l+(a-l)*sat
    sh=(1-l)**1.6; c=c*(1-roxo*sh)+np.array([.17,.13,.30])*roxo*sh
    hi=l**2; c=c*(1-quente*hi)+np.array([1.0,.93,.80])*quente*hi
    return (np.clip(c*(1-esc),0,1)*255).round().astype('uint8')
for n in ('vale','fronteira'):
    cru=f'corte/mapa-{n}-cru.png'
    if not os.path.exists(cru): shutil.copy(R+n+'/pintura.png',cru)
    Image.fromarray(grade(Image.open(cru).convert('RGB'))).save(R+n+'/pintura.png',optimize=True)
print(grade(np.array([[[86,168,216]]])))
