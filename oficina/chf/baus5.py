"""os três estados de cada baú no pixel do jogo: fechado, abrindo (a tampa sobe na frente e a luz sai) e aberto, mais o tesouro. uso: baus5.py -> docs/cenas/chefes/baus.png e o `baus` da receita"""
import sys, os, json; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from corta import fina, paleta
from monta import reduz
from baus3 import corta, poe, W, H, PE, LISO
REPO = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); K = 4.9
ABERTO = dict(ent=1, avetrovao=1)  # a semente do aberto; as outras são a 2
# a beira de baixo da tampa: a ponta da frente à esquerda, o canto da frente à direita e a ponta de trás (nos redondos, o arco)
FRESTA = dict(reigosma=[(92, 328), (269, 346), (356, 314)], dragao=[(71, 334), (304, 361), (379, 328)], kraken=[(60, 339), (287, 354), (372, 326)], ent=[(104, 312), (150, 330), (219, 338), (285, 332), (339, 314)],
 avetrovao=[(76, 318), (150, 360), (224, 368), (300, 360), (374, 314)], sombra=[(91, 350), (304, 364), (356, 340)], saporei=[(94, 346), (284, 368), (354, 336)], mamute=[(74, 326), (304, 346), (389, 311)],
 escorpiao=[(96, 356), (286, 374), (352, 341)], grifo=[(94, 336), (314, 351), (356, 326)], devoradorrei=[(97, 351), (284, 374), (351, 341)], golem=[(89, 351), (294, 381), (359, 351)],
 rainha=[(69, 326), (309, 361), (386, 320)], reuniao=[(91, 364), (304, 381), (359, 356)], hora=[(91, 354), (299, 371), (356, 346)], ruptura=[(91, 356), (299, 371), (357, 346)])
SELO = {}  # o canto do selo quando o de sempre cai em cima de um detalhe: [x, y] na tela do baú
def linha(pts):  # a altura da fresta em cada coluna
    xs, ys = zip(*pts); return np.interp(np.arange(W), xs, ys)
def abrindo(a, m, pts):
    y = linha(pts); xs = [p[0] for p in pts]; redondo = len(pts) > 3; sobe = np.full(W, 30.) if redondo else np.interp(np.arange(W), [xs[0], xs[1], xs[2]], [30, 30, 12])
    o = a.copy(); mm = np.zeros_like(m); yy = np.arange(H)
    for x in range(W):
        c = m[:, x]
        if not c.any(): continue
        s, l = int(round(sobe[x])), int(round(y[x])); tampa = c & (yy < l); caixa = c & (yy >= l); mm[caixa, x] = True
        if tampa.any():
            v = yy[(yy >= l - s) & (yy < l)]; f = (v - (l - s)) / s  # a fresta: a sombra da tampa em cima e a luz do ouro embaixo
            cor = np.where(f[:, None] < .22, (92, 44, 30), np.where(f[:, None] < .42, (232, 150, 44), np.where(f[:, None] < .72, (255, 214, 96), (255, 248, 206)))); dentro = c[l - 2] or c[min(H - 1, l + 2)]
            if dentro: o[v, x] = cor; mm[v, x] = True
            t = yy[tampa]; o[t - s, x] = a[t, x]; mm[t - s, x] = True
    return o, mm
def vao(a, m):  # o vão da alça do Devorador: a cor do fundo cercada pelo aro é fundo
    bg = np.median(a[:10].reshape(-1, 3), 0); q = m & (np.abs(a.astype(int) - bg).max(2) < 16); lab, n = ndi.label(q); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; return m & ~np.isin(lab, np.nonzero(t > 300)[0])
def largo(m): y = np.nonzero(m.any(1))[0]; q = m[int(y.max() - (y.max() - y.min()) * .3):]; x = np.nonzero(q.any(0))[0]; return x.min(), x.max() + 1
def na_tela(im, m):  # o recorte com o pé e o meio da caixa no lugar, numa tela de folga
    a = np.array(im); y = np.nonzero(m.any(1))[0]; x0, x1 = largo(m); return a, m, (x0 + x1) // 2, y.max() + 1
