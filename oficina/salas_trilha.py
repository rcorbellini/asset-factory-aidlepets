from salas_final import *
T = lambda p: tom_bosque(p, .5)
def arvore(f, pts, box, neg=()): return suja(load(f), sam(f, pts, neg, box))
def tira(a, m, dx, dy=0):  # tapa a máscara com o pedaço da pintura que está a (dx, dy) dali
    ys, xs = np.nonzero(m); a[ys, xs] = a[np.clip(ys + dy, 0, H - 1), np.clip(xs + dx, 0, W - 1)]
_faixa = load('r26/trilha-riacho_72.png')
def trilha(a, fora, y0=262, y1=319):  # a trilha limpa, a do riacho, no lugar das linhas de régua: ela herda a sombra e a cor da que estava ali
    x = np.arange(W); u = 104 + np.abs((x + 90) % 484 - 242); t = a.copy(); t[y0:y1] = _faixa[y0:y1][:, u]; m = caixa(0, y0, W, y1) & ~fora; w = m.astype(float)
    g = lambda z: ndi.gaussian_filter(z, (7, 12))
    peso = g(w) + 1e-3
    for i in range(3): r = (g(a[..., i] * w) / peso) / np.maximum(g(t[..., i] * w) / peso, 1); t[..., i] *= np.clip(r, .45, 1.35)
    a[m] = t[m]; return a
def perto(k):  # além do Bosque, puxa para o riacho: as oito salas ficam na mesma mata
    ref = np.array(Image.open(D + 'riacho/pintura.png').convert('RGB')).astype(float).reshape(-1, 3)
    def f(p): p = T(p); q = p.reshape(-1, 3); t = (p - q.mean(0)) * (ref.std(0) / q.std(0)) + ref.mean(0); return np.clip(p * (1 - k) + t * k, 0, 255)
    return f
def amoras(a): return ndi.binary_dilation((a[..., 2] > a[..., 0] + 34) & (a[..., 0] > a[..., 1] + 4) & caixa(380, 255, 860, 325), iterations=3)
COL = {}
def colmeia(q, x, y):  # a colmeia em cima do tronco, desenhada no pixel da arte
    L = ['....ooooo....', '...ohlmmdo...', '..ohlmmmddo..', '..obbbbbbbo..', '.ohlmmmmmddo.', '.ohlmmmmmddo.', '.obbbbbbbbbo.', 'ohlmmmommmddo', 'ohlmmoooomddo', 'obbbboooobbbo', '.ooooooooooo.']
    C = {'o': '#33244a', 'h': '#ffe6a0', 'l': '#f2bd62', 'm': '#dc9a48', 'd': '#a96a3c', 'b': '#96583a'}
    for j, r in enumerate(L):
        for i, ch in enumerate(r):
            if ch in C: q[y + j, x + i] = hx(C[ch])
@sala
def placa():
    f, g = 'r26/trilha-placa_72.png', 'r26/trilha-placa_71.png'; a = load(f)
    velha = suja(a, sam(f, [(480, 160), (482, 220), (510, 160)], box=(456, 140, 534, 254)), 2) & caixa(450, 138, 540, 256); velha &= ~caixa(300, 205, 462, 256); tira(a, ndi.binary_dilation(velha, iterations=3), 110)
    nova = sam(g, [(500, 170), (462, 200), (483, 225)], box=(436, 152, 538, 252), clip=(434, 150, 540, 252)); nova = suja(load(g), nova) & caixa(434, 150, 540, 252); cola(a, g, nova, 0, 0)
    d = arvore(f, [(890, 300), (888, 360)], (846, 268, 932, 398)); trilha(a, d | caixa(182, 300, 226, 330)); grava('placa', a, [(d, 198, '', 0)], tom=T, coisas=[('sign', 240, 125), ('mushroom', 126, 96), ('stump', 122, 202)])
