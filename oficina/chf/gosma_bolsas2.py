"""as bolsas da Gosmatriz (26/12/2026, a conferência da identidade): a pequena estoura com 2/3 da vida e a grande com 1/3, e as duas ficam abertas enquanto ela está exposta.
A folha ganha duas fileiras: `m` (só a pequena aberta) e `v` (as duas abertas); a ferida fica com as duas abertas. Sai a pose `x`. uso: gosma_bolsas2.py (mexe na folha do projeto; não rodar duas vezes)"""
import json, os, numpy as np
from PIL import Image
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); path = R + '/receita.json'; plano = json.load(open(path)); r = plano['bichos']['reigosma']; w, h = r['celula']; px, py = r['pe']; f = R + '/reigosma.png'
im = np.array(Image.open(f).convert('RGBA')); assert im.shape[0] == 2 * h, 'a folha já tem as bolsas'
N = 'a e b c d r fa fe fb fc fd x'.split(); C = {n: im[i // 6 * h:i // 6 * h + h, i % 6 * w:i % 6 * w + w].copy() for i, n in enumerate(N)}; cor = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], 'uint8'); yy, xx = np.mgrid[0:h, 0:w]; L = np.array([.3, .59, .11])
def roda(c, x, y, R0):  # o meio e o raio de verdade da bolsa: o círculo de tinta que casa melhor em volta do ponto marcado
    esc = (c[..., :3] @ L < 62) & (c[..., 3] > 0); melhor = (-1,)
    for cx in np.arange(x - 3, x + 3.1, .5):
        for cy in np.arange(y - 3, y + 3.1, .5):
            d = np.hypot(xx - cx, yy - cy)
            for q in np.arange(R0 - 2, R0 + 2.6, .5): anel = np.abs(d - q) < .75; v = esc[anel].mean(); melhor = max(melhor, (v, cx, cy, q))
    return melhor
def abre(c, x, y, R0):  # a pele vazia, com a boca escura para cima e para a frente
    v, cx, cy, q = roda(c, x, y, R0); raio = q - .9; d = np.hypot(xx - cx, yy - cy); a = np.radians(-38); k = raio / 9.2
    u = (xx - cx + k) * np.cos(a) + (yy - cy + k) * np.sin(a); t = -(xx - cx + k) * np.sin(a) + (yy - cy + k) * np.cos(a); boca = (u / (6.4 * k)) ** 2 + (t / (4.7 * k)) ** 2; dentro = d < raio; beira = dentro & (d > raio - 1.7 * min(k, 1.35)); s = xx - cx + yy - cy
    c[dentro, :3] = cor('cbc3dc'); c[beira & (s > 2 * k), :3] = cor('b3a6cc'); c[beira & (s < -4 * k), :3] = cor('e6e2f2'); c[dentro & (d < raio - 3) & (s > 9 * k), :3] = cor('bab1ca')
    c[(boca < 1.55 if k < 1.4 else boca < 1.3) & dentro & (t > 0), :3] = cor('e6e2f2'); c[boca < 1, :3] = cor('6d6b95'); c[(boca < 1) & (t < -2.2 * k), :3] = cor('53517c')
    if k > 1.4: c[(boca < .5) & (t < -.6 * k), :3] = cor('53517c'); c[(boca < 1) & (boca > .8) & (t > 1.6 * k), :3] = cor('8f86ad')  # na grande, a boca tem fundo e beira
    c[(np.abs(xx - cx - 5 * k) < 1.2 * k) & (np.abs(yy - cy - 3 * k) < 2.2 * k) & (d < raio - 1), :3] = cor('d3f0ee'); return round(float(v), 2), float(cx - px), float(cy - py), float(q)
b = r['pontos']['bolsa']
for p in 'aebcd':
    (x1, y1, r1), (x2, y2, r2) = b.get(p) or b['a']; m = C[p].copy(); print(p, 'pequena', abre(m, px + x1, py + y1, r1), end=' '); g = m.copy(); print('grande', abre(g, px + x2, py + y2, r2), end=' '); C['m' + p], C['v' + p] = m, g
    fx, fy, fr = (b['f'] if p in 'ae' else (b.get(p) or b['a']))[1]; q = C['f' + p]; print('ferida', abre(q, px + fx, py + fy, fr))
C['x'] = np.zeros_like(C['x']); linhas = ['a e b c d r', 'fa fe fb fc fd x', 'ma me mb mc md x', 'va ve vb vc vd x']
Image.fromarray(np.concatenate([np.concatenate([C[n] for n in l.split()], 1) for l in linhas])).save(f)
r['bolsas'] = 'mv'; import formata; open(path, 'w').write(formata.texto(plano)); print(im.shape, 'ok')
