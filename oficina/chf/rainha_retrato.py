"""os retratos da Rainha: `rainha-<filho>` (96 x 96, ela com a cabeça dele na frente, tirado da pintura grande) e `rainha` (ela inteira, com duas cabeças atrás, montada das folhas do jogo).
uso: rainha_retrato.py FILHOS|todos [atras,atras]"""
import sys, os, json; sys.path[:0] = ['chf', 'mon', '.']
import rainha_nova as N
from rainha_nova import *
R = N.REPO
def rabo():  # a ponta da cauda com a garra, na escala da pintura do corpo
    giro, x, y = CAUDA['erguida']; im = abre(CAUDA['arte']); m = fina(im, 70); lab, _ = ndi.label(m); c = np.bincount(lab.ravel()); c[0] = 0; m = lab == c.argmax(); n = 1500; g = Image.new('RGB', (n, n), tuple(int(v) for v in np.array(im)[~m].mean(0))); g.paste(im, (400, 400)); mm = Image.new('L', (n, n)); mm.paste(Image.fromarray(m.astype('uint8') * 255), (400, 400))
    g, mm = (v.rotate(giro, Image.BICUBIC, center=(400, 960)) for v in (g, mm)); z = K / CAUDA['k']; w = round(n * z); g, mm = (v.resize((w, w), Image.LANCZOS) for v in (g, mm)); return g, np.array(mm) > 127, round(X0 + PE[0] + x * K - 400 * z), round(Y0 + PE[1] + y * K - 1032 * z)
def engorda(q):  # a haste da lanterna é fina demais para esta redução: ganha dois pontos de cada lado
    m = ndi.binary_dilation(q.m, iterations=3); i = ndi.distance_transform_edt(~q.m, return_distances=False, return_indices=True); q.a = q.a[i[0], i[1]]; q.m = m; return q
def busto(k):
    t = poe_roda(Tela()); t.poe(*rabo()); im, m = corpo('calma'); t.poe(im, m, X0, Y0); q = da_fase(k, 'calmo'); q = engorda(q) if k == 'devoradorrei' else q; t.poe(q.a, q.m, 0, 0); t.poe(im, m & ~np.any([poli(a, m.shape) for a in ARCOS], 0), X0, Y0)
    ys, xs = np.nonzero(t.m); l = max(np.ptp(xs), np.ptp(ys)) + 14; x0, y0 = (xs.min() + xs.max() - l) // 2, ys.max() + 8 - l; g = np.full((l, l, 3), 225, 'uint8'); mm = np.zeros((l, l), bool)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + l), min(H, y0 + l); g[ya - y0:yb - y0, xa - x0:xb - x0] = t.a[ya:yb, xa:xb]; mm[ya - y0:yb - y0, xa - x0:xb - x0] = t.m[ya:yb, xa:xb]
    q = reduz(Image.fromarray(g), mm, l / 96)[:96, :96]; paleta([q], 64, 10); return Image.fromarray(q)
def inteira(frente, atr):
    r = json.load(open(f'{R}/receita.json'))['rainha']; cv = Image.new('RGBA', (460, 300)); P = (230, 280); fim = len(r['corpo']['humores'])
    def pega(folha, e, c, l=0, vira=False):
        w, h = e['celula']; q = Image.open(f'{R}/rainha/{folha}.png').crop((c * w, l * h, (c + 1) * w, (l + 1) * h)); px, py = e['pe']; return (q.transpose(Image.FLIP_LEFT_RIGHT), w - px, py) if vira else (q, px, py)
    def poe(q, x=0, y=0): cv.alpha_composite(q[0], (P[0] + x - q[1], P[1] + y - q[2]))
    poe(pega('corpo', r['corpo'], 2)); poe(pega('corpo', r['corpo'], 1, fim)); poe(pega('corpo', r['corpo'], 0))
    for i, k in enumerate(atr): poe(pega(k, r['filhos'][k], 2, vira=not i), *r['trono']['tras'][i])
    poe(pega(frente, r['filhos'][frente], 0)); poe(pega('corpo', r['corpo'], 1)); b = cv.getbbox(); m = max(P[0] - b[0], b[2] - P[0]) + 2; print('inteira', b, m); return cv.crop((P[0] - m, b[1] - 2, P[0] + m, b[3] + 2))
if __name__ == '__main__':
    ks = list(E.CABECAS) if sys.argv[1] == 'todos' else [k for k in sys.argv[1].split(',') if k]
    for k in ks: busto(k).save(f'{R}/retratos/rainha-{k}.png')
    if len(sys.argv) > 2: a = sys.argv[2].split(','); inteira(a[0], a[1:]).save(f'{R}/retratos/rainha.png')
