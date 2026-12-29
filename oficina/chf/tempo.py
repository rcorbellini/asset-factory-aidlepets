import sys, time; sys.path[:0] = ['chf', 'mon', '.']
t=time.time()
import numpy as np
from limpa import mascara
print('import', round(time.time()-t,1), flush=True); t=time.time()
im, m = mascara('dragao','a'); print('mascara', round(time.time()-t,1), flush=True); t=time.time()
from monta import reduz, largura
from fichas import ESC
from corta import encolhe, contorno, paleta, franja
esc=largura('dragao')/ESC['dragao'][2]; print('esc', esc, round(time.time()-t,1), flush=True); t=time.time()
q=reduz(im,m,esc); print('reduz', round(time.time()-t,1), flush=True); t=time.time()
paleta([q],54,10); print('paleta', round(time.time()-t,1), flush=True)
