"""recorta as peças soltas do ataque (quatro tempos por peça) para docs/cenas/monstros/golpes.png. uso: peca.py [prancha.png]"""
import sys; sys.path.insert(0, '.')
import json
from pathlib import Path
import numpy as np
from PIL import Image
import scipy.ndimage as ndi
from mon.corta import paleta
SAI = Path('/home/rcorbellini/aidlepets-bosque/docs/cenas/monstros')
# peça: (pasta, semente, largura do quadro cheio em px da pintura)
G = {'mordida': ('r91m', 1, 50), 'garra': ('r91m', 1, 50), 'pancada': ('r84', 91, 46), 'respingo': ('r84', 91, 46), 'agua': ('r84', 91, 48), 'fogo': ('r84', 91, 48), 'esporos': ('r84', 91, 48), 'choque': ('r84', 91, 48),
     'gelo': ('r84', 91, 46), 'luz': ('r84', 91, 46), 'poeira': ('r84', 91, 48), 'som': ('r84', 91, 44), 'folhas': ('r84', 91, 46), 'fumaca': ('r84', 91, 44), 'chama': ('r84', 91, 14)}
CEL, MEIO = (72, 64), (36, 32); ZOOM = .82
NATIVO = {'respingo': 'folha', 'agua': 'mare', 'fogo': 'brasa', 'esporos': 'folha', 'choque': 'raio', 'gelo': 'mare', 'luz': 'folha', 'som': 'sombra', 'folhas': 'folha', 'poeira': 'rocha'}
def solta(im):
    """a máscara: tudo o que foge do fundo liso (o meio de um anel é fundo também)"""
    a = np.array(im.convert('RGB')).astype(int); h, w = a.shape[:2]; bg = np.median(np.concatenate([a[:14].reshape(-1, 3), a[-14:].reshape(-1, 3)]), 0)
    d = np.abs(a - bg).max(2); return a, d > 26, bg
def quadros(im):
    """os quatro tempos: cada pedaço vai para o centro mais perto"""
    a, m, bg = solta(im); W = a.shape[1]; col = m.sum(0); cs = [W * (i + .5) / 4 for i in range(4)]
    for _ in range(12):
        x = np.arange(W); lab = np.abs(x[None] - np.array(cs)[:, None]).argmin(0); cs = [float((x[lab == i] * col[lab == i]).sum() / max(1, col[lab == i].sum())) if col[lab == i].sum() else cs[i] for i in range(4)]
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=3)); out = []
    com = ndi.center_of_mass(m, lab, range(1, n + 1)) if n else []; dono = {i + 1: int(np.abs(np.array(cs) - c[1]).argmin()) for i, c in enumerate(com)}
    for q in range(4): out.append(m & np.isin(lab, [i for i, d in dono.items() if d == q]))
    return a, out, bg, cs
def reduz(a, m, k, cx, cy):
    """cada célula vira a cor de maioria (mediana mais perto), com a cobertura de meio pixel"""
    H, W = m.shape; w, h = CEL; q = np.zeros((h, w, 4), 'uint8')
    for j in range(h):
        for i in range(w):
            x0, x1 = cx + (i - MEIO[0]) * k, cx + (i + 1 - MEIO[0]) * k; y0, y1 = cy + (j - MEIO[1]) * k, cy + (j + 1 - MEIO[1]) * k
            X0, X1, Y0, Y1 = max(0, round(x0)), min(W, round(x1)), max(0, round(y0)), min(H, round(y1))
            if X1 <= X0 or Y1 <= Y0: continue
            mm = m[Y0:Y1, X0:X1]
            if mm.mean() < .42: continue
            c = a[Y0:Y1, X0:X1][mm]; med = np.median(c, 0); q[j, i] = (*c[np.abs(c - med).sum(1).argmin()], 255)
    return q
def peca(nome):
    pasta, s, alvo = G[nome]; alvo = round(alvo * (1 if nome == 'chama' else ZOOM)); a, ms, bg, cs = quadros(Image.open(f'{pasta}/g_{nome}_{s}.png')); cheio = max(range(4), key=lambda i: np.ptp(np.nonzero(ms[i])[1]) if ms[i].any() else 0); xs = np.nonzero(ms[1])[1]; k = (xs.max() - xs.min() + 1) / alvo
    big = max((np.ptp(np.nonzero(m)[1]) + 1) / k for m in ms if m.any())
    if big > CEL[0] - 4: k *= big / (CEL[0] - 4)
    qs = []; ys = np.nonzero(np.any(ms, 0))[0]; cy = (ys.min() + ys.max()) / 2
    for i in range(4):
        y, x = np.nonzero(ms[i]); cyi = (y.min() + y.max()) / 2 if nome != 'chama' else y.max() - 20 * k; cx = (x.min() + x.max()) / 2; qs.append(reduz(a, ms[i], k, cx, cyi if nome in ('chama', 'som', 'mordida') else cy))
    pal = paleta(qs, 18, 2)
    for q in qs:
        mk = q[..., 3] > 0; c = q[mk][:, :3].astype(int); q[mk, :3] = pal[((c[:, None] - pal[None].astype(int)) ** 2 @ np.array([.3, .59, .11])).argmin(1)]
    return qs
if __name__ == '__main__':
    folha = Image.new('RGBA', (CEL[0] * 4, CEL[1] * len(G)))
    for j, n in enumerate(G):
        for i, q in enumerate(peca(n)): folha.alpha_composite(Image.fromarray(q), (i * CEL[0], j * CEL[1]))
        print(n, flush=True)
    folha.save(SAI / 'golpes.png', optimize=True); f = SAI / 'receita.json'; r = json.loads(f.read_text()); r['golpes'] = {'celula': CEL, 'meio': MEIO, 'quadros': 4, 'nomes': {n: {'el': NATIVO[n]} if n in NATIVO else {} for n in G}}; f.write_text(json.dumps(r, ensure_ascii=False, indent=1) + '\n')
    if len(sys.argv) > 1:
        B = Image.open('/home/rcorbellini/aidlepets-bosque/docs/cenas/bosque/pintura.png').convert('RGBA'); n = len(G); cols = 3; rows = -(-n // cols); cv = Image.new('RGBA', (CEL[0] * 4 * cols, CEL[1] * rows)); t = B.crop((60, 260, 316, 516))
        for y in range(0, cv.height, 256):
            for x in range(0, cv.width, 256): cv.paste(t, (x, y))
        for j in range(n): cv.alpha_composite(folha.crop((0, j * CEL[1], CEL[0] * 4, (j + 1) * CEL[1])), ((j % cols) * CEL[0] * 4, (j // cols) * CEL[1]))
        cv.resize((cv.width * 2, cv.height * 2), Image.NEAREST).convert('RGB').save(sys.argv[1]); print(cv.size)
