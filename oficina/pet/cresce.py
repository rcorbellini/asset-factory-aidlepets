"""As outras idades nascem do adulto: o esqueleto dele muda a proporção do corpo (a cabeça do filhote é enorme, as pernas são curtas), e
a pintura inteira vai junto, dobrada sem emenda. As partes, as pernas e os olhos do adulto, com as correções à mão, vão no mesmo passo.
uso: cresce.py PASTA idade[,idade] [corpos ou chaves]  →  PASTA/<chave>-<idade>.png (o rascunho) e .npz (as partes, no lugar novo)"""
import os, sys, json, warnings; sys.path.insert(0, os.path.expanduser('~/gerador-cenarios/pet')); os.chdir(os.path.expanduser('~/gerador-cenarios')); warnings.filterwarnings('ignore')
from multiprocessing import Pool
from ossos import *
# quanto cada peça cresce (largura, altura) diante do adulto; o que falta é 1. `olho` é a mais, e `bico` encurta o que passa do rosto
JEITO = {
 'filhote': {'body': (.74, .64), 'head': (1.26, 1.20), 'leg': (.86, .52), 'arm': (.68, .66), 'tail': (.60, .58), 'ear': (.82, .72), 'crest': (.62, .56), 'laco': (.84, .56), 'neck': (.84, .52), 'olho': 1.2, 'bico': .5},
 'jovem': {'body': (.90, .88), 'head': (1.10, 1.08), 'leg': (.92, .92), 'arm': (.88, .90), 'tail': (.84, .84), 'ear': (.94, .92), 'crest': (.82, .82), 'laco': (.94, .82), 'neck': (.92, .86), 'olho': 1.06, 'bico': .8},
 'veterano': {'body': (1.12, 1.05), 'head': (.98, .98), 'leg': (1.12, 1.02), 'arm': (1.10, 1.06), 'tail': (1.18, 1.18), 'ear': (1.08, 1.14), 'crest': (1.24, 1.28), 'laco': (1.10, 1.26), 'neck': (1.10, 1.04), 'olho': .96, 'bico': 1.06},
}
BLOCO = {  # quem é uma bola só: a bola é a cabeça; o que muda é o que sai dela
 'filhote': {'body': (1, 1), 'head': (1, 1), 'leg': (.72, .55), 'arm': (.62, .62), 'tail': (.62, .62), 'ear': (.66, .62), 'crest': (.62, .60), 'laco': (.80, .74), 'olho': 1.16},
 'jovem': {'body': (1, 1), 'head': (1, 1), 'leg': (.86, .82), 'arm': (.82, .82), 'tail': (.82, .82), 'ear': (.84, .82), 'crest': (.82, .80), 'laco': (.92, .88), 'olho': 1.07},
 'veterano': {'body': (1.04, 1.02), 'head': (1.04, 1.02), 'leg': (1.12, 1.04), 'arm': (1.14, 1.12), 'tail': (1.22, 1.22), 'ear': (1.12, 1.18), 'crest': (1.26, 1.3), 'laco': (1.12, 1.18), 'olho': .96},
}
GOLEM = {'filhote': {'body': (.92, .84), 'head': (.98, .98), 'leg': (.86, .66), 'arm': (.66, .66), 'ear': (.6, .56), 'crest': (.62, .6), 'laco': (.74, .72), 'olho': 1.3}}


def fator(corpo, idade, nome):
    J = JEITO[idade] if corpo not in ('bolota', 'golem', 'fantasma') else {**BLOCO[idade], **(GOLEM.get(idade, {}) if corpo == 'golem' else {})}
    k = 'leg' if nome.startswith('leg') else 'arm' if nome.startswith('arm') else 'tail' if nome.startswith('tail') else 'crest' if nome.startswith('crest') else 'ear' if nome.startswith('ear') else 'neck' if nome.startswith('neck') else 'laco' if nome.startswith(('knot', 'scarf')) else nome
    if corpo == 'inseto' and k == 'ear': return tuple(v * .86 for v in J['crest']) if idade == 'filhote' else J['crest']  # a antena é comprida: encolhe como a crista
    if corpo in ('ave', 'inseto') and k == 'arm' and idade == 'filhote': return (.60, .60)
    return J.get(k, (1, 1))


