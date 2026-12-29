"""as miudezas em quatro tons (0 o contorno, 3 a luz), cada peça em vários tamanhos: docs/cenas/magias/miudezas.png + receita.
A página tinge cada uma com a rampa do efeito (`petMagic.bit`)."""
import sys, os; sys.path.insert(0, 'magia')
from corta import *
import json
from pathlib import Path
SAI = Path.home() / 'aidlepets-bichinhos/docs/cenas/magias'; TOM = [0, 85, 170, 255]
E = json.load(open('magia/miudezas.json')); C = {}
def pecas(arq, n, corte=30):
    k = (arq, n, corte)
    if k not in C: a = np.asarray(Image.open(arq).convert('RGB')).astype(int); m, d = mascara(a, corte, False); C[k] = (a, separa(m, n)[0])
    return C[k]
def tons(rgb, al, niveis):
    """a luz da peça em `niveis` tons, pelos grupos dela mesma"""
    y = (rgb[..., :3] @ np.array([.3, .59, .11]))[al]; c = np.quantile(y, np.linspace(.06, .94, niveis))
    for _ in range(12):
        i = np.abs(y[:, None] - c[None]).argmin(1); c = np.array([y[i == j].mean() if (i == j).any() else c[j] for j in range(niveis)])
    c = np.sort(c); out = np.zeros(al.shape, 'uint8'); out[al] = np.abs(y[:, None] - c[None]).argmin(1) + (4 - niveis); return out
def peca(item, S):
    arq, n, i, *ops = item.split(':'); op = dict(o.split('=') for o in ops[0].split(',')) if ops else {}; a, ms = pecas(arq, int(n), int(op.get('corte', 30))); m = ms[int(i)]
    if op.get('maior', '1') == '1': lab, q = ndi.label(m, OITO); t = np.bincount(lab.ravel()); t[0] = 0; m = np.isin(lab, np.nonzero(t >= t.max() * float(op.get('parte', .06)))[0])
    m = ndi.binary_erosion(m, OITO, iterations=2)  # a borda da pintura traz um fio do fundo
    m = ndi.binary_fill_holes(ndi.binary_closing(np.pad(m, 6), OITO, iterations=3))[6:-6, 6:-6] if op.get('cheio') == '1' else m; ys, xs = np.nonzero(m); lado = max(np.ptp(ys), np.ptp(xs)) + 1
    if S <= 11:  # pequena: sem o contorno, que comeria a peça
        m2 = ndi.binary_erosion(m, OITO, iterations=3)
        if m2.sum() > m.sum() * .4: m = m2; ys, xs = np.nonzero(m); lado = max(np.ptp(ys), np.ptp(xs)) + 1
    k = lado / S; w, h = max(1, round((np.ptp(xs) + 1) / k)), max(1, round((np.ptp(ys) + 1) / k)); x0, y0 = xs.min(), ys.min(); W, H = round(w * k), round(h * k); dd = ndi.distance_transform_edt(~m, return_indices=True)[1]; c = a[dd[0], dd[1]].astype('uint8')
    q = c[y0:y0 + H, x0:x0 + W]; mm = m[y0:y0 + H, x0:x0 + W]; cor = encolhe(Image.fromarray(q), w, h); al = np.asarray(Image.fromarray(mm.astype('uint8') * 255).resize((w, h), Image.BOX)) / 255 > .45
    if not al.any(): al[h // 2, w // 2] = True
    return tons(cor.astype(float), al, 3 if S <= 11 else 4), al
def monta():
    """uma faixa da folha por peça: a página tinge só a faixa de que precisa. Cada faixa: {"y", "h", "s": {tamanho: [[x, y, w, h], ...]}}, com o y a partir da faixa"""
    R = {}; W = 256; faixas = []; topo = 0
    for nome, e in E.items():
        ps = sorted(((S, j, *peca(it, S)) for S in e['tamanhos'] for j, it in enumerate(e['de'])), key=lambda p: -p[2].shape[0]); x = y = alto = 0; pos = []
        for S, j, t, al in ps:
            h, w = t.shape
            if x + w > W: x = 0; y += alto + 1; alto = 0
            pos.append((x, y)); x += w + 1; alto = max(alto, h)
        im = np.zeros((y + alto, W, 4), 'uint8'); s = {}
        for (S, j, t, al), (x, y0) in zip(ps, pos):
            h, w = t.shape; g = np.array(TOM, 'uint8')[t]; im[y0:y0 + h, x:x + w, :3] = np.where(al, g, 0)[..., None]; im[y0:y0 + h, x:x + w, 3] = al * 255; s.setdefault(str(S), {})[j] = [x, y0, w, h]
        R[nome] = {'y': topo, 'h': im.shape[0], 's': {S: [v[j] for j in sorted(v)] for S, v in sorted(s.items(), key=lambda q: int(q[0]))}}; faixas += [im, np.zeros((1, W, 4), 'uint8')]; topo += im.shape[0] + 1
    im = np.vstack(faixas); Image.fromarray(im).save(SAI / 'miudezas.png', optimize=True); f = SAI / 'receita.json'; J = json.loads(f.read_text()) if f.exists() else {}
    J['miudezas'] = R; f.write_text(json.dumps(J, ensure_ascii=False, indent=1) + '\n'); print(im.shape, {n: len(E[n]['de']) for n in E})
if __name__ == '__main__': monta()