if __name__ == '__main__':
    ks = list(FRESTA); quadros = {}
    for k in ks:
        a = np.array(Image.open(f'chf/baus/{k}-0.png').convert('RGB')); m = ndi.binary_fill_holes(fina(Image.fromarray(a), 400)); lab, n = ndi.label(m); t = np.bincount(lab.ravel()); t[0] = 0; m = lab == t.argmax()
        if k == 'devoradorrei': m = vao(a, m)
        b, mb = abrindo(a, m, FRESTA[k]); c, mc = corta(f'r119/{k}-2_{ABERTO.get(k, 2)}.png')
        if k == 'devoradorrei': mc = vao(c, mc)
        L0, L1 = largo(m), largo(mc); esc = np.clip((L1[1] - L1[0]) / (L0[1] - L0[0]), .85, 1.15)
        ims = []
        for q, mq, kk in ((a, m, K), (b, mb, K), (c, mc, K * esc)):
            r = reduz(Image.fromarray(q), mq, kk, .26 if k == 'devoradorrei' else .42); v = r[..., 3] > 0; y = np.nonzero(v.any(1))[0].max() + 1; l = largo(v); ims.append((r, round((l[0] + l[1]) / 2), y))
        paleta([i[0] for i in ims], 46, 10); y = linha(FRESTA[k]); p = FRESTA[k]; cx = ims[0][1]; fr = [p[0], p[-1]] if len(p) > 3 else p[:2]
        meio = (fr[0][0] + fr[1][0]) / 2; alto = PE - y[int(meio)]; sx, sy = SELO.get(k) or (fr[0][0] + (fr[1][0] - fr[0][0]) * .2, y[int(fr[0][0] + (fr[1][0] - fr[0][0]) * .2)] + alto * .6)
        quadros[k] = ims, [round(alto / K), round((fr[1][0] - fr[0][0]) / 2 / K * .8)], [round(sx / K - cx), round(sy / K) - ims[0][2]]
    ouro = []
    for f in ('ouro-monte_3', 'ouro-pouco_3'):
        a, m = corta(f'r117/{f}.png'); l = largo(m); r = reduz(Image.fromarray(a), m, (l[1] - l[0]) / (44 if 'monte' in f else 26)); v = r[..., 3] > 0; q = largo(v); ouro.append((r, round((q[0] + q[1]) / 2), np.nonzero(v.any(1))[0].max() + 1))
    paleta([i[0] for i in ouro], 30, 6)
    todos = [i for q in quadros.values() for i in q[0]] + ouro
    def borda(i): r, x, y = i; v = r[..., 3] > 0; xs = np.nonzero(v.any(0))[0]; ys = np.nonzero(v.any(1))[0]; return x - xs.min(), xs.max() + 1 - x, y - ys.min()
    B = [borda(i) for i in todos]; e, d, h = (max(b[j] for b in B) for j in range(3)); CW, CH, px, py = e + d + 2, h + 2, e + 1, h + 1
    cv = Image.new('RGBA', (CW * 3, CH * (len(ks) + 1)))
    def cola(i, c, l): r, x, y = i; v = Image.fromarray(r); b = v.getbbox(); cv.paste(v.crop(b), (int(c * CW + px - x + b[0]), int(l * CH + py - y + b[1])))
    for l, k in enumerate(ks):
        for c, i in enumerate(quadros[k][0]): cola(i, c, l)
    for c, i in enumerate(ouro): cola(i, c, len(ks))
    cv.save(f'{REPO}/baus.png'); path = f'{REPO}/receita.json'; plano = json.load(open(path))
    plano['baus'] = dict(celula=[int(CW), int(CH)], pe=[int(px), int(py)], donos={k: dict(fresta=[int(v) for v in quadros[k][1]], selo=[int(v) for v in quadros[k][2]]) for k in ks}, tesouro=['monte', 'ouro'])
    open(path, 'w').write(json.dumps(plano, ensure_ascii=False, indent=1) + '\n'); print((CW, CH), (px, py), cv.size, {k: v[1:] for k, v in quadros.items()})
