"""Da pintura ao boneco: o mestre no pixel do jogo, os ossos, o peso de cada pixel, a pele que fica escondida atrás das peças, os olhos e a boca.
A página (cardline/web/petbones.js) só gira os ossos; tudo o que pede olho e conta pesada é feito aqui, uma vez."""
import os, sys, json
sys.path[:0] = [os.path.expanduser('~/gerador-cenarios/pet'), os.path.expanduser('~/gerador-cenarios/mon'), os.path.expanduser('~/gerador-cenarios')]
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from corta import encolhe
from partes import *
AREA = {'filhote': 800, 'jovem': 1080, 'adulto': 1400, 'veterano': 1620}  # em pixels da cena (2 por unidade): o adulto é um quarto mais alto que o monstrinho (28/12/2026, pedido do dono)
CAIXA = {'filhote': (59, 54), 'jovem': (69, 62), 'adulto': (77, 70), 'veterano': (81, 76)}  # o maior (largura, altura)
LUZ = np.array([.3, .59, .11])
OLHO_MIN = {'golem': .17, 'bipede': .165}  # o lado do olho, em relação ao lado do corpo
VIZ4 = ((0, 1), (0, -1), (1, 0), (-1, 0))


def geo(dentro, semente):
    """a distância até a semente, andando só por dentro da peça"""
    d = np.full(dentro.shape, 1e6); d[semente & dentro] = 0
    for _ in range(400):
        n = d.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx: n = np.minimum(n, np.roll(d, (dy, dx), (0, 1)) + (1.414 if dy and dx else 1))
        n[~dentro] = 1e6; n = np.minimum(n, d)
        if np.abs(n - d).max() < 1e-6: break
        d = n
    return d


def meio(m): y, x = np.nonzero(m); return np.array([x.mean(), y.mean()])


def dentro_de(m, p):  # o ponto da peça mais perto de p
    y, x = np.nonzero(m); i = ((x - p[0]) ** 2 + (y - p[1]) ** 2).argmin(); return np.array([x[i], y[i]], float)


def apaga(a, buraco, fonte):
    """preenche o buraco com a cor de volta: a mais perto, e amacia"""
    d, idx = ndi.distance_transform_edt(~fonte, return_indices=True); b = a.copy(); b[buraco] = a[idx[0], idx[1]][buraco]; x = b.astype(float)
    for _ in range(30):
        y = np.stack([ndi.uniform_filter(x[..., i], 5) for i in range(3)], -1); x[buraco] = y[buraco]
    b[buraco] = x[buraco].round().astype('uint8'); return b


