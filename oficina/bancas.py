"""bancas.py: monta os 40 visuais das bancas a partir das peças pintadas. Coordenadas: x a partir do meio, y para cima a partir do pé, em pixels da arte."""
import os, json, sys, colorsys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from recorte import folha, liga
from reduz import reduz
Q = 144; PX, PY = 72, 132  # a célula das estruturas e o pé
def est(nome, c):
    f = f'corte/E{nome}.png'; im = np.array(Image.open(f)); x, y = c % 4 * Q, c // 4 * Q; return im[y:y+Q, x:x+Q].copy()
def franja(q, bg, voltas=3, sombra=True):
    """tira da beira os pixels do fundo e da sombra; o contorno escuro segura o resto"""
    c = q[..., :3].astype(float); r = c / bg; m, s = r.mean(2), r.max(2) - r.min(2); fora = np.abs(c - bg).max(2) < 26
    if sombra: fora |= (m > .4) & (m < 1.05) & (s < .34) & (c[..., 2] > c[..., 1] + 14) & (c[..., 2] > c[..., 0] + 10)
    for _ in range(voltas):
        a = q[..., 3] > 0; beira = a & ndi.binary_dilation(np.pad(~a, 1, constant_values=True))[1:-1, 1:-1]; tira = beira & fora
        if not tira.any(): break
        q[tira, 3] = 0
    return q
