"""as peças dos momentos no pixel do jogo: o que anda em volta dos chefões (a casca, a tinta, a areia, a poça, as raízes, os dentes). uso: pecas.py [ver] -> docs/cenas/chefes/pecas/<nome>.png e o `pecas` da receita"""
import sys, os, json; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from corta import fina, paleta
from monta import reduz
REPO = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes')
# cada quadro: a pintura, a largura no jogo (em pixels da pintura, dois por unidade) e o que muda no recorte: `buraco` (o vão que conta como vão), `achata` (a altura, no chão visto de lado),
# `teto` (a peça encosta no alto da tela), `faixa` (as colunas que se repetem), `pe` ('baixo', 'meio' ou o ponto na pintura) e `apaga` (o que se pinta por código, em caixas)
PECAS = {
 'casca': dict(cores=40, q=[dict(f=f, larg=152) for f in ('r120/golem-casca_1.png', 'r125/golem-casca-1_2.png', 'r125/golem-casca-2_3.png')], junto=True, molde=True),
 'tinta': dict(cores=18, q=[dict(f='r125/kraken-tinta-b_1.png', larg=150), dict(f='r125/kraken-tinta_3.png', larg=150, buraco=60)]),
 'monte': dict(cores=22, q=[dict(f='r120/escorpiao-monte_2.png', larg=84), dict(f='r120/escorpiao-monte_2.png', larg=176)]),
 'broto': dict(cores=34, q=[dict(f='r120/escorpiao-broto_1.png', larg=84, pe=(357, 508))]),
 'poca': dict(cores=10, q=[dict(f='r120/sombra-poca_1.png', larg=148, pe='meio', apaga=[(180, 402, 240, 452), (300, 398, 360, 446), (414, 402, 474, 448)])]),
 'raiz': dict(cores=30, q=[dict(f='r120/ent-raiz_1.png', larg=236, buraco=60, achata=.74, pe='meio'), dict(f='r120/ent-raiz_1.png', larg=236, buraco=60, achata=.74, pe='meio', miolo=(342, 232, 112, 74))], junto=True),
 'boca': dict(cores=30, q=[dict(f='r127/queixo-1_3.png', larg=100, pe=(343, 241)), dict(f='r126/devoradorrei-queixo-baixo_1.png', larg=100, pe=(340, 332)), dict(f='r127/queixo-1_3.png', larg=62, pe=(343, 241)), dict(f='r126/devoradorrei-queixo-baixo_1.png', larg=62, pe=(340, 332))]),
 'presas': dict(cores=20, q=[dict(f='r120/devoradorrei-cima_3.png', faixa=(113, 910), larg=188, teto=True, pe=(398, 80)), dict(f='r120/devoradorrei-baixo_3.png', faixa=(60, 988), larg=188, pe=(464, 285))]),
}
def recorta(q):
    im = Image.open(q['f']).convert('RGB')
    if q.get('teto'): im = im.transpose(Image.FLIP_TOP_BOTTOM)
    a = np.array(im)
    if q.get('faixa'): x0, x1 = q['faixa']; a = a[:, x0:x1].copy()
    m = fina(Image.fromarray(a), q.get('buraco', 400))
    if q.get('buraco', 400) >= 400: m = ndi.binary_fill_holes(m)
    if q.get('teto'): a, m = a[::-1].copy(), m[::-1].copy()
    return a, m
def reduzido(q, k, molde=None):
    a, m = recorta(q)
    if molde is not None: m = molde
    for x0, y0, x1, y1 in q.get('apaga', ()): a[y0:y1, x0:x1] = np.median(a[m & (a.sum(2) < 60)], 0)
    H, W = m.shape; alto = H
    if q.get('miolo'): cx, cy, rx, ry = q['miolo']; Y, X = np.ogrid[:H, :W]; m &= ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 > 1 + .25 * np.sin(np.arctan2(Y - cy, X - cx) * 11)  # as raízes soltas, sem o miolo liso
    if q.get('achata'): alto = round(H * q['achata']); a = np.array(Image.fromarray(a).resize((W, alto), Image.BOX)); m = np.array(Image.fromarray(m.astype('uint8') * 255).resize((W, alto), Image.BOX)) > 127
    r = reduz(Image.fromarray(a), m, k); return r, m, alto / H
def folha(n):
    p = PECAS[n]; ks = []; out = []
    for q in p['q']:
        m = recorta(q)[1]; x = np.nonzero(m.any(0))[0]; ks.append((x.max() + 1 - x.min()) / q['larg'])
    if p.get('junto'): ks = [ks[0]] * len(ks)
    for q, k in zip(p['q'], ks):
        r, m, f = reduzido(q, k, recorta(p['q'][0])[1] if p.get('molde') else None); v = r[..., 3] > 0; y, x = np.nonzero(v); pe = q.get('pe', 'baixo')
        cx, cy = ((x.min() + x.max() + 1) / 2, y.max() + 1 if pe == 'baixo' else (y.min() + y.max() + 1) / 2) if isinstance(pe, str) else (pe[0] / k, pe[1] * f / k)
        out.append([r, round(cx), round(cy)])
    if p.get('junto'): out = [[r, out[0][1], out[0][2]] for r, _, _ in out]
    for q, o in zip(p['q'], out):  # a faixa se repete: a linha escura que fecharia a gengiva dos lados sai
        if q.get('faixa'): r = o[0]; x = np.nonzero((r[..., 3] > 0).any(0))[0]; r[:, x.min():x.min() + 2] = r[:, x.min() + 2:x.min() + 3]; r[:, x.max() - 1:x.max() + 1] = r[:, x.max() - 2:x.max() - 1]
    paleta([o[0] for o in out], p['cores'], 5); return out
def grava(ns):
    path = f'{REPO}/receita.json'; plano = json.load(open(path)); os.makedirs(f'{REPO}/pecas', exist_ok=True); bits = plano.setdefault('pecas', {})
    for n in ns:
        out = folha(n); L = []
        for r, cx, cy in out: y, x = np.nonzero(r[..., 3] > 0); L.append((cx - x.min(), x.max() + 1 - cx, cy - y.min(), y.max() + 1 - cy))
        e, d, h, b = (max(0, max(l[i] for l in L)) for i in range(4)); W, H = e + d + 2, h + b + 2; cv = Image.new('RGBA', (W * len(out), H))
        for i, (r, cx, cy) in enumerate(out): im = Image.fromarray(r); g = im.getbbox(); cv.paste(im.crop(g), (i * W + e + 1 - cx + g[0], h + 1 - cy + g[1]))
        cv.save(f'{REPO}/pecas/{n}.png'); bits[n] = dict(quadros=len(out), celula=[int(W), int(H)], pe=[int(e + 1), int(h + 1)]); print(n, bits[n])
    plano['pecas'] = {k: bits[k] for k in PECAS if k in bits}; open(path, 'w').write(json.dumps(plano, ensure_ascii=False, indent=1) + '\n')
if __name__ == '__main__':
    grava(sys.argv[1].split(',') if len(sys.argv) > 1 else PECAS)