@sala
def tronco():
    f = 'r26/trilha-tronco_72.png'; a = load(f); d = arvore(f, [(840, 300), (842, 370)], (806, 278, 876, 400)); t = suja(a, sam(f, [(400, 260), (300, 190), (500, 340), (548, 370), (470, 320)], box=(190, 120, 572, 384)), 2); mato = (a[..., 1] > a[..., 0] + 3) & caixa(0, 262, 640, 319); trilha(a, d | t | ndi.binary_dilation(mato) | caixa(64, 298, 118, 345)); grava('tronco', a, [(d, 200, '', 0)], tom=T, coisas=[('stump', 326, 186), ('mushroom', 367, 121), ('mushroom', 398, 119)])
@sala
def riacho():
    f = 'r26/trilha-riacho_72.png'; a = load(f); laje = caixa(456, 272, 556, 312) & ~((a[..., 2] > a[..., 0] + 60) & (a[..., 2] > 150)); laje = ndi.binary_dilation(ndi.binary_closing(laje & caixa(462, 278, 554, 308), iterations=3), iterations=2) & caixa(460, 276, 555, 310)
    ys, xs = np.nonzero(laje); a[ys, xs] = a[ys + 42, np.clip(xs - 4, 462, 540)]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; ag = (b > r + 55) & (b > 120) & caixa(400, 112, 580, H) & ((yy > 170) | (np.abs(xx - 462) < 38)); ag = ndi.binary_fill_holes(maior(ndi.binary_closing(ag, iterations=2)))
    for x in (472, 509, 545):  # três pedras de pisar, lisas, com o tampo claro e a espuma em volta
        y = 292; e = lambda rx, ry, dy=0: lo((((xx - x) / rx) ** 2 + ((yy - y - dy) / ry) ** 2 < 1)[::2, ::2])
        put(a, e(17, 10, 4), '#8fb4e0'); put(a, e(15, 9, 2), '#1c2450'); put(a, e(13, 7, 1), '#4a4e72'); put(a, e(13, 6, -1), '#75799a'); put(a, lo((((xx - x + 3) / 8) ** 2 + ((yy - y + 3) / 3) ** 2 < 1)[::2, ::2]), '#9498b2'); ag &= ~e(17, 10, 4)
    d = arvore(f, [(50, 310), (52, 370)], (4, 276, 96, 386)); grava('riacho', a, [(d, 192, '', 0)], mexe=[(ag, 'calm', 2, {})], tom=T, coisas=[('mushroom', 72, 118), ('pond', 288, 150)])
@sala
def grota():
    f = 'r64/trilha-grota_83.png'; a = load(f); b = a.copy()
    m = suja(a, sam(f, [(360, 285), (340, 270), (385, 300)], box=(316, 246, 410, 326)), 2); m = ndi.binary_dilation(m, iterations=3) & caixa(312, 240, 412, 332); ys, xs = np.nonzero(m); a[ys, xs] = b[ys, np.where(xs < 364, xs - 62, xs - 268)]
    vao = (lum(a) < 40) & caixa(420, 150, 560, H); vao = maior(ndi.binary_opening(vao, iterations=2)); prof = yy - 156 + 10 * noise(16, 8, 4)
    nevoa = caixa(436, 136, 492, 158) & (lum(a) > 90); z = nevoa & (yy + 6 * noise(14, 8, 9) > 146); a[z] = a[z] * .78 + hx('#4a5490') * .22
    for lim, k in ((60, .16), (44, .3), (30, .46), (15, .64)): z = vao & (prof < lim); a[z] = b[z] * (1 - k) + hx('#7d8ec0') * k
    e = arvore(f, [(208, 310), (212, 370)], (166, 278, 250, 400)); d = arvore(f, [(740, 310), (738, 380)], (698, 286, 782, 404), neg=[(712, 375)]); grava('grota', a, [(e, 197, '', 0), (d, 196, '', 0)], tom=T, coisas=[('mushroom', 86, 119), ('mushroom', 130, 120), ('bush', 435, 121)])
@sala
def amoreira():
    f = 'r26/trilha-amoreira_71.png'; a = load(f); pe = suja(a, sam(f, [(745, 240), (745, 100), (690, 262), (800, 262)], box=(620, 10, 870, 290)), 1); trilha(a, amoras(a) | pe); grava('amoreira', a, tom=perto(.8), coisas=[('bush', 140, 119), ('berrybush', 236, 130), ('tree', 372, 132)])
