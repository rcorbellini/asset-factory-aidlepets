"""tira de uma folha de propostas o desenho escolhido e o põe sozinho numa tela de 384 x 320, com o mesmo fundo: é a referência das poses.
ESCOLHA: chave -> (arquivo, qual da esquerda para a direita, espelha)"""
import sys, json, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.expanduser('~/gerador-cenarios'))
from recorte import recorta
W, H, PE = 384, 320, 292  # o pé
def caixas(im, n=4):
    """as caixas dos n bichos de uma folha: as peças soltas (a faísca, a gota) vão para o corpo mais perto"""
    s = im.resize((im.width // 2, im.height // 2), Image.BOX); m = recorta(np.array(s), buraco=60); lab, k = ndi.label(ndi.binary_dilation(m, iterations=2)); area = np.bincount(lab.ravel(), minlength=k + 1); area[0] = 0
    ids = [i for i in np.argsort(-area)[:n] if area[i] > .12 * area.max()]; obj = ndi.find_objects(lab); cx = {i: (obj[i - 1][1].start + obj[i - 1][1].stop) / 2 for i in ids}; box = {i: [obj[i - 1][1].start, obj[i - 1][0].start, obj[i - 1][1].stop, obj[i - 1][0].stop] for i in ids}
    for j in range(1, k + 1):
        if j in ids or area[j] < 14: continue
        o = obj[j - 1]; c = (o[1].start + o[1].stop) / 2; i = min(ids, key=lambda q: max(box[q][0] - c, c - box[q][2], 0) * 4 + abs(cx[q] - c)); b = box[i]
        if max(box[i][0] - o[1].stop, o[1].start - box[i][2]) > 22: continue
        box[i] = [min(b[0], o[1].start), min(b[1], o[0].start), max(b[2], o[1].stop), max(b[3], o[0].stop)]
    return [[v * 2 for v in box[i]] for i in sorted(ids, key=lambda q: cx[q])]
def referencia(path, i, espelha=False, sai=None, escala=1.0):
    im = Image.open(path).convert('RGB'); bs = caixas(im); b = bs[i]; esq = bs[i - 1][2] if i else 0; dir = bs[i + 1][0] if i + 1 < len(bs) else im.width
    m = 22; x0 = max(b[0] - m, (esq + b[0]) // 2, 0); x1 = min(b[2] + m, (dir + b[2]) // 2, im.width); y0 = max(0, b[1] - m); y1 = min(im.height, b[3] + m)
    c = im.crop((x0, y0, x1, y1)); a = np.array(im); fundo = tuple(int(v) for v in np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0))
    al = np.ones((c.height, c.width)); f = 12
    for k in range(f): v = (k + 1) / (f + 1); al[k] = np.minimum(al[k], v); al[-1 - k] = np.minimum(al[-1 - k], v); al[:, k] = np.minimum(al[:, k], v); al[:, -1 - k] = np.minimum(al[:, -1 - k], v)
    if escala != 1: nv = (round(c.width * escala), round(c.height * escala)); c = c.resize(nv, Image.LANCZOS); al = np.array(Image.fromarray((al * 255).astype('uint8')).resize(nv, Image.BILINEAR)) / 255
    cv = Image.new('RGB', (W, H), fundo); w = (b[2] - b[0]) * escala; x = round(W * .47 - w / 2 - (b[0] - x0) * escala); y = round(PE - (b[3] - y0) * escala); cv.paste(c, (x, y), Image.fromarray((al * 255).astype('uint8')))
    if espelha: cv = cv.transpose(Image.FLIP_LEFT_RIGHT)
    if sai: cv.save(sai)
    return cv, (b[2] - b[0], b[3] - b[1])
