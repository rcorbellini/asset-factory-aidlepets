"""autor_mapas.py: as camadas e a receita dos dois mapas. O número de cada pixel diz o que se mexe"""
import json, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
R = '/home/rcorbellini/aidlepets-bosque/docs/cenas/mapas/'
def poli(shape, pts): im = Image.new('L', (shape[1], shape[0])); ImageDraw.Draw(im).polygon(pts, fill=1); return np.array(im) > 0
def caixa(shape, x0, y0, x1, y1): m = np.zeros(shape, bool); m[y0:y1, x0:x1] = True; return m
def grandes(m, n): lab, k = ndi.label(m, np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=k + 1); return m & (c[lab] >= n) & (lab > 0)
def salva(nome, L, rec):
    im = Image.fromarray(L.astype('uint8'), 'P'); r = np.random.default_rng(3); pal = [24, 22, 34, 90, 120, 80] + [int(v) for v in r.integers(70, 255, 3 * 60)]; im.putpalette(pal + [0] * (768 - len(pal))); im.save(R + nome + '/camadas.png', optimize=True)
    linhas = ['{']; ks = list(rec)
    for i, k in enumerate(ks):
        v = rec[k]; fim = ',' if i < len(ks) - 1 else ''
        if isinstance(v, list) and v and isinstance(v[0], (dict, list)): linhas += [f' "{k}": ['] + ['  ' + json.dumps(q, ensure_ascii=False) + (',' if j < len(v) - 1 else '') for j, q in enumerate(v)] + [' ]' + fim]
        elif isinstance(v, dict): q = list(v.items()); linhas += [f' "{k}": {{'] + [f'  "{a}": ' + json.dumps(b, ensure_ascii=False) + (',' if j < len(q) - 1 else '') for j, (a, b) in enumerate(q)] + [' }' + fim]
        else: linhas.append(f' "{k}": ' + json.dumps(v, ensure_ascii=False) + fim)
    open(R + nome + '/receita.json', 'w').write('\n'.join(linhas + ['}']) + '\n')
def vale():
    a = np.array(Image.open(R + 'vale/pintura.png').convert('RGB')).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; s = a.shape[:2]; L = np.zeros(s, int); yy, xx = np.mgrid[0:s[0], 0:s[1]]
    azul = (b > r + 40) & (b > 150) & (b >= g)
    mar = azul & (yy > 244) & ~caixa(s, 140, 244, 180, 262); L[grandes(mar, 30)] = 2
    rio = azul & caixa(s, 138, 88, 182, 262) & ~caixa(s, 130, 205, 156, 262); L[grandes(rio, 20)] = 3
    lav = (r > 190) & (r - b > 90) & (g < 150) & caixa(s, 258, 28, 312, 92); L[grandes(lav, 3)] = 4
    cri = (b > 170) & (r < 170) & caixa(s, 302, 184, 324, 208); L[grandes(cri, 6)] = 5
    rox = (b > 150) & (b > g + 50) & caixa(s, 260, 140, 278, 162); L[grandes(rox, 6)] = 6
    fon = (b > r + 30) & (b > 120) & caixa(s, 172, 176, 200, 188); L[grandes(fon, 4)] = 7
    esp = (a.min(2) > 205) & (ndi.binary_dilation(L == 2, iterations=2)) & (yy > 250); L[esp & (L == 0)] = 8
    luz = [[106, 187, 'janela'], [146, 65, 'janela'], [236, 212, 'tocha'], [258, 212, 'tocha'], [183, 126, 'vaga'], [189, 141, 'vaga'], [219, 154, 'vaga'], [137, 175, 'vaga'], [210, 214, 'vaga'], [200, 232, 'vaga'], [116, 213, 'vaga'], [281, 42, 'lava'], [313, 196, 'cristal'], [269, 150, 'roxo'], [117, 246, 'tocha']]
    salva('vale', L, {'moves': [{'move': 'calm', 'layers': [2]}, {'move': 'foam', 'layers': [8], 'water': [86, 168, 216]}, {'move': 'fall', 'layers': [3], 'flow': [0.15, 1]}, {'move': 'lava', 'layers': [4]}, {'move': 'shine', 'layers': [5]}, {'move': 'shine', 'layers': [6]}, {'move': 'calm', 'layers': [7]}],
        'lights': luz, 'glows': {'janela': ['#ffb45a', 12], 'tocha': ['#ffa04a', 9], 'vaga': ['#ffd76a', 5], 'lava': ['#ff7a3a', 20], 'cristal': ['#6fe8ff', 12], 'roxo': ['#c070ff', 10]},
        'marks': {'smoke': [[141, 46], [281, 34], [97, 166]], 'swim': [[40, 279], [215, 272]], 'birds': [[62, 40], [235, 26]]}})
def fronteira():
    a = np.array(Image.open(R + 'fronteira/pintura.png').convert('RGB')).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; s = a.shape[:2]; L = np.zeros(s, int); yy, xx = np.mgrid[0:s[0], 0:s[1]]
    bre = (b > r + 24) & (g > r + 14) & (r < 90) & caixa(s, 0, 204, 112, 256); L[grandes(bre, 30)] = 2
    oas = (b > r + 60) & (b > 150) & caixa(s, 268, 218, 314, 248); L[grandes(oas, 10)] = 3
    port = ((xx - 162.5) / 13) ** 2 + ((yy - 144.5) / 14) ** 2 < 1; por = port & (b > 120) & (b > r - 10) & ((g > r + 20) | (b > g + 70)); L[grandes(ndi.binary_fill_holes(por), 40)] = 4
    vio = (b > 170) & (r > 110) & (g < 130) & caixa(s, 108, 250, 232, 284); L[grandes(vio, 6)] = 5
    luz = [[162, 144, 'portal'], [144, 146, 'tocha'], [181, 146, 'tocha'], [238, 152, 'tocha'], [264, 146, 'sol'], [130, 270, 'roxo'], [210, 264, 'roxo'], [170, 280, 'roxo']]
    salva('fronteira', L, {'moves': [{'move': 'calm', 'layers': [2]}, {'move': 'calm', 'layers': [3]}, {'move': 'swirl', 'layers': [4]}, {'move': 'shine', 'layers': [5]}],
        'lights': luz, 'glows': {'portal': ['#5ae8ff', 20], 'tocha': ['#ffa04a', 10], 'sol': ['#ffd76a', 10], 'roxo': ['#b050ff', 14]},
        'marks': {'smoke': [], 'stars': [[41, 6], [112, 11], [186, 9], [210, 12], [303, 20], [265, 8]]}})
vale(); fronteira()
import sys
S = '/tmp/claude-1000/s/905935378736/scratchpad/'
cv = Image.new('RGB', (324 * 6, 288 * 3))
for i, n in enumerate(('vale', 'fronteira')):
    p = np.array(Image.open(R + n + '/pintura.png').convert('RGB')); l = np.array(Image.open(R + n + '/camadas.png')); cor = np.random.default_rng(1).integers(60, 255, (20, 3)); q = p // 3; q[l > 0] = cor[l[l > 0]]; cv.paste(Image.fromarray(q.astype('uint8')).resize((972, 864), Image.NEAREST), (i * 972, 0))
cv.save(S + 'mcam.png')
