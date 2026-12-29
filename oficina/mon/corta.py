"""do tamanho da pintura para o pixel do jogo: tira o fundo e a sombra, reduz, fecha o contorno e alinha as cinco poses pelo pé (ou pelo meio, quem voa)"""
import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from recorte import recorta, fundo, liga
from reduz import reduz
from bancas import franja, hsv
TINTA = np.array([30, 24, 52])  # o contorno: o azul-escuro dos cenários
def sombra(a, m, bg):
    """a sombra no chão: um pedaço liso, mais escuro que o fundo, na faixa de baixo e encostado direto no fundo (o corpo sempre tem a linha escura no meio)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    ys, xs = np.nonzero(m); y0, y1 = ys.min(), ys.max() + 1; top = max(0, y1 - round((y1 - y0) * .34)); base = min(a.shape[0], y1 + 3); c = a[top:base].astype(int); M = m[top:base]; H, W = M.shape; idx = np.arange(H * W).reshape(H, W); fora = np.zeros_like(m)
    e = []
    for A, B, i, j in ((c[:, :-1], c[:, 1:], idx[:, :-1], idx[:, 1:]), (c[:-1], c[1:], idx[:-1], idx[1:])): ok = np.abs(A - B).max(2) < 15; e.append(np.stack([i[ok], j[ok]]))
    e = np.concatenate(e, 1); n, lab = connected_components(coo_matrix((np.ones(e.shape[1]), (e[0], e[1])), shape=(H * W, H * W)), directed=False); lab = lab.reshape(H, W); cnt = np.bincount(lab[M], minlength=n); L = c @ [.3, .59, .11]; Lb = bg @ [.3, .59, .11]
    fundo = ~M
    for i in np.nonzero(cnt >= 14)[0]:
        g = (lab == i) & M; cor = np.median(c[g], 0); l = cor @ [.3, .59, .11]; r = cor / bg
        if not (.3 * Lb < l < .985 * Lb) or r.max() - r.min() > .42: continue
        yy, xx = np.nonzero(g); d = ndi.binary_dilation(g, iterations=2) & ~g; volta = d.sum(); toca = (d & fundo).sum() / max(1, volta)
        if toca > .3 and (xx.max() - xx.min()) >= 1.2 * (yy.max() - yy.min()) and yy.max() > .45 * H: fora[top:base] |= g
    return fora
def fina(im, buraco=70, preta=False):
    """a máscara no tamanho da pintura"""
    a = np.array(im); m = recorta(a, buraco=buraco)
    if buraco > 9999:  # a asa transparente fica cheia; entre as patas, o buraco é buraco
        baixo = recorta(a, buraco=70); ys = np.nonzero(m.any(1))[0]; y = ys.min() + round((ys.max() - ys.min()) * .58); m[y:] = baixo[y:]
    bg = np.median(a[:10].reshape(-1, 3), 0).astype(float)
    for _ in range(4):  # a sombra sai em camadas: tirada a de fora, a de dentro encosta no fundo
        s = sombra(a, m, bg)
        if not s.any(): break
        m &= ~s; claro = a @ np.array([.3, .59, .11]) > 95; m &= ~(ndi.binary_dilation(s, iterations=2) & claro & ndi.binary_dilation(~m, iterations=1))
    if preta:  # a sombra da cor do contorno: o que é escuro, embaixo e longe da cor do corpo não é linha dele
        L = a @ np.array([.3, .59, .11]); esc = m & (L < 34); longe = ndi.distance_transform_edt(~(m & ~esc)) > 3.6; ys = np.nonzero(m.any(1))[0]; esc[:ys.max() - round((ys.max() - ys.min()) * .2)] = False; m &= ~(esc & longe)
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=2)); c = np.bincount(lab.ravel(), minlength=n + 1); c[0] = 0
    return m & np.isin(lab, np.nonzero(c >= 40)[0])
def contorno(q, forca=.72):
    """fecha o contorno: a beira que não brilha escurece para a tinta. O fogo, a luz e o gelo claro ficam sem linha"""
    a = q[..., 3] > 0; p = np.pad(a, 1); beira = a & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]); h, s, v = hsv(q); L = q[..., :3] @ [.3, .59, .11]
    brilha = ((s > .55) & (v > .85)) | (L > 236); m = beira & ~brilha; c = q[..., :3].astype(float); c[m] = c[m] * (1 - forca) + TINTA * forca; q[..., :3] = c.round().astype('uint8'); return q
def encolhe(im, W, H, lam=.9, n=7):
    """a redução que guarda o detalhe: em cada célula pesa mais quem foge da vizinhança (a pupila, a linha fina), e a cor que fica é uma da pintura, sem mistura"""
    x = np.array(im.convert('RGB')).astype(float); h, w = x.shape[:2]; u = (np.arange(n) + .5) / n
    ys = np.clip(((np.arange(H)[:, None] + u) * h / H).astype(int), 0, h - 1); xs = np.clip(((np.arange(W)[:, None] + u) * w / W).astype(int), 0, w - 1)
    s = x[ys[:, :, None, None], xs[None, None, :, :]]; s = s.transpose(0, 2, 1, 3, 4).reshape(H, W, n * n, 3); m = s.mean(2); g = np.stack([ndi.convolve(m[..., i], np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]]) / 16, mode='nearest') for i in range(3)], -1)
    d = np.sqrt(((s - g[:, :, None]) ** 2).sum(-1)) / 441; p = d ** lam + 1e-4; o = (s * p[..., None]).sum(2) / p.sum(2)[..., None]; i = ((s - o[:, :, None]) ** 2).sum(-1).argmin(2)
    return np.take_along_axis(s, i[..., None, None], 2)[:, :, 0].astype('uint8')
def rodape(a, bg, c):
    """o que sobrou da sombra no chão: a linha fina embaixo das patas, sem corpo em cima"""
    y1 = np.nonzero(a.any(1))[0].max()
    for y in range(y1, y1 - 4, -1):
        cima = a[y - 1]; apoio = cima | np.roll(cima, 1) | np.roll(cima, -1); lab, n = ndi.label(a[y])
        for i in range(1, n + 1):
            r = lab == i; w = r.sum()
            if w >= 4 and (cima & r).sum() < .5 * w: a[y] &= ~(r & ~(cima & r))
    return a
def pose(path, k, buraco=70, tira=(), linha=.72, cheio=.38, preta=False):
    """uma pintura no pixel do jogo: RGBA na grade de 384/k x 320/k. tira: caixas (x0, y0, x1, y1) da pintura que saem (a bola que veio na boca)"""
    im = Image.open(path).convert('RGB'); m = fina(im, buraco, preta)
    for x0, y0, x1, y1 in tira: m[y0:y1, x0:x1] = False
    a = np.array(im); d = ndi.distance_transform_edt(~m, return_indices=True)[1]; a = a[d[0], d[1]]  # por fora, a cor da beira: a célula da beira não pega o fundo
    W, H = round(im.width / k), round(im.height / k); c = encolhe(Image.fromarray(a), W, H); al = np.array(Image.fromarray(m.astype('uint8') * 255).resize((W, H), Image.BOX)) > 255 * cheio
    q = np.dstack([c, al.astype('uint8') * 255]); bg = np.median(np.array(im)[:10].reshape(-1, 3), 0); q = franja(q, bg, 1, True); a = rodape(q[..., 3] > 0, bg, q[..., :3].astype(float)); h, s, v = hsv(q)
    if preta:  # a linha que sobrou da sombra preta: escura, no rodapé e sem corpo encostado
        esc = a & (q[..., :3] @ np.array([.3, .59, .11]) < 62); y1 = np.nonzero(a.any(1))[0].max(); solta = esc & ~ndi.binary_dilation(a & ~esc, np.ones((3, 3))); solta[:y1 - 7] = False; a &= ~solta
    viz = ndi.convolve(a.astype(int), np.ones((3, 3), int), mode='constant') - a; a &= viz >= 1; lab, n = ndi.label(a, np.ones((3, 3))); t = np.bincount(lab.ravel(), minlength=n + 1); viva = np.bincount(lab.ravel(), ((s > .5) & (v > .75) | (v > .93)).ravel(), minlength=n + 1); t[0] = 0
    a &= np.isin(lab, np.nonzero((t >= 16) | ((t >= 2) & (viva >= .5 * t)))[0]); q[..., 3] = a * 255
    return contorno(q, linha)
def paleta(qs, n=30, raras=6):
    """todas as poses na mesma paleta curta: n cores, e mais as raras que ficaram longe (o olho, a língua)"""
    x = np.concatenate([q[q[..., 3] > 0][:, :3] for q in qs]).astype(int); im = Image.fromarray(x.astype('uint8')[None]); p = np.array(im.quantize(n, method=Image.Quantize.MEDIANCUT).getpalette()[:n * 3]).reshape(-1, 3).astype(float)
    def perto(v, p): return ((v[:, None] - p[None]) ** 2 @ np.array([.3, .59, .11])).argmin(1)
    for _ in range(6):
        i = perto(x, p)
        for j in range(len(p)):
            if (i == j).any(): p[j] = x[i == j].mean(0)
    for _ in range(raras):
        i = perto(x, p); e = np.abs(x - p[i]).max(1); pior = np.argsort(-e)[:max(4, len(x) // 400)]
        if e[pior].mean() < 26: break
        p = np.vstack([p, np.median(x[pior], 0)])
    p = np.unique(p.round().astype('uint8'), axis=0)
    for q in qs: m = q[..., 3] > 0; q[m, :3] = p[perto(q[m][:, :3].astype(int), p.astype(float))]
    return p
def caixa(q): y, x = np.nonzero(q[..., 3]); return x.min(), y.min(), x.max() + 1, y.max() + 1
def corpo(q):
    """a maior peça ligada (sem as faíscas e as gotas soltas)"""
    lab, n = ndi.label(q[..., 3] > 0, np.ones((3, 3))); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; return lab == t.argmax()
def monta(sel, alvo, voa, escalas=None, tiras=None, **kw):
    """sel: {pose: arquivo}. alvo: ('w' ou 'h', pixels) da pose a. Devolve {pose: (RGBA aparado, dx, dy)} a partir do pé"""
    escalas, tiras = escalas or {}, tiras or {}; m0 = fina(Image.open(sel['a']).convert('RGB')); ys, xs = np.nonzero(corpo(np.dstack([m0 * 0] * 3 + [m0 * 1]))); w0, h0 = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1; k0 = (w0 if alvo[0] == 'w' else h0) / alvo[1]; area0 = m0.sum(); out = {}
    for p, f in sel.items():
        if p in escalas: e = escalas[p]
        elif p == 'a': e = 1
        else: e = float(np.clip((area0 / max(1, fina(Image.open(f).convert('RGB')).sum())) ** .5, .86, 1.18))
        q = pose(f, k0 / e, tira=tiras.get(p, ()), **kw); b = corpo(q); y, x = np.nonzero(b); cx, cy = x.mean(), y.mean(); x0, y0, x1, y1 = caixa(q); pe = y.max() + 1
        out[p] = [q[y0:y1, x0:x1], x0 - cx, y0 - (cy if voa else pe), round(e, 3)]
    paleta([v[0] for v in out.values()])
    if voa:  # o meio do corpo de todos na altura da pose a, com o pé dela no chão
        q, dx, dy, _ = out['a']; chao = dy + q.shape[0]
        for p in out: out[p][2] -= chao
    return {p: (q, int(round(dx)), int(round(dy)), e) for p, (q, dx, dy, e) in out.items()}
