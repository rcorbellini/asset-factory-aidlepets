"""a Rainha ferida: o que o gerador pintou de vermelho na barriga vira rachadura com a luz coral saindo de dentro (nada de sangue). uso: rainha_brasa.py ENTRADA SAIDA"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
def brasa(f):
    a = np.array(Image.open(f).convert('RGB')).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; yy, xx = np.mgrid[:640, :640]
    nac = ndi.binary_closing((a.min(2) > 168) & (yy > 180) & (yy < 535), iterations=9)  # a barriga de nácar, com as rachaduras dentro
    lab, _ = ndi.label(nac); t = np.bincount(lab.ravel()); t[0] = 0; nac = lab == t.argmax(); nac = ndi.binary_dilation(ndi.binary_fill_holes(nac), iterations=2)
    verm = (r > 130) & (r - g > 58) & (r - b > 24); risco = verm & nac & (yy < 535); risco |= ndi.binary_dilation(risco, iterations=1) & nac & (r - g > 26) & (yy < 535)
    d = ndi.distance_transform_edt(risco); o = a.copy(); borda = ndi.binary_dilation(risco, iterations=1) & ~risco & nac
    o[borda] = (112, 34, 60); o[risco] = (232, 78, 62); o[risco & (d > 1.5)] = (255, 138, 84); o[risco & (d > 3)] = (255, 214, 140)
    corte = verm & ~nac & (yy > 330) & (g > 40) & (b > 60) & (r > 170)  # a escama que falta na enroscada: a mesma luz, mais apagada
    corte = ndi.binary_opening(corte, iterations=1); lab, _ = ndi.label(corte); t = np.bincount(lab.ravel()); t[0] = 0; corte = np.isin(lab, np.nonzero((t > 30))[0]) & (np.minimum(g, b) > 60); return Image.fromarray(o.astype('uint8')), risco
if __name__ == '__main__': im, m = brasa(sys.argv[1]); im.save(sys.argv[2]); print(m.sum())