def coisa(nome, i, k, cols=5, cell=160, pasta='r17', cheio=False, rows=None, voltas=6, sombra=True):
    """a peça i da folha, reduzida k vezes e aparada. O recorte é feito na grade fina (de 2), onde a lâmina e o vidro ainda têm contorno"""
    os.makedirs('corte', exist_ok=True); g = f'corte/{nome}-fino.png'
    if not os.path.exists(g):
        src = Image.open(f'{pasta}/{nome}.png'); Image.fromarray(folha(f'{pasta}/{nome}.png', src.width // 2, src.height // 2, buraco=60)).save(g)
    f = f'corte/{nome}-{k}.png'
    if not os.path.exists(f):
        src = Image.open(f'{pasta}/{nome}.png'); reduz(src, round(src.width / k), round(src.height / k)).save(f)
    im = Image.open(f).convert('RGB'); m = Image.open(g).getchannel('A'); s = cell / k; r = i // cols; hs = (rows or cell) / k
    box = (round(i % cols * s), round(r * hs), round((i % cols + 1) * s), round((r + 1) * hs)); fina = m.crop(tuple(round(v * k / 2) for v in box)); fm = np.array(fina) > 0
    if cheio: fm = ndi.binary_fill_holes(fm)
    al = np.array(Image.fromarray(fm.astype('uint8') * 255).resize((box[2] - box[0], box[3] - box[1]), Image.BOX)) > 118
    q = np.dstack([np.array(im.crop(box)), al.astype('uint8') * 255]); q = franja(q, np.median(np.array(im)[:6].reshape(-1, 3), 0), voltas, sombra); al = q[..., 3] > 0; lab, n = ndi.label(al, np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=n + 1); q[(lab > 0) & (c[lab] < 5), 3] = 0; q = Image.fromarray(q); return q.crop(q.getbbox())
def limpa(a, tira, tol):
    d = np.min([np.abs(a[..., :3].astype(int) - np.array(t)).sum(2) for t in tira], 0); a[d < tol, 3] = 0; return a
def mapa(a, m, rampa):
    """troca a cor da região pela rampa, do escuro ao claro, na ordem da luz"""
    L = a[..., :3].astype(float) @ [.3, .59, .11]; v = L[m]; lo, hi = np.percentile(v, 2), np.percentile(v, 98); u = np.clip((L - lo) / max(1, hi - lo), 0, 1) * (len(rampa) - 1); R = np.array([[int(c[i:i+2], 16) for i in (1, 3, 5)] for c in rampa], float)
    i = np.clip(np.rint(u).astype(int), 0, len(rampa) - 1); a[m, :3] = R[i][m]; return a
def hsv(a):
    r = a[..., :3].astype(float) / 255; mx, mn = r.max(2), r.min(2); d = mx - mn + 1e-9; h = np.where(mx == r[..., 0], (r[..., 1] - r[..., 2]) / d % 6, np.where(mx == r[..., 1], (r[..., 2] - r[..., 0]) / d + 2, (r[..., 0] - r[..., 1]) / d + 4)) / 6
    return h, d / (mx + 1e-9), mx

# -- as estruturas: por nível, de onde vem cada uma. A série 72 é a dos níveis altos; a 73 tem o fundo de tábuas e as prateleiras; a 71, os postes grossos
SERIE = {1: ('72', 0), 3: ('72', 1), 4: ('73', 2), 6: ('71', 3), 7: ('72', 4), 9: ('72', 5), 10: ('72', 6)}
OURO = ('#4a2f1a', '#8a5a1e', '#c98a24', '#f2c23c', '#ffe88a')
TELHA = {'quitanda': ('#0f3b34', '#14553f', '#1f7a4c', '#2f9a55', '#5cc06a'), 'boticario': ('#2a1658', '#3f2380', '#5a33a6', '#7a4fc8', '#a57ce0'), 'atelie': ('#7a1f4e', '#b0306a', '#e0508c', '#f57aa8', '#ffabc8')}
def desloca(a, dx, up):
    b = np.zeros_like(a); H, W = a.shape[:2]; ys, xs = np.nonzero(a[..., 3]); y, x = ys - up, xs + dx; ok = (y >= 0) & (y < H) & (x >= 0) & (x < W); b[y[ok], x[ok]] = a[ys[ok], xs[ok]]; return b
def caixa(x0, u0, x1, u1):  # máscara em coordenadas do pé (u para cima)
    m = np.zeros((Q, Q), bool); m[PY - u1:PY - u0 + 1, PX + x0:PX + x1 + 1] = True; return m
def centro(a):  # o meio da banca, pela base
    xs = np.nonzero(a[PY - 12:PY - 4, :, 3].any(0))[0]; return round((xs.min() + xs.max()) / 2) - PX
def parede(key):
    """a textura do fundo de tábuas, da banca do nível 6 (postes grossos), sem nada na frente"""
    a = est(f'{key}_71', 3); a = desloca(a, -centro(a), 0); t = a[PY - 56:PY - 19, PX - 26:PX + 4, :3]; t = np.concatenate([t, t[:, ::-1][:, :26]], 1); return t  # 37 linhas (u 56 a 20) x 56 colunas (x -26 a 29)
def estrutura(key, lv):
    """(fundo, frente): a célula inteira em RGBA. O fundo é a parede de tábuas; o vão da frente fica vazado para quem atende"""
    base = max(n for n in SERIE if n <= lv); s, c = SERIE[base]; a = est(f'{key}_{s}', c); a = desloca(a, -centro(a), 0)
    a = tira_sombra(a); esc = (a[..., 3] > 0) & (a[..., :3].astype(int).sum(2) < 300); ys = np.nonzero(esc[PY - 10:PY + 10].sum(1) >= 14)[0]; a = desloca(a, 0, ys.max() - 10); a[PY + 1:, :, 3] = 0  # o pé na linha
    fundo = np.zeros_like(a); L = a[..., :3].astype(int); lum = L @ [.3, .59, .11]
    if base in (1, 3): return fundo, tira_sombra(a)
    if base in (7, 9, 10):
        alvo = L[PY - 38, PX]; perto = (np.abs(L - alvo).sum(2) < 60) & caixa(-28, 18, 28, 60); vao = liga(perto, caixa(-2, 36, 2, 40)); vao = ndi.binary_closing(np.pad(vao, 2), np.ones((3, 3)))[2:-2, 2:-2] & caixa(-28, 18, 28, 60)
    else:
        x0, x1, u0 = {4: (-27, 27, 23), 6: (-26, 27, 21)}[base]; vao = caixa(x0, u0, x1, 53); alto = caixa(x0, 54, x1, 60) & (lum < 62); vao |= liga(alto, caixa(x0, 54, x1, 54)) & ~ndi.binary_dilation(~alto & caixa(x0, 54, x1, 62) & (lum > 95), np.ones((3, 3)))
    T = parede(key); ys, xs = np.nonzero(vao)
    for y, x in zip(ys, xs): fundo[y, x, :3] = T[np.clip(y - (PY - 56), 0, 36), np.clip(x - (PX - 26), 0, 55)]; fundo[y, x, 3] = 255
    a[vao, 3] = 0
    if base == 4:  # as tiras do toldo que saíram desbotadas voltam para a cor do par
        for x0, x1, de, para in {'quitanda': ((-34, -29, (186, 168, 101), (254, 250, 212)), (20, 26, (218, 210, 193), (254, 254, 217))), 'boticario': ((21, 27, (165, 117, 85), (244, 206, 90)),), 'atelie': ((21, 27, (227, 213, 218), (253, 255, 224)), (-10, -8, (247, 213, 193), (253, 255, 224)), (14, 14, (247, 213, 193), (253, 255, 224)))}.get(key, ()):
            f = caixa(x0, 61, x1, 84) & (a[..., 3] > 0) & (lum > 95); a[f, :3] = np.minimum(a[f][:, :3] * (np.array(para) / np.array(de)), para).astype('uint8')
    if base == 4:  # as lanternas só chegam no 6
        solta = np.zeros((Q, Q), bool); solta[PY - 58:, :] = True; solta &= ~caixa(-36, 0, 36, 58); a[solta, 3] = 0
        lab, n = ndi.label(a[..., 3] > 0); keep = np.bincount(lab.ravel())[1:].argmax() + 1; a[lab != keep, 3] = 0; h, sat, v = hsv(a); a[((h < .05) | (h > .93)) & (sat > .5) & (PY - np.arange(Q)[:, None] < 62) & ((np.arange(Q) < PX - 36) | (np.arange(Q) > PX + 36)), 3] = 0; a[PY - 61:, :PX - 35, 3] = 0; a[PY - 61:, PX + 36:, 3] = 0
    a = tira_sombra(a)
    if base == 10:
        h, sat, v = hsv(a); up = PY - np.arange(Q)[:, None]
        if key != 'ferreiro':  # as telhas na cor da banca: só o vermelho e o laranja do telhado, o ouro fica
            ouro = (h > .085) & (h < .2) & (sat > .45) & (v > .5) if key == 'quitanda' else (h > .075) & (h < .2) & (sat > .4) & (v > .42)
            if key == 'quitanda': ouro |= (up < 66)
            tel = (a[..., 3] > 0) & (up > (62 if key == 'quitanda' else 54)) & (up < 88) & ~ouro & (sat > .35) & (v > .2) & ((h < .11) | (h > .9)); tel &= caixa(-38, 50, 38, 88)
            a = mapa(a, tel, TELHA[key])
        lan = ((h < .06) | (h > .92)) & (sat > .4) & (a[..., 3] > 0) & (up < 56) & (up > 36) & ~caixa(-31, 0, 31, 60); a = mapa(a, lan, OURO)
    return fundo, a
def tira_sombra(a):
    """a sombra lilás da folha que ficou no pé e do lado"""
    c = a[..., :3].astype(int); up = PY - np.arange(Q)[:, None]
    lil = (c[..., 2] > c[..., 0] + 14) & (c[..., 2] > c[..., 1] + 10) & (c.sum(2) > 330) & (a[..., 3] > 0) & (up < 26)
    fora = ~caixa(-31, 3, 31, 100); a[lil & fora, 3] = 0; return a
def peca_est(key, serie, c, x0, u0, x1, u1, tol=46):
    """um pedaço de uma estrutura (a prateleira com o que tem nela), sem a parede: a cor da parede sai pelas beiras do pedaço"""
    a = est(f'{key}_{serie}', c); q = a[PY - u1:PY - u0 + 1, PX + x0:PX + x1 + 1].copy(); b = np.concatenate([q[0], q[1], q[2]])[:, :3].astype(int); cor = np.median(b, 0)
    d = np.abs(q[..., :3].astype(int) - cor).sum(2); m = d < tol; q[liga(m, np.pad(np.zeros((q.shape[0] - 2, q.shape[1] - 2), bool), 1, constant_values=True)), 3] = 0; im = Image.fromarray(q); return im.crop(im.getbbox())
def cheia(im):  # fecha os buracos de dentro (a lâmina e o vidro têm quase a cor do fundo)
    a = np.array(im); a[ndi.binary_fill_holes(a[..., 3] > 0), 3] = 255; return Image.fromarray(a)
def pessoa(key, seed, k=4.8):
    """as quatro poses, aparadas na mesma caixa: [parada, olhos fechados, um braço, festa]; devolve (imagens, x do meio do corpo)"""
    f = f'corte/G{key}-{k}.png'
    if not os.path.exists(f): Image.fromarray(folha(f'r21/G{key}_{seed}.png', round(960 / k), round(240 / k))).save(f)
    im = Image.open(f); s = round(240 / k); out = []
    for i in range(4):
        q = im.crop((i * s, 0, (i + 1) * s, im.height)); a = np.array(q); ys = np.nonzero(a[..., 3].any(1))[0]; base = a[ys.max() - 6:ys.max() - 1, :, 3].any(0); xs = np.nonzero(base)[0]; out.append((q, (xs.min() + xs.max()) / 2, ys.max() + 1))
    return out
def soltas(path, k, junta=0, cheio=True, sombra=True, voltas=6):
    """todas as peças soltas de uma folha, da esquerda para a direita (de cima para baixo por fileira), reduzidas k vezes"""
    nome = os.path.basename(path)[:-4]; g = f'corte/{nome}-fino.png'; src = Image.open(path).convert('RGB')
    if not os.path.exists(g): Image.fromarray(folha(path, src.width // 2, src.height // 2, buraco=60)).save(g)
    m = np.array(Image.open(g).getchannel('A')) > 0
    if junta: m2 = ndi.binary_dilation(m, iterations=junta)
    else: m2 = m
    lab, n = ndi.label(m2, np.ones((3, 3))); box = ndi.find_objects(lab); out = []
    f = f'corte/{nome}-{k}.png'
    if not os.path.exists(f): reduz(src, round(src.width / k), round(src.height / k)).save(f)
    im = Image.open(f).convert('RGB'); bg = np.median(np.array(im)[:6].reshape(-1, 3), 0)
    for i, (sy, sx) in enumerate(box, 1):
        mm = m & (lab == i)
        if mm.sum() < 60: continue
        if cheio: mm = ndi.binary_fill_holes(mm)
        al = np.array(Image.fromarray(mm.astype('uint8') * 255).resize(im.size, Image.BOX)) > 118
        q = np.dstack([np.array(im), al.astype('uint8') * 255]); q = franja(q, bg, voltas, sombra); q = Image.fromarray(q); bb = q.getbbox()
        if bb: out.append(((sy.start // 120, sx.start), q.crop(bb)))
    return [q for _, q in sorted(out, key=lambda v: v[0])]
def crua(path, box, k, dist=26, cheio=True):
    """uma peça clara, que o recorte por luz confunde com o fundo: recorta pela distância da cor do fundo, na caixa dada (em pixels da folha)"""
    full = Image.open(path).convert('RGB'); a = np.array(full.crop(box)).astype(int); bg = np.median(np.concatenate([a[:4].reshape(-1, 3), a[:, :4].reshape(-1, 3)]), 0)
    m = np.abs(a - bg).max(2) > dist; lil = (a[..., 2] > a[..., 0] + 24) & (a[..., 2] > a[..., 1] + 30) & (a.sum(2) > 420) & (a.min(2) > 110); m &= ~lil; m = ndi.binary_opening(m, iterations=1); lab, n = ndi.label(m); m = lab == (np.bincount(lab.ravel())[1:].argmax() + 1)
    if cheio: m = ndi.binary_fill_holes(m)
    M = np.zeros((full.height, full.width), bool); M[box[1]:box[3], box[0]:box[2]] = m; w, h = round(full.width / k), round(full.height / k)
    q = np.array(reduz(full, w, h).convert('RGB')); al = np.array(Image.fromarray(M.astype('uint8') * 255).resize((w, h), Image.BOX)) > 118; im = Image.fromarray(np.dstack([q, al.astype('uint8') * 255])); return im.crop(im.getbbox())