@sala
def toca():
    f = 'r61/trilha-toca_83.png'; a = load(f); faixa = caixa(0, 266, W, 314) & (a[..., 0] > a[..., 2] - 12); alvo = np.median(a[faixa & (xx > 620) & (xx < 860)], 0)
    med = np.stack([np.median(np.where(faixa[266:314, max(0, x - 24):x + 24, None], a[266:314, max(0, x - 24):x + 24], np.nan).reshape(-1, 3)[faixa[266:314, max(0, x - 24):x + 24].ravel()], 0) if faixa[266:314, max(0, x - 24):x + 24].sum() > 200 else alvo for x in range(W)]); med = ndi.gaussian_filter1d(med, 12, axis=0)
    dif = (alvo - med)[None]; k = (faixa & (xx < 500))[..., None]; a = np.where(k, a + dif * np.clip((500 - xx) / 40, 0, 1)[..., None], a)
    arv = suja(a, sam(f, [(400, 180), (340, 240), (440, 240)], box=(255, 60, 492, 268))); toda = suja(a, sam(f, [(500, 200), (530, 250), (540, 330), (445, 225)], neg=[(560, 320), (500, 330)], box=(410, 150, 562, 360)), 1); mato = (a[..., 1] > a[..., 0] + 3) & caixa(440, 262, 640, 319); trilha(a, arv | toda | ndi.binary_dilation(mato) | arvore(f, [(180, 310), (180, 370)], (140, 280, 220, 402)) | arvore(f, [(886, 300)], (846, 270, 930, 330)))
    raiz = sam(f, [(500, 200), (530, 250), (540, 330)], neg=[(400, 200), (560, 320), (500, 330)], box=(452, 150, 562, 360)); raiz = suja(a, raiz) & (xx >= 470); d = arvore(f, [(180, 310), (180, 370)], (140, 280, 220, 402)); c = arvore(f, [(886, 300)], (846, 270, 930, 330))
    grava('toca', a, [(raiz, 178, '', 0), (d, 200, '', 0)], tom=perto(.5), coisas=[('mushroom', 409, 118), ('fern', 246, 178), ('tree', 201, 128)])
@sala
def clareira():
    f = 'r26/trilha-clareira_72.png'; a = load(f); d = arvore(f, [(672, 320), (676, 380)], (632, 290, 710, 400)); e = arvore(f, [(870, 330), (870, 380)], (826, 290, 920, 408)); grava('clareira', a, [(d, 199, '', 0), (e, 203, '', 0)], tom=T, luzes=[[231, 131], [193, 128], [270, 128]], coisas=[('mushroom', 152, 108), ('mushroom', 353, 112), ('mushroom', 378, 109), ('flower', 172, 134), ('flower', 300, 128)])
@sala
def oco():
    f = 'r26/trilha-oco_72.png'; a = load(f); tora = suja(a, sam(f, [(480, 250), (600, 260), (500, 220), (330, 270), (360, 270)], box=(320, 184, 642, 326))); boca = ((xx - 361) / 40) ** 2 + ((yy - 268) / 58) ** 2 < 1; tora &= ~(boca | (xx < 361)); tora = ndi.binary_opening(tora, iterations=1)
    e = arvore(f, [(56, 320), (62, 370)], (20, 290, 100, 398)); velha = caixa(494, 184, 534, 230); toda = suja(a, sam(f, [(480, 250), (600, 260), (500, 220), (330, 270), (360, 270)], box=(320, 184, 642, 326))) | (boca & caixa(318, 200, 420, 330)); trilha(a, toda | e | caixa(214, 296, 268, 345) | caixa(792, 296, 844, 345)); topo = caixa(488, 186, 536, 218); ys, xs = np.nonzero(topo); a[ys, xs] = a[ys, np.where(xs < 512, xs - 52, xs + 56)]
    grava('oco', a, [(tora, 161, 'oco', 0), (e, 198, '', 0)], tom=T, luzes=[], retoque=lambda q: colmeia(q, 250, 96), coisas=[('stump', 123, 201), ('mushroom', 409, 118), ('mushroom', 409, 171)])
if __name__ == '__main__':
    for k in sys.argv[1:] or [k for k in SALAS if TIPO[k] == 'trilha']: SALAS[k]()
