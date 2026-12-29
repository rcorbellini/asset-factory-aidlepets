"""as peças soltas das salas: o barquinho (de dia e de noite), o costado, a ilha no horizonte e a carta-escudo do guardião"""
from salas_final import *
from salas_ruinas import poligono
P = lambda pts: lo(poligono(pts)); meio = lambda m: m[1::2, 1::2]
def baixa(f): return np.array(reduz(Image.open(f).convert('RGB'), 480, 216, 170, 70)).astype(float)
PEC = {}
def peca(nome, img, m, ax, ay):  # aparada; o ponto de apoio em pixels da própria peça
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    PEC[nome] = (Image.fromarray(np.dstack([np.clip(img, 0, 255), m * 255.]).astype('uint8')[y0:y1, x0:x1]), int(ax - x0), int(ay - y0))
# o barco
g = load('r69/barco_82.png'); q = baixa('r69/barco_82.png'); r, gg, b = g[..., 0], g[..., 1], g[..., 2]
fundo = (gg > r + 36) & (gg > 84); corpo = ~fundo & caixa(388, 92, 574, 272); espuma = (lum(g) > 150) & caixa(356, 250, 592, 292); casco = P([(392, 206), (398, 210), (430, 222), (480, 226), (530, 221), (560, 211), (570, 208), (570, 238), (544, 258), (520, 268), (440, 268), (418, 258), (392, 238)]) & corpo & ~(espuma & (yy > 252))
alto = corpo & (yy < 224) & (xx > 428) & (xx < 520) & ~(casco & ((xx < 430) | (xx > 452)))
banda = 235.5 - 5.5 * (np.abs(xx - 480) / 74) ** 2; frente = casco & ((yy > banda) | (xx < 405) | (xx > 555))
SOBE = 32; cv = np.zeros((216, 480, 3)); m = np.zeros((216, 480), bool); A, C, E = meio(alto), meio(casco), meio(espuma & ~casco)
topo = A & (np.mgrid[0:216, 0:480][0] < 106); ys, xs = np.nonzero(topo); cv[ys - SOBE, xs] = q[ys, xs]; m[ys - SOBE, xs] = True
for y in range(105 - SOBE, 113): cv[y, 215:225] = q[109, 215:225]; m[y, 215:225] = A[109, 215:225]; m[y, 225:227] = False
for z in (E, C): cv[z] = q[z]; m |= z
cost = meio(frente); CX, LA = 241, 133
lant = P([(868, 183), (882, 195), (878, 199), (877, 212), (873, 220), (862, 220), (859, 211), (857, 199), (856, 195)]) & ~((gg > r + 8) & (r < 200)); lant = meio(ndi.binary_closing(lant, iterations=2)); ly, lx = np.nonzero(lant); dx = 241 - 405
def noitada(img, luz=None, k=(.44, .47, .76)):
    o = img * np.array(k) + np.array([4, 5, 22])
    if luz: yy2, xx2 = np.mgrid[0:216, 0:480]; d = np.hypot(xx2 - luz[0], (yy2 - luz[1]) * 1.1); f = np.clip(1 - d / 46, 0, 1)[..., None] ** 1.3; o = o * (1 - f) + (img * np.array([1.08, .92, .66]) + np.array([22, 10, 0])) * f
    return o
peca('barco', cv, m, CX, LA); peca('costado', q, cost, CX, LA)
Lx, Ly = CX + 30, 100; n = noitada(cv, (Lx, Ly)); mn = m.copy(); yy0 = ly.max(); sub = 113 - yy0 - 2
for y, x in zip(ly, lx): n[y + sub, x + dx] = q[y, x]; mn[y + sub, x + dx] = True
peca('barco-luz', n, mn, CX, LA); peca('costado-luz', noitada(q, (Lx, Ly)), cost, CX, LA)
# a ilha no horizonte
f = 'r69/ilhas_82.png'; g = load(f); q = baixa(f); ceu = q[2:20].reshape(-1, 3).mean(0); l = lum(g); r, gg, b = g[..., 0], g[..., 1], g[..., 2]
for i, (x0, x1, k, y1) in enumerate(((76, 152, .34, 56), (226, 380, .2, 60), (430, 660, .08, 64), (690, 945, 0, 68)), 1):
    mata = (l < 176) & (gg <= 205) & caixa(x0, 0, x1, 50) & ((gg > b - 60) | (l < 90)); areia = (r > gg) & (gg > b + 12) & (r > 190) & caixa(x0, 44, x1, y1); raso = (gg > 185) & (gg > r + 14) & caixa(x0, 47, x1, y1)
    z = ndi.binary_closing(mata | areia | raso, iterations=2) & caixa(x0, 0, x1, y1); lab, n_ = ndi.label(z, np.ones((3, 3))); c = np.bincount(lab.ravel()); c[0] = 0; z = np.isin(lab, np.nonzero(c > 60)[0]); z = meio(ndi.binary_fill_holes(z)); im = q * (1 - k) + ceu * k
    peca(f'ilha-{i}', im, z, (x0 + x1) // 4, 24); peca(f'ilha-{i}-noite', im * np.array([.24, .27, .44]) + np.array([12, 12, 34]), z, (x0 + x1) // 4, 24)
# a carta-escudo do guardião: em pé e deitada na frente do pedestal
q = baixa('r67/ruinas-guardiao_81.png'); z = meio(caixa(454, 144, 509, 217)); peca('carta', q, z, 241, 108)
face = Image.fromarray(np.clip(q[74:106, 229:252], 0, 255).astype('uint8')); d = np.zeros((216, 480, 3)); dm = np.zeros((216, 480), bool); base = np.array(face.resize((40, 15), 0)).astype(float); esc = hx('#241f4c')
for j in range(15):
    w = 30 + round(j * 8 / 14); x = 240 - w // 2; lin = base[j, np.linspace(0, 39, w).astype(int)]; d[100 + j, x:x + w] = lin * 1.04; dm[100 + j, x:x + w] = True
gros = np.roll(dm, 3, 0) & ~dm; d[gros] = hx('#7d6c93'); dm |= gros; borda = ndi.binary_dilation(dm, np.ones((3, 3))) & ~dm; d[borda] = esc; dm |= borda; peca('carta-deitada', d, dm, 240, 119)
x = 0; alt = max(p[0].height for p in PEC.values()); larg = sum(p[0].width + 2 for p in PEC.values()); folha = Image.new('RGBA', (larg, alt)); rec = {}
for k, (im, ax, ay) in PEC.items(): folha.paste(im, (x, 0)); rec[k] = [x, 0, im.width, im.height, ax, ay]; x += im.width + 2
folha.save(D + 'pecas.png', optimize=True); open(D + 'pecas.json', 'w').write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in rec.items()) + '\n}\n'); print(folha.size, list(rec))
fundo = Image.new('RGBA', folha.size, (60, 130, 140, 255)); fundo.alpha_composite(folha); fundo.convert('RGB').resize((folha.width * 2, folha.height * 2), 0).save(S + 'pecas.png')
