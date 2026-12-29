"""dois cansados que diziam outra coisa (26/12/2026, a conferência da identidade): a lanterna do Devorador, apagada, dizia que ninguém o acerta (agora fraqueja, em brasa), e a Ave-trovão pousava (agora voa baixo, de asa caída).
uso: cansados.py (mexe nas folhas do projeto; não rodar duas vezes)"""
import json, os, numpy as np
from PIL import Image
import formata
R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); path = R + '/receita.json'; plano = json.load(open(path)); N = 'a e b c d r fa fe fb fc fd x'.split(); cor = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], 'uint8')
def folha(k): r = plano['bichos'][k]; im = np.array(Image.open(f'{R}/{k}.png').convert('RGBA')); w, h = r['celula']; return r, im, lambda n: im[N.index(n) // 6 * h:N.index(n) // 6 * h + h, N.index(n) % 6 * w:N.index(n) % 6 * w + w]
r, im, C = folha('devoradorrei'); (px, py), (lx, ly) = r['pe'], r['pontos']['lanterna']['d']
for n in ('d', 'fd'):
    c = C(n); yy, xx = np.mgrid[:c.shape[0], :c.shape[1]]; perto = (np.abs(xx - px - lx) < 11) & (np.abs(yy - py - ly) < 13); q = c[..., :3].astype(int); bola = perto & (c[..., 3] > 0) & (q.max(-1) < 60); ys, xs = np.nonzero(bola & (yy > py + ly - 5)); cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2; raio = (xs.max() - xs.min() + 1) / 2
    d = np.hypot(xx - cx, yy - cy); u = np.hypot(xx - cx + 1, yy - cy + 1); dentro = (d < raio - .7) & (c[..., 3] > 0) & (yy > cy - raio + 1.5); assert dentro.sum() > 90, dentro.sum()
    for lim, t in ((99, '6a3520'), (raio - 2.6, '96501f'), (raio - 4.4, 'f27f18'), (raio - 6, 'f4ae42'), (1.6, 'f6db7d')): c[dentro & (u < lim), :3] = cor(t)
    print(n, 'lanterna', round(cx - px, 1), round(cy - py, 1), 'raio', raio, int(dentro.sum()))
Image.fromarray(im).save(f'{R}/devoradorrei.png')
r, im, C = folha('avetrovao'); SOBE = 16
for n in ('d', 'fd'):
    c = C(n); ys = np.nonzero(c[..., 3].any(1))[0]; print(n, 'topo', ys.min(), 'pé', ys.max()); assert ys.min() >= SOBE; c[:] = np.concatenate([c[SOBE:], np.zeros_like(c[:SOBE])])
Image.fromarray(im).save(f'{R}/avetrovao.png')
for nome, v in r['pontos'].items():
    if 'd' in v: v['d'] = [[x, y - SOBE] for x, y in v['d']] if isinstance(v['d'][0], list) else [v['d'][0], v['d'][1] - SOBE, *v['d'][2:]]
open(path, 'w').write(formata.texto(plano))