def cresce(chave, idade, pintura, mapa, aj):
    corpo = aj.get('corpo') or chave.split('-')[0]; Q = mestre(pintura, mapa, corpo, 'adulto', ajuste=[tuple(x) for x in aj.get('ajuste', ())], area=aj.get('area', 1.0), mao=aj.get('olhos'), patas=aj.get('pernas'))
    im, m, c, per, olhos = Q['inteiro']; H, W = m.shape; k, x0, y0 = Q['k'], Q['x0'], Q['y0']; O = Q['ossos']; nome = {o.nome: i for i, o in enumerate(O)}; J = (BLOCO if corpo in ('bolota', 'golem', 'fantasma') else JEITO)[idade]
    if corpo == 'golem': J = {**J, **GOLEM.get(idade, {})}
    P = lambda p: np.array([(p[0] + .5) * k + x0, (p[1] + .5) * k + y0])
    # 1. de quem é cada ponto da folha, com a passagem macia
    um = np.where(Q['al'], Q['um'], -1); gy = np.clip(((np.arange(H) - y0) / k - .5).round().astype(int), 0, Q['H'] - 1); gx = np.clip(((np.arange(W) - x0) / k - .5).round().astype(int), 0, Q['W'] - 1); u = um[gy][:, gx]
    j = ndi.distance_transform_edt(u < 0, return_indices=True)[1]; u = u[j[0], j[1]]; w = np.stack([ndi.gaussian_filter((u == i).astype(np.float32), 1.0 * k) for i in range(len(O))]); w /= w.sum(0) + 1e-9
    # 2. cada osso cresce em volta da junta dele, e a junta anda com o pai
    A, B = [], []
    for i, o in enumerate(O):
        s = np.array(fator(corpo, idade, o.nome)); a = P(o.a) if o.nome != 'body' else P(Q['pe']); pai = nome.get(o.pai, -1); q = A[pai] * a + B[pai] if pai >= 0 else a
        if corpo in ('bolota', 'golem', 'fantasma') and o.nome == 'head': A.append(A[0]); B.append(B[0]); continue
        A.append(s); B.append(q - s * a)
    Y, X = np.indices((H, W)).astype(np.float32); ax = np.tensordot([v[0] for v in A], w, 1); ay = np.tensordot([v[1] for v in A], w, 1); bx = np.tensordot([v[0] for v in B], w, 1); by = np.tensordot([v[1] for v in B], w, 1)
    dx, dy = (ax - 1) * X + bx, (ay - 1) * Y + by
    if corpo == 'ave' and J.get('bico') and olhos:  # o bico do filhote é curto
        ex = olhos[0][0] + olhos[0][2] * .9; cab = ndi.gaussian_filter((u == nome.get('head', 0)).astype(np.float32), k); fora = np.maximum(0, X - ex); dx += cab * (J['bico'] - 1) * fora * A[nome['head']][0] * np.clip(fora / (2 * k), 0, 1)
        eb = olhos[0][1] + olhos[0][3] * .45; dy += cab * (J['bico'] ** .6 - 1) * (Y - eb) * A[nome['head']][1] * np.clip(fora / (5 * k), 0, 1)
    # 3. a folha nova cabe no quadro: acha onde a figura foi parar
    ys, xs = np.nonzero(m); nx, ny = xs + dx[ys, xs], ys + dy[ys, xs]; lx, hx, ly, hy = nx.min(), nx.max(), ny.min(), ny.max(); z = min(560 / (hx - lx), 540 / (hy - ly)); mx, my = (lx + hx) / 2, (ly + hy) / 2
    U = (X - W / 2) / z + mx; V = (Y - H / 2) / z + my; sx, sy = U.copy(), V.copy()
    for _ in range(40):  # de volta: o ponto de onde cada pixel veio
        ddx = ndi.map_coordinates(dx, [sy, sx], order=1, mode='nearest'); ddy = ndi.map_coordinates(dy, [sy, sx], order=1, mode='nearest'); sx += .7 * (U - ddx - sx); sy += .7 * (V - ddy - sy)
    a = np.asarray(im).astype(np.float32); fundo = np.median(a[:12].reshape(-1, 3), 0); nm = ndi.map_coordinates(m.astype(np.float32), [sy, sx], order=1) > .5; lab_, n_ = ndi.label(nm, OITO); t_ = np.bincount(lab_.ravel()); nm &= np.isin(lab_, np.nonzero(t_ >= 120)[0]); out = np.stack([ndi.map_coordinates(a[..., i], [sy, sx], order=1, mode='nearest') for i in range(3)], -1); out[~nm] = fundo
    pega = lambda q: ndi.map_coordinates(q.astype(np.float32), [sy, sx], order=0).astype('uint8') * nm
    leva = lambda x, y: ((x + dx[int(y), int(x)] - mx) * z + W / 2, (y + dy[int(y), int(x)] - my) * z + H / 2); h = A[nome.get('head', 0)]; no = []
    for x, y, ew, eh in olhos: px, py = leva(min(W - 1, x), min(H - 1, y)); no.append((px, py, ew * h[0] * z * J['olho'], eh * h[1] * z * J['olho']))
    return Image.fromarray(out.clip(0, 255).astype('uint8')), pega(c), pega(per), np.array(no, float).reshape(-1, 4)


def um_(t):
    dest, k, i, p, mapa, aj = t
    try: im, c, per, ol = cresce(k, i, p, mapa, aj)
    except Exception as e: import traceback; return k, i, traceback.format_exc()[-400:]
    im.save(f'{dest}/{k}-{i}.png'); np.savez_compressed(f'{dest}/{k}-{i}.npz', c=c, pernas=per, olhos=ol, mao=bool(aj.get('pernas'))); return k, i, ''


if __name__ == '__main__':
    dest = sys.argv[1]; os.makedirs(dest, exist_ok=True); so = sys.argv[3].split(',') if len(sys.argv) > 3 else None; E, M, A = (json.load(open(f'pet/{f}.json')) for f in ('escolhas', 'mapas', 'ajustes'))
    T = [(dest, k, i, p, M['adulto'][k], A.get(f'{k}.adulto', {})) for i in sys.argv[2].split(',') for k, p in E['adulto'].items() if k in M['adulto'] and (not so or k in so or k.split('-')[0] in so)]
    with Pool(10) as pool:
        for k, i, e in pool.imap(um_, T):
            if e: print('FALHOU', k, i, e)
    print(len(T))