def liga(al, cob):
    """o traço mais fino que a grade (a antena, o talo) some e deixa a ponta no ar: liga a ponta ao corpo pelas células por onde o traço passa"""
    import heapq
    lab, n = ndi.label(al, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0
    if n < 2: return al
    al = al.copy(); corpo = lab == t.argmax()
    for j in np.argsort(-t)[1:]:
        if t[j] < 3: break
        custo = np.full(al.shape, np.inf); de = {}; fila = []
        for y, x in zip(*np.nonzero(lab == j)): custo[y, x] = 0; heapq.heappush(fila, (0, int(y), int(x)))
        fim = None
        while fila:
            d, y, x = heapq.heappop(fila)
            if d > custo[y, x]: continue
            if corpo[y, x]: fim = (y, x); break
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    v, u = y + dy, x + dx
                    if (dy or dx) and 0 <= v < al.shape[0] and 0 <= u < al.shape[1] and (cob[v, u] > .04 or al[v, u]):
                        q = d + (0 if al[v, u] else 1 / (cob[v, u] + .05)) * (1.4 if dy and dx else 1)
                        if q < custo[v, u]: custo[v, u] = q; de[v, u] = (y, x); heapq.heappush(fila, (q, v, u))
        while fim in de: al[fim] = True; fim = de[fim]
        corpo |= al & (lab == j) if fim else False
    return al


def pes(m, minimo=3.0):
    """as patas de uma peça só: cada ponta que desce até o chão é um pé, e sobe até encontrar a outra"""
    H, W = m.shape; dono = np.zeros(m.shape, int); base = {}; pai = {}; n = 0
    def raiz(i):
        while pai[i] != i: i = pai[i]
        return i
    nasc = {}; fim = {}
    for y in range(H - 1, -1, -1):
        lab, q = ndi.label(m[y])
        for j in range(1, q + 1):
            xs = np.nonzero(lab == j)[0]; a, b = max(0, xs[0] - 1), min(W, xs[-1] + 2)
            baixo = {raiz(i) for i in (dono[y + 1, a:b] if y + 1 < H else []) if i}
            if not baixo: n += 1; pai[n] = n; nasc[n] = y; base[n] = xs.mean(); r = n
            else:
                r = max(baixo, key=lambda i: nasc[i])
                for i in baixo - {r}: pai[i] = r; fim[i] = y  # a pata mais curta se junta aqui
            dono[y, xs] = r
    alto = {i: nasc[i] - fim.get(i, np.nonzero(m.any(1))[0].min()) for i in nasc}; vale = [i for i in nasc if alto[i] >= minimo]
    if not vale: return []
    sem = np.zeros(m.shape, int)
    for i in vale:
        g = m & (dono == i); g[:max(0, nasc[i] - 2)] = False; sem[g] = i
    d = np.stack([geo(m, sem == i) for i in vale]); q = d.argmin(0); return [(m & (q == j) & (d[j] < 1e5), base[i], nasc[i]) for j, i in enumerate(vale)]


def mestre(pintura, mapa, corpo, idade, boca=None, area=1.0, ajuste=(), espelho=False, aberto=None, mao=None, patas=None):
    """→ dict com as camadas (RGBA na grade do jogo), os pesos e os ossos"""
    im = Image.open(pintura).convert('RGB'); a = np.asarray(im).copy()
    if str(mapa).endswith('.npz'):  # a idade que cresceu do adulto (pet/cresce.py): as partes e os olhos vêm de lá, já no lugar
        Z = np.load(mapa); patas = patas or ('mao' in Z and bool(Z['mao'])); c = Z['c'].copy(); per = Z['pernas'].copy(); olhos = [tuple(float(v) for v in o) for o in Z['olhos']]; m = fina(im) if str(pintura)[:-4] != str(mapa)[:-4] else c > 0; j = ndi.distance_transform_edt(c == 0, return_indices=True)[1]; c = c[j[0], j[1]] * m; per = per[j[0], j[1]] * (c == PATA)
        if mao: olhos = [tuple(b) for b in mao if b != '+']
    else: m, c, olhos = partes(pintura, mapa, corpo, ajuste=[*ajuste, *(('c', *v, PATA, CORPO, PATA, NADA, BRACO) for v in patas or ())], mao=mao); per = pernas(im, m, c, corpo, patas)
    inteiro = (im, m, c, per, list(olhos))
    junto = corpo in ('bolota', 'golem', 'fantasma')
    # 1. os olhos pintados saem: a página põe os dela
    furo = np.zeros(m.shape, bool)
    for x, y, w, h in olhos:
        Y, X = np.ogrid[:m.shape[0], :m.shape[1]]; furo |= ((X - x) / (w / 2 + 7)) ** 2 + ((Y - y) / (h / 2 + 7)) ** 2 <= 1
    furo &= m; escuro = a @ LUZ < 70; limpo = apaga(a, furo, m & ~furo & ~escuro) if furo.any() else a
    # 2. a grade do jogo
    ys, xs = np.nonzero(m); w0, h0 = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1; W1, H1 = CAIXA[idade]
    k = max((m.sum() / (AREA[idade] * area)) ** .5, w0 / W1, h0 / H1)
    x0, y0 = xs.min() - 4 * k, ys.min() - 4 * k; W, H = int(np.ceil((w0 + 8 * k) / k)), int(np.ceil((h0 + 8 * k) / k))
    def corta(img, modo=Image.NEAREST):
        q = Image.new('RGB', (round(W * k), round(H * k))); src = Image.fromarray(img) if isinstance(img, np.ndarray) else img; q.paste(src, (-round(x0), -round(y0))); return q
    def cheia(img, mask):  # por fora, a cor da beira: a célula da beira não pega o fundo
        d = ndi.distance_transform_edt(~mask, return_indices=True)[1]; return img[d[0], d[1]]
    miolo = ndi.binary_erosion(m, OITO, iterations=2); miolo |= m & ~ndi.binary_dilation(miolo, OITO, iterations=4)  # a cor vem de dentro: a franja do fundo não entra
    cor = encolhe(corta(cheia(limpo, miolo)), W, H)
    cob = np.asarray(corta(np.repeat((m * 255).astype('uint8')[..., None], 3, 2)).convert('L').resize((W, H), Image.BOX)) / 255; al = liga(cob > .42, cob)
    votos = np.stack([np.asarray(corta(np.repeat(((c == i) * 255).astype('uint8')[..., None], 3, 2)).convert('L').resize((W, H), Image.BOX)).astype(int) for i in range(1, 9)]); P = votos.argmax(0) + 1
    lab, n = ndi.label(al, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; al &= np.isin(lab, np.nonzero(t >= 5)[0]); P[~al] = 0
    g = lambda x, y: np.array([(x - x0) / k - .5, (y - y0) / k - .5])
    # 3. a linha de fora sai (a página a refaz em cada quadro), e dela sai a cor da linha
    p1 = np.pad(al, 1); beira = al & ~(p1[:-2, 1:-1] & p1[2:, 1:-1] & p1[1:-1, :-2] & p1[1:-1, 2:]); L = cor @ LUZ; dl = np.where(al & ~beira, L, np.nan)
    with np.errstate(all='ignore'): viz = np.nanmax(np.stack([np.roll(dl, (dy, dx), (0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]), 0)
    linha = beira & (L < 96) & (np.nan_to_num(viz, nan=-1) > L + 16)
    dentro_c = np.median(cor[al & ~beira], 0) if (al & ~beira).any() else np.array([90, 60, 60]); tinta = np.median(cor[linha], 0) if linha.sum() > 12 else dentro_c * .3
    antes, P0 = al, P.copy(); corpo_v = al & ~linha; lab, n = ndi.label(corpo_v, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; al = corpo_v & np.isin(lab, np.nonzero(t >= 4)[0])
    al = liga(al, np.where(antes, np.maximum(cob, .3), 0)); P = np.where(al, P0, 0)  # o talo escuro e fino saiu junto com a linha: volta por onde passava, e a ponta não fica no ar
    pv = np.stack([np.asarray(corta(np.repeat(((per == i) * 255).astype('uint8')[..., None], 3, 2)).convert('L').resize((W, H), Image.BOX)).astype(int) for i in range(1, per.max() + 1)]) if per.any() else None
    if olhos:  # o olho de bichinho é grande: quem nasceu de olho miúdo ganha um maior no mesmo lugar
        mn = OLHO_MIN.get(corpo, .185) * (AREA[idade] * area) ** .5 * k; f = min(1.55, max(1, mn / max(olhos[0][2], olhos[0][3]))); olhos = [(x, y, w * f, h * f) for x, y, w, h in olhos]
    Q = dict(marcada=bool(patas), inteiro=inteiro, x0=x0, y0=y0, pernas=(pv.argmax(0) + 1) * (P == PATA) if pv is not None else np.zeros((H, W), int), W=W, H=H, k=k, cor=cor, al=al, P=P, olhos=[(*g(x, y), w / k, h / k) for x, y, w, h in olhos], tinta=tinta)
    nomeia(Q, corpo); Q['ossos'], Q['um'], Q['dois'], Q['peso'], Q['pe'] = arma(Q, corpo)
    Q['fundo'], Q['fum'] = prende(Q, *tras(Q))
    if aberto: Q['boca'] = abre(aberto, im, m, c, Q, corta, cheia, g, furo)
    return Q


def nomeia(Q, corpo):
    """o pedaço que ficou com o nome da peça errada (a mancha creme do ombro lida como cabeça, a armação dos óculos lida como corpo) passa para quem ele encosta"""
    P, al = Q['P'], Q['al']; muda = []
    if corpo in ('bolota', 'golem', 'fantasma'): return
    cab = (P == CABECA) & al; lab, n = ndi.label(cab, OITO)
    if n > 1:  # a cabeça é o pedaço que tem os olhos
        t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; ol = [(int(round(y)), int(round(x))) for x, y, *_ in Q['olhos']]; perto = ndi.distance_transform_edt(~cab, return_indices=True)[1]
        nota = {i: sum(lab[perto[0][o], perto[1][o]] == i for o in ol if 0 <= o[0] < P.shape[0] and 0 <= o[1] < P.shape[1]) * 1e4 + t[i] for i in range(1, n + 1)}; dona = max(nota, key=nota.get); longe = ndi.distance_transform_edt(lab != dona)
        for i in range(1, n + 1):
            q = lab == i; viz = P[ndi.binary_dilation(q, OITO) & al & ~q]; v = {k: int((viz == k).sum()) for k in (CORPO, BRACO, ORELHA)}; k = max(v, key=v.get)
            if i != dona and v[k] and (longe[q].min() > 2.9 or t[i] < 5): muda.append((q, k))
    cor = (P == CORPO) & al; lab, n = ndi.label(cor, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0
    for i in range(1, n + 1):
        q = lab == i; viz = P[ndi.binary_dilation(q, OITO) & al & ~q]
        if i != t.argmax() and len(viz) and (viz == CABECA).mean() > .55: muda.append((q, CABECA))
    for q, k in muda: P[q] = k


class Osso:
    def __init__(s, nome, pai, a, b, z, parte, m, solto=False, macio=3.0): s.nome, s.pai, s.a, s.b, s.z, s.parte, s.m, s.solto, s.macio = nome, pai, np.array(a, float), np.array(b, float), z, parte, m, solto, macio


def cadeia(m, inicio, n):
    """divide uma peça comprida em n pedaços pela distância até o começo → [(juntas), distância]"""
    d = geo(m, inicio); perto = m & (d < 1e5); solta = m & ~perto
    if solta.any() and perto.any(): j = ndi.distance_transform_edt(~perto, return_indices=True)[1]; d[solta] = d[j[0], j[1]][solta]  # a faísca solta anda com a ponta
    d[d > 1e5] = -1; fim = d.max(); pts = [meio(m & (d >= 0) & (d <= 1.5))]
    for i in range(1, n): f = m & (np.abs(d - fim * i / n) <= 1.2); pts.append(meio(f) if f.any() else pts[-1])
    f = m & (d >= fim - 1.2); pts.append(meio(f)); return pts, d, fim


def toque(a, b): return a & ndi.binary_dilation(b, OITO)


def arma(Q, corpo):
    P, al, H, W = Q['P'], Q['al'], Q['H'], Q['W']; S = lambda k: P == k; ys = np.nonzero(al.any(1))[0]; alto = ys.max() - ys.min() + 1; O = []; T = {}
    cab, cor, laco, cauda = S(CABECA), S(CORPO), S(LACO), S(CAUDA); junto = corpo in ('bolota', 'golem', 'fantasma')
    if junto and not cab.any(): cab, cor = cor, cab & False
    if junto and corpo != 'fantasma': cab = cab | cor; cor = cor & False
    if not junto and not cor.any(): cor = laco if laco.any() else cab
    tronco = cab if junto else cor
    # o tronco
    yy, xx = np.nonzero(tronco); xq = lambda f: np.quantile(xx, f)
    if corpo in ('quadrupede', 'inseto', 'anfibio'):
        e = tronco & (np.indices(P.shape)[1] <= xq(.3)); d = tronco & (np.indices(P.shape)[1] >= xq(.7)); a, b = meio(e), meio(d)
    else: a, b = np.array([xx.mean(), np.quantile(yy, .92)]), np.array([xx.mean(), np.quantile(yy, .08)])
    O.append(Osso('body', 'root', a, b, 2, CORPO if not junto else CABECA, tronco, macio=0))
    # a cabeça
    if not junto and cab.any():
        base = toque(cab, laco | cor | S(BRACO)); base = base if base.any() else cab & (np.indices(P.shape)[0] >= np.nonzero(cab)[0].max() - 1); a = meio(base); c0 = meio(cab)
        pai = 'neck3' if corpo == 'serpente' else 'body'; O.append(Osso('head', pai, a, c0, 5, CABECA, cab, macio=2.5))
    elif junto: # a metade de cima do bloco balança um pouco mais que a de baixo
        c0 = meio(cab); topo = np.nonzero(cab)[0].min(); O.append(Osso('head', 'body', (c0[0], c0[1] + .12 * alto), (c0[0], topo), 2, CABECA, cab, macio=.3 * alto))
    cabeca = 'head'
    # a serpente: o pescoço é uma corrente de três
    if corpo == 'serpente' and S(BRACO).any():
        nk = S(BRACO); ini = toque(nk, cor); ini = ini if ini.any() else nk & (np.indices(P.shape)[0] >= np.nonzero(nk)[0].max() - 1); pts, d, fim = cadeia(nk, ini, 3)
        for i in range(3): O.insert(1 + i, Osso(f'neck{i + 1}', 'body' if not i else f'neck{i}', pts[i], pts[i + 1], 3 + i * .1, BRACO, nk & (d >= fim * i / 3) & ((d < fim * (i + 1) / 3) | (i == 2)), macio=2.5))
        T['neck'] = (d, fim)
    elif corpo == 'serpente':
        for o in O: o.pai = 'body' if o.pai == 'neck3' else o.pai
    # a cauda (ou o rabicho do fantasma, ou o abdome do inseto)
    if cauda.sum() >= 5:
        gs = pecas(cauda, 5); gr = max(gs, key=lambda q: q.sum()).copy(); raiz_ = gr.copy(); longe_ = ndi.distance_transform_edt(~gr)
        for q in pecas(cauda, 1):
            if not (q & gr).any() and longe_[q].min() <= 5 and not (toque(q, tronco).any() and q.sum() >= 5): gr |= q  # a estrela, a chama e a flor que não encostam
        gs = [q for q in gs if not (q & gr).any()]; ini = toque(raiz_, tronco | laco); ini = ini if ini.any() else toque(raiz_, S(PATA) | S(BRACO)); ini = ini if ini.any() else gr & (np.indices(P.shape)[1] >= np.nonzero(gr)[1].max() - 1)
        pts, d, fim = cadeia(gr, ini, 3); n = 1 if fim < 5 or corpo == 'inseto' else 2 if fim < 13 else 3
        if n != 3: pts, d, fim = cadeia(gr, ini, n)
        z = 1 if corpo != 'fantasma' else 1.9
        for i in range(n): O.append(Osso(f'tail{i + 1}', ('head' if corpo == 'fantasma' else 'body') if not i else f'tail{i}', pts[i], pts[i + 1], z, CAUDA, gr & (d >= fim * i / n) & ((d < fim * (i + 1) / n) | (i == n - 1)), macio=3.0))
        T['tail'] = (d, fim)
        for q in gs: P[q] = CABECA if junto else CORPO; tronco |= q
    # as orelhas, a crista, as antenas
    dono = tronco if junto else cab; gs = sorted(pecas(S(ORELHA), 3), key=lambda q: meio(q)[0]); vistos = []
    for q in gs:
        base = toque(q, dono); base = base if base.any() else q & (np.indices(P.shape)[0] >= np.nonzero(q)[0].max()); a = meio(base); d = geo(q, base); d[d > 1e5] = -1; b = meio(q & (d >= d.max() - .8)); vistos.append((q, a, b, d))
    lado = [v for v in vistos if v[0].sum() >= 5]
    nomes = {0: [], 1: ['earn'], 2: ['earn', 'earf'], 3: ['earn', 'crest', 'earf']}.get(len(lado), ['earn', 'crest', 'crest2', 'earf'] + [f'crest{i}' for i in range(3, 9)])
    if len(lado) == 1 and corpo in ('bolota', 'golem', 'fantasma', 'quadrupede', 'bipede'):
        q, a, b, d = lado[0]; hx = meio(dono)[0]; nomes = ['crest'] if abs(a[0] - hx) < .2 * (np.ptp(np.nonzero(dono)[1]) + 1) else ['earn']
    for nome, (q, a, b, d) in zip(nomes, lado): O.append(Osso(nome, cabeca, a, b, {'earn': 5.5, 'earf': 4.8}.get(nome, 5.2) if not junto else {'earn': 2.6, 'earf': 1.7}.get(nome, 2.4), ORELHA, q, macio=2.2))
    # os braços (ou as asas): o de perto passa na frente do corpo
    if corpo != 'serpente':
        gs = sorted(pecas(S(BRACO), 6), key=lambda q: -q.sum())
        if corpo == 'golem':  # a fita do pulso corta o braço em dois: o de cada lado é um só
            cx = meio(tronco)[0]; gs = [np.any(l, 0) for l in ([q for q in gs if meio(q)[0] < cx], [q for q in gs if meio(q)[0] >= cx]) if l]
        gs = gs[:2]; gs.sort(key=lambda q: meio(q)[0]); alvo = 'body'
        if len(gs) == 1: nomes = ['armn'] if meio(gs[0])[0] <= meio(tronco)[0] + 2 else ['armf']
        else: nomes = ['armn', 'armf']
        for nome, q in zip(nomes, gs):
            yy, xx = np.nonzero(q); top = q & (np.indices(P.shape)[0] <= np.quantile(yy, .22)); enc = toque(q, tronco | laco | cab)
            if corpo == 'golem':  # o ombro: o alto do braço, do lado do corpo
                ty, tx = np.nonzero(top); lado_ = 1 if meio(q)[0] < meio(tronco)[0] else -1; a = np.array([np.quantile(tx, .5 + .2 * lado_), np.quantile(ty, .6)])
            elif corpo in ('ave', 'inseto', 'bolota') and enc.any():  # sai do lado que encosta no corpo
                cc = meio(tronco); ye, xe = np.nonzero(enc); j = np.argsort((xe - cc[0]) ** 2 * .6 + (ye - (np.nonzero(tronco)[0].min() + .35 * alto)) ** 2)[:max(2, len(xe) // 4)]; a = np.array([xe[j].mean(), ye[j].mean()])
            else: a = meio(top)
            a = dentro_de(q, a); d = geo(q, (np.indices(P.shape)[1] - a[0]) ** 2 + (np.indices(P.shape)[0] - a[1]) ** 2 <= 2.6); d[d > 1e5] = -1; b = meio(q & (d >= d.max() - 1.5))
            O.append(Osso(nome, alvo, a, b, 4 if nome == 'armn' else .8, BRACO, q, solto=True, macio=2.0))
    # as patas, uma por pé
    pt = S(PATA); lista = []
    if pt.any():
        for q in pecas(pt, 4): lista += [(g, x, y) for g, x, y in (pes(q) or [(q, meio(q)[0], np.nonzero(q)[0].max())])]
        pn = Q['pernas']; outra = []
        for i in range(1, pn.max() + 1):
            q = pt & (pn == i); fy, fx = np.nonzero(q)
            if q.sum() >= (3 if Q['marcada'] else 6): outra.append((q, fx[fy >= fy.max() - 1].mean(), fy.max()))
        gd = [v for v in lista if v[0].sum() >= 6]; rot = [int(np.bincount(pn[v[0]]).argmax()) for v in gd]; chao = {r: max(v[2] for v, s in zip(gd, rot) if s == r) for r in rot}
        solto = all(v[2] == chao[r] or v[2] < chao[r] - .08 * alto for v, r in zip(gd, rot))  # a coxa que se soltou do pé (a canela sumiu na grade) volta para a perna dela
        if Q['marcada'] or len(outra) > len(gd) or corpo not in ('quadrupede', 'inseto', 'anfibio') and len(outra) == 2 and 0 not in rot and len(set(rot)) == len(outra) and solto: lista = outra
        lista = [v for v in lista if v[0].sum() >= (3 if Q['marcada'] else 4)]; lista.sort(key=lambda v: v[1]); maxi = {'quadrupede': 4, 'inseto': 6, 'anfibio': 4}.get(corpo, 2)
        if junto and len(lista) == 1: q = lista.pop()[0]; P[q] = CABECA; tronco |= q  # um pé só não anda: o filhote redondo pula inteiro
        while len(lista) > maxi: i = min(range(len(lista)), key=lambda j: lista[j][0].sum()); q = lista.pop(i)[0]; P[q] = CABECA if junto else CORPO; tronco |= q
        ordem = sorted(range(len(lista)), key=lambda i: lista[i][2]); longe = set()
        if corpo in ('quadrupede', 'anfibio') and len(lista) >= 3: longe = set(ordem[:len(lista) - 2])
        elif corpo == 'inseto': longe = set(ordem[:len(lista) // 2])
        elif len(lista) == 2: longe = {1} if lista[1][2] <= lista[0][2] + 1 else {0}
        for i, (q, x, y) in enumerate(lista):
            yy, xx = np.nonzero(q); y1 = yy.max(); sola = np.array([xx[yy >= y1 - 1].mean(), y1 + .5]); enc = toque(q, tronco); a = meio(enc) if enc.any() else np.array([xx[yy <= yy.min() + 1].mean(), yy.min()])
            a = np.array([a[0], min(a[1], yy.min() + 1.5)]); a[1] -= min(3, .06 * alto); O.append(Osso(f'leg{i + 1}', 'body', a, sola, .5 if i in longe else 3, PATA, q, macio=2.6))
    # o laço: a volta acompanha o corpo, as pontas balançam
    if laco.any():
        gola = toque(laco, cab) if not junto else laco & ndi.binary_dilation(al & ~laco, OITO, iterations=2); gola = gola if gola.any() else laco; d = geo(laco, gola); d[d > 1e5] = 99; larg = max(3.2, .085 * alto) if not junto else 1.5
        volta = laco & (d <= larg); pontas = [q for q in pecas(laco & ~volta, 4)]; ref = meio(volta) if volta.any() else meio(laco)
        prende = 'neck3' if any(o.nome == 'neck3' for o in O) else 'body'
        if junto:  # a fita vai com a peça onde está amarrada
            perto = {}
            for o in O:
                if o.m is not None: perto[o.nome] = (ndi.binary_dilation(laco, OITO, iterations=2) & o.m).sum() / (4 if o.nome in ('body', 'head') else 2 if o.nome.startswith('tail') and corpo != 'fantasma' else 1)
            prende = max(perto, key=perto.get) if perto else 'body'
            if prende in ('body', 'head') and any(o.nome == 'head' for o in O): v = ndi.binary_dilation(laco, OITO, iterations=2) & tronco; prende = 'head' if v.any() and meio(v)[1] < next(o.a[1] for o in O if o.nome == 'head') else 'body'  # em cima é a cabeça que o leva
        zl = 3.4 if not junto else max(3.2, max((o.z for o in O if o.nome == prende), default=2) + .3)
        O.append(Osso('knot', prende, ref, ref + [2, 1], zl, LACO, volta, macio=0))
        for i, q in enumerate(sorted(pontas, key=lambda q: -q.sum())[:2]):
            enc = toque(q, volta); a = meio(enc) if enc.any() else meio(q); dd = geo(q, enc if enc.any() else q); dd[dd > 1e5] = -1; O.append(Osso('scarfa' if not i else 'scarfb', 'knot', a, meio(q & (dd >= dd.max() - 1)), zl + .2, LACO, q, macio=2.0))
        resto = laco & ~volta
        for o in O:
            if o.parte == LACO: resto &= ~o.m
        no = O[[o.nome for o in O].index('knot')]; fitas = [o for o in O if o.nome.startswith('scarf')]
        for q in pecas(resto, 1):  # o retalho anda com quem ele encosta: a volta ou a ponta
            perto = max([no, *fitas], key=lambda o: toque(q, o.m).sum()); perto.m |= q
    # -- os pesos: cada pixel é do osso da peça dele e, perto da junta, um pouco do vizinho
    nome = {o.nome: i for i, o in enumerate(O)}; um = np.full(P.shape, -1); dois = np.full(P.shape, -1); peso = np.ones(P.shape); Y, X = np.indices(P.shape)
    for i, o in enumerate(O):
        if o.nome == 'head' and junto: continue
        um[o.m & al] = i
    sobra = al & (um < 0)
    if sobra.any() and (um >= 0).any():  # o pedacinho sem osso anda com o vizinho; o da orelha, com a cabeça
        j = ndi.distance_transform_edt(um < 0, return_indices=True)[1]; um[sobra] = um[j[0], j[1]][sobra]
        if 'head' in nome: um[sobra & np.isin(P, (ORELHA, CABECA))] = nome['head']
    um[al & (um < 0)] = 0
    for i, o in enumerate(O):
        if o.nome == 'head' and junto:  # o bloco: em cima é cabeça, embaixo é corpo, e a passagem é macia
            f = np.clip((o.a[1] + o.macio / 2 - Y) / o.macio, 0, 1); g = (um == 0); up = g & (f > .5); dn = g & (f > 0) & ~up
            um[up] = i; dois[up] = 0; peso[up] = f[up]; dois[dn] = i; peso[dn] = 1 - f[dn]; continue
        if o.pai not in nome or o.macio <= 0: continue
        j = nome[o.pai]
        if o.nome.startswith('knot'): continue
        u = o.b - o.a; u = u / (np.hypot(*u) + 1e-6); base = o.m & ((X - o.a[0]) ** 2 + (Y - o.a[1]) ** 2 <= 9); raio = 3.0
        if o.solto: ini = o.m & ((X - o.a[0]) ** 2 + (Y - o.a[1]) ** 2 <= 2.6)
        else:
            pais = np.zeros(P.shape, bool)
            for q in O:
                if q.nome == o.pai or (q.nome == 'knot' and o.pai == 'body') or (junto and q.nome in ('body', 'head')): pais |= q.m
            ini = toque(o.m, pais); ini = ini if ini.any() else base
        d = geo(o.m, ini) if ini.any() else np.zeros(P.shape); g = o.m & (um == i) & (d < o.macio); dois[g] = j; peso[g] = np.clip(.5 + .5 * d[g] / o.macio, .5, 1)
        # do lado do pai: só em volta da junta, na largura da peça
        s = (X - o.a[0]) * u[0] + (Y - o.a[1]) * u[1]; lat = np.abs(-(X - o.a[0]) * u[1] + (Y - o.a[1]) * u[0]); meia = max(2.0, min(5.0, (o.m.sum() / (np.hypot(*(o.b - o.a)) + 2)) / 2))
        g = (um == j) & (s > -o.macio) & (s < 1.5) & (lat <= meia) & (dois < 0) & al
        if not o.solto and o.nome != 'head': dois[g] = i; peso[g] = np.clip(.5 + .5 * -s[g] / o.macio, .5, 1)
    pe = np.array([meio(tronco | S(PATA))[0], np.nonzero(al.any(1))[0].max() + 1.0]); return O, um, dois, peso, pe


ATRAS = {'head': 6, 'earn': 4, 'earf': 3, 'crest': 3, 'armn': 9, 'scarfa': 9, 'scarfb': 6, 'knot': 4}
def casco(m, folga=0):
    """o contorno convexo de uma peça: o corpo que se adivinha atrás do braço"""
    from scipy.spatial import ConvexHull
    y, x = np.nonzero(m)
    if len(x) < 4 or np.ptp(x) < 2 or np.ptp(y) < 2: return m
    h = ConvexHull(np.stack([x, y], 1).astype(float)); Y, X = np.indices(m.shape); return np.all(h.equations[:, 0, None, None] * X + h.equations[:, 1, None, None] * Y + h.equations[:, 2, None, None] <= folga + 1e-6, 0)


def flanco(O, um, al, nome):
    """o lado do corpo que o braço esconde: o contorno do tronco e o de cada pata, cada um no seu, e a dobra do quadril fechada entre eles"""
    tronco = [j for j, q in enumerate(O) if q.nome in ('body', 'neck1', 'neck2', 'tail1') or q.nome == 'head' and 'neck1' not in nome]; f = casco(np.isin(um, tronco) & al)
    for j, q in enumerate(O):
        if q.nome.startswith('leg'): f |= casco((um == j) & al)
    f = np.pad(f, 6); return ndi.binary_closing(f, OITO, iterations=4)[6:-6, 6:-6]


def manda(c, perto=34):
    """a cor que manda num punhado: a que tem mais vizinhas parecidas (a mediana de vermelho, creme e azul dá um cinza que não existe no bicho)"""
    c = np.asarray(c, float); d = np.linalg.norm(c[:, None] - c[None], axis=2) < perto; return c[d[d.sum(1).argmax()]].mean(0)


def tras(Q):
    """a pele que existe atrás das peças da frente: a cor do vizinho mais perto, sem a linha escura"""
    O, um, cor, al = Q['ossos'], Q['um'], Q['cor'], Q['al']; L = cor @ LUZ; fundo = np.zeros((*al.shape, 4), 'uint8'); fum = np.full(al.shape, -1); nome = {o.nome: i for i, o in enumerate(O)}
    claro = L > min(58, np.quantile(L[al], .22)); pano = ndi.binary_dilation(np.isin(um, [j for j, q in enumerate(O) if q.parte == LACO]), OITO, iterations=2)
    for i, o in enumerate(O):
        lim = ATRAS.get(o.nome) or (5 if o.nome.startswith(('leg', 'crest')) and o.z > 2 else 0)
        if not lim: continue
        fonte = np.zeros(al.shape, bool)
        for j, q in enumerate(O):
            if j != i and q.z < o.z and q.nome not in ('scarfa', 'scarfb', 'earn', 'earf', 'armf', *(('knot',) if o.nome == 'armn' else ())) and not (q.nome.startswith('leg') and o.nome != 'armn'): fonte |= um == j  # o braço de longe já está atrás do corpo: nada dele continua por baixo do laço
        fonte &= al; Yg, Xg = np.indices(al.shape); limpa = fonte & claro; sem = limpa & ~pano
        if sem.sum() > 12: limpa = sem  # a sombra que o laço faz no corpo também não
        if limpa.sum() > 24:  # a cor solta (um pixel de sombra do laço) não se espalha pelo flanco
            c = cor[limpa].astype(float); comum = (np.linalg.norm(c[:, None] - c[None], axis=2) < 44).sum(1) >= max(6, .05 * len(c)); limpa[limpa] = comum if comum.any() else True
        for j, q in enumerate(O):  # a cauda que passa ao lado não continua atrás: só a raiz dela
            if q.nome.startswith('tail') and q.z < o.z: fonte &= ~((um == j) & ((Xg - O[nome['tail1']].a[0]) ** 2 + (Yg - O[nome['tail1']].a[1]) ** 2 > 49))
        limpa &= fonte
        if not limpa.any(): continue
        d1 = ndi.distance_transform_edt(~fonte); d, idx = ndi.distance_transform_edt(~limpa, return_indices=True); g = (um == i) & (d1 <= lim) & (fum < 0)
        if o.nome in ('armn', 'scarfa', 'scarfb', 'knot'): g &= flanco(O, um, al, nome)
        if o.nome.startswith('leg'):  # atrás da pata só existe a barriga, não outro toco de pata
            v = np.isin(um, [j for j, q in enumerate(O) if q.nome in ('body', 'head', 'tail1')]) & al; g &= casco((um == nome['body']) & al, 1) | ndi.binary_closing(np.pad(v, 6), OITO, iterations=3)[6:-6, 6:-6]
        if o.nome.startswith(('ear', 'crest')) and toque(o.m & al, al & ~o.m).sum() < 16:  # a antena não deixa um toco de cabeça para trás; a juba, que dá a volta no rosto, sim
            g &= casco(np.isin(um, [j for j, q in enumerate(O) if q.nome == 'head' or q.nome == 'body' and O[nome['head']].z == 2]) & al, .5) if 'head' in nome else True
        if o.nome.startswith(('leg', 'arm', 'scarf', 'knot')): g &= ndi.binary_opening(np.pad(g | fonte, 3, mode='edge'), OITO)[3:-3, 3:-3]  # o fio de um pixel na beira do contorno sairia solto
        if o.nome == 'armn':  # o flanco: a cor vem da mesma altura do corpo e de um pouco para dentro, onde a sombra e a linha do braço não chegam
            longe = limpa & (ndi.distance_transform_edt(um != i) > 2.6)
            if longe.sum() > 12: idx = ndi.distance_transform_edt(~longe, sampling=(2.2, 1), return_indices=True)[1]
        if o.nome == 'head':  # o pescoço: um topo redondo, da cor do corpo (nunca do laço)
            enc = toque(um == i, (um >= 0) & (um != i)); ye, xe = np.nonzero(enc) if enc.any() else (np.array([o.a[1]]), np.array([o.a[0]])); g &= ((Xg - np.median(xe)) / max(3, np.ptp(xe) / 2 - 2)) ** 2 + ((Yg - np.median(ye) - 1) / (lim + 1)) ** 2 <= 1
            pele = al & claro & np.isin(um, [j for j, q in enumerate(O) if q.nome in ('body', 'neck1', 'neck2', 'neck3')])
            if pele.any() and g.any():
                idx = ndi.distance_transform_edt(~pele, return_indices=True)[1]; perto = pele & (np.hypot(Xg - np.median(xe), Yg - np.median(ye)) < 14); fundo[g, :3] = manda(cor[perto if perto.sum() > 8 else pele]); fundo[g, 3] = 255; fum[g] = um[idx[0], idx[1]][g]; continue
        fundo[g, :3] = cor[idx[0], idx[1]][g]; fundo[g, 3] = 255; fum[g] = um[idx[0], idx[1]][g]
    return fundo, fum


def prende(Q, fundo, fum):
    """nada fica para trás quando uma peça gira: a pele escondida é de quem ela encosta, o que passa da junta é do pai, e a peça que só encosta no
    corpo por trás de outra ganha o pedaço que falta"""
    O, um, cor, al = Q['ossos'], Q['um'], Q['cor'], Q['al']; nome = {o.nome: i for i, o in enumerate(O)}; pai = [nome.get(o.pai, 0) for o in O]; Y, X = np.indices(al.shape); z = np.array([o.z for o in O])
    for i, o in enumerate(O):  # do outro lado da junta já é do pai
        if not o.nome.startswith(('leg', 'tail', 'arm', 'ear', 'crest', 'neck')): continue
        u = o.b - o.a; u = u / (np.hypot(*u) + 1e-6); g = (fum == i) & ((X - o.a[0]) * u[0] + (Y - o.a[1]) * u[1] < -1); fum[g] = pai[i]
    for _ in range(2):
        for i, o in enumerate(O):  # o pedaço escondido que não encosta na peça dele vai para quem encosta, ou some
            lab, n = ndi.label(fum == i, OITO)
            for k in range(1, n + 1):
                q = lab == k; volta = ndi.binary_dilation(q, OITO) & ~q
                if ((um == i) & al & (volta | q)).any(): continue
                viz = np.concatenate([um[volta & al], fum[volta & (fum >= 0)]]); viz = viz[(viz >= 0) & (viz != i)]; viz = viz[z[viz] <= z[um[q & al]].max(initial=0)] if (q & al).any() else viz
                viz = viz[[O[v].nome not in ('knot', 'scarfa', 'scarfb', 'armf') for v in viz]] if len(viz) else viz
                if len(viz): fum[q] = np.bincount(viz).argmax()
                else: fum[q] = -1; fundo[q] = 0
    for i, o in enumerate(O):
        if not o.nome.startswith(('leg', 'arm', 'ear', 'crest', 'tail', 'head')) or not (um == i).any(): continue
        j = pai[i]; dele = (um == i) & al; familia = {j} | {nome[k] for k in ('head', 'knot') if k in nome and (k == 'knot' or O[nome[k]].z == 2)}; casa = np.isin(um, list(familia)) & al | np.isin(fum, list(familia))
        mao = o.nome.startswith('arm') and not toque(dele, np.isin(um, [k for k, q in enumerate(O) if q.nome in ('body', 'head', 'knot')]) & al).any()  # do braço só se vê a mão
        if toque(dele, casa).any() and not mao: continue
        # a peça que não encosta no pai (a pata que se vê só do joelho para baixo): o pedaço que falta, da cor dela, vai até o corpo por baixo do que está pintado, e a junta sobe para lá
        d, idx = ndi.distance_transform_edt(~casa, return_indices=True); ay, ax = int(np.clip(round(o.a[1]), 0, al.shape[0] - 1)), int(np.clip(round(o.a[0]), 0, al.shape[1] - 1)); y, x = np.nonzero(dele); p = np.argmin(np.hypot(x - o.a[0], y - o.a[1]) + d[y, x] * .5); p0 = np.array([x[p], y[p]], float); alvo = np.array([idx[1][y[p], x[p]], idx[0][y[p], x[p]]], float)
        if mao: gola = (um == nome.get('knot', 0)) & al; gy, gx = np.nonzero(gola if gola.any() else casa); alvo = dentro_de(casa, (np.median(gx) + (4 if o.a[0] > np.median(gx) else -4), np.quantile(gy, .9)))  # o ombro, logo abaixo do laço
        v = alvo - p0; c = np.hypot(*v) + 1e-6; alvo = alvo + v / c * 2; v = alvo - p0; c = np.hypot(*v) + 1e-6
        t = np.clip(((X - p0[0]) * v[0] + (Y - p0[1]) * v[1]) / c ** 2, 0, 1); dist = np.hypot(X - p0[0] - v[0] * t, Y - p0[1] - v[1] * t); perto = dele & (np.hypot(X - p0[0], Y - p0[1]) <= 3.2); larg = max(1.1, min(2.6, np.ptp(x[np.abs(y - p0[1]) <= 1]) / 2 if (np.abs(y - p0[1]) <= 1).any() else 1.1))
        g = (dist <= larg) & ~dele & (~al | (z[np.maximum(um, 0)] >= o.z - 3)); tinta = manda(cor[perto]) if perto.sum() > 3 else cor[dele].mean(0); fundo[g, :3] = tinta; fundo[g, 3] = 255; fum[g] = i; o.a = alvo; Q['dois'][dele] = -1; Q['peso'][dele] = 1
        Q.setdefault('presas', []).append((o.nome, round(float(c), 1), int(g.sum())))
    return fundo, fum


def abre(aberto, im, m, c, Q, corta, cheia, g, furo):
    """a boca aberta: só o que muda na cara, na mesma grade → (RGBA, o centro da boca)"""
    a = np.asarray(im).astype(int); b = np.asarray(Image.open(aberto).convert('RGB').resize(im.size)).astype(int); dif = np.abs(a - b).max(2) > 46; zona = ndi.binary_dilation((c == CABECA) | (c == ORELHA), OITO, iterations=10) & ~ndi.binary_dilation(furo, OITO, iterations=6)
    dif &= zona; dif = ndi.binary_opening(dif, OITO, iterations=2); gs = pecas(dif, 60)
    return gs


def desenha(Q, z=12, ossos=True):
    """a prova: o mestre, os ossos por cima, as partes, os olhos"""
    H, W = Q['H'], Q['W']; q = np.dstack([Q['cor'], Q['al'].astype('uint8') * 255]); base = Image.new('RGBA', (W * z, H * z), (150, 152, 130, 255)); base.alpha_composite(Image.fromarray(q).resize((W * z, H * z), 0)); d = ImageDraw.Draw(base)
    for x, y, w, h in Q['olhos']: d.rectangle([(x + .5 - w / 2) * z, (y + .5 - h / 2) * z, (x + .5 + w / 2) * z, (y + .5 + h / 2) * z], outline=(255, 255, 255, 255), width=2)
    if ossos:
        for o in Q['ossos']:
            c = COR[o.parte]; a, b = (o.a + .5) * z, (o.b + .5) * z; d.line([*a, *b], fill=(0, 0, 0, 255), width=5); d.line([*a, *b], fill=(*c, 255), width=3); d.ellipse([a[0] - 5, a[1] - 5, a[0] + 5, a[1] + 5], fill=(*c, 255), outline=(0, 0, 0, 255), width=2)
    return base.convert('RGB')


if __name__ == '__main__':
    out = sys.argv[1]; ims = []
    for a in sys.argv[2:]:
        p, L, corpo, idade = a.split(':'); Q = mestre(p, L, corpo, idade); ims.append(desenha(Q, 9)); print(os.path.basename(p), (Q['W'], Q['H']), 'área', int(Q['al'].sum()), [o.nome for o in Q['ossos']], 'olhos', len(Q['olhos']), 'tinta', Q['tinta'].round().astype(int).tolist())
    H = max(i.height for i in ims); cv = Image.new('RGB', (sum(i.width + 8 for i in ims), H), (20, 20, 26)); x = 0
    for i in ims: cv.paste(i, (x, H - i.height)); x += i.width + 8
    cv.save(out); print(cv.size)
