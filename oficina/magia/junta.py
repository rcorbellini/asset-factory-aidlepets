"""junta quadros escolhidos de folhas diferentes numa folha só, com o fundo de uma cor. uso: junta.py SAIDA fundo(hex) arq:quadro ..."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
def quadro(arq, q, n=4):
    im = Image.open(arq).convert('RGB'); a = np.asarray(im).astype(int); W = im.width // n; bg = np.median(np.concatenate([a[:12].reshape(-1,3), a[-12:].reshape(-1,3)]), 0)
    c = a[:, q*W:(q+1)*W]; return c, bg
if __name__ == '__main__':
    out, fundo, itens = sys.argv[1], sys.argv[2].lstrip('#'), sys.argv[3:]; F = np.array([int(fundo[i:i+2],16) for i in (0,2,4)]); cs = []
    for it in itens:
        f, q = it.rsplit(':',1); c, bg = quadro(f, int(q)); d = np.abs(c-bg).max(2); m = np.clip((d-14)/22, 0, 1)[...,None]; cs.append((c*m + F*(1-m)).round().astype('uint8'))
    Image.fromarray(np.concatenate(cs,1)).save(out); print(out)
