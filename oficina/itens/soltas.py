"""as peças soltas (docs/cenas/itens/pecas.png): o ovo, o ovinho, o armário e a redoma da chocadeira e a máquina, cada uma da medida que a página usa.
Na escolha: [arquivo, {"alto": N} ou {"largo": N}, e "vidro": true na redoma]."""
import sys; sys.path.insert(0, 'itens')
from icone import *
TOM = np.array([[20, 70, 20], [40, 130, 40], [70, 190, 70], [130, 226, 130], [220, 250, 220]])
def apara(im): ys, xs = np.nonzero(im[..., 3]); return im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def peca(f, alto=None, largo=None, cores=40, pedra=False, buraco=70, cheio=.42, vidro=False, tira=None, sombra=False):
    if vidro: return redoma(f, alto, largo)
    a = np.asarray(Image.open(f).convert('RGB')).copy(); m = mascara(a, buraco)
    for x0, y0, x1, y1 in tira or (): m[y0:y1, x0:x1] = False
    if sombra: m = ndi.binary_opening(sem_sombra(a, m), OITO) & m
    ys, xs = np.nonzero(m); k = (np.ptp(ys) + 1) / alto if alto else (np.ptp(xs) + 1) / largo
    cor, al, g = reduz(a, m, 0, 0, k=k, cheio=cheio); c, beira = linha(cor, al); g &= pedra
    im = np.dstack([c.clip(0, 255).round().astype('uint8'), (al * 255).astype('uint8')]); paleta([im], cores, 6)
    dentro = g & ~beira
    if dentro.any():
        l = (im[..., :3].astype(float) @ LUZ)[dentro]; lo, hi = np.percentile(l, 4), np.percentile(l, 97); t = np.clip((l - lo) / max(1, hi - lo), 0, 1); im[dentro, :3] = TOM[np.digitize(t, [.16, .42, .7, .9])]
    return apara(im)
def redoma(f, alto=None, largo=None):
    """o vidro: a linha e os reflexos ficam claros e meio transparentes, o miolo só um véu, e o ouro (o pegador e o aro) fica opaco"""
    a = np.asarray(Image.open(f).convert('RGB')).copy(); H0, W0 = a.shape[:2]; b = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)]); fundo = np.median(b, 0)
    dif = np.abs(a.astype(float) - fundo).max(-1); m = ndi.binary_fill_holes(ndi.binary_closing(dif > 26, OITO, iterations=3)); lab, n = ndi.label(m); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; m = lab == t.argmax()
    ys, xs = np.nonzero(m); k = (np.ptp(ys) + 1) / alto if alto else (np.ptp(xs) + 1) / largo; W, H = int(np.ceil((np.ptp(xs) + 1) / k)), int(np.ceil((np.ptp(ys) + 1) / k)); cx = (xs.min() + xs.max() + 1) / 2; x0 = cx - W * k / 2; y0 = ys.max() + 1 - H * k
    def corta(img, modo): q = Image.new(modo, (round(W * k), round(H * k)), tuple(int(v) for v in fundo) if modo == 'RGB' else 0); q.paste(Image.fromarray(img), (-round(x0), -round(y0))); return q
    cor = encolhe(corta(a, 'RGB'), W, H).astype(float); cob = np.asarray(corta((m * 255).astype('uint8'), 'L').resize((W, H), Image.BOX)) / 255; al = cob > .45
    h, s, v = hsv(np.dstack([cor.clip(0, 255).astype('uint8'), (al * 255).astype('uint8')])); h = h * 360 if h.max() <= 1.01 else h
    ouro = al & (h > 14) & (h < 66) & (s > .3) & (v > .25); L = cor @ LUZ; lb = fundo @ LUZ; brilho = np.clip((L - lb) / max(1, np.percentile(L[al], 99) - lb), 0, 1)
    im = np.zeros((H, W, 4), 'uint8'); niveis = np.digitize(brilho, [.14, .34, .58, .8]); tinta = np.array([[196, 226, 246], [196, 226, 246], [214, 238, 250], [234, 248, 255], [255, 255, 255]]); alfa = np.array([26, 70, 130, 196, 240])
    im[al, :3] = tinta[niveis[al]]; im[al, 3] = alfa[niveis[al]]; im[ouro, :3] = cor[ouro].clip(0, 255); im[ouro, 3] = 255
    p = np.pad(al, 1); beira = al & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]); im[beira & ~ouro, 3] = np.maximum(im[beira & ~ouro, 3], 150)
    g = np.zeros((H, W, 4), 'uint8'); g[ouro] = im[ouro]; paleta([g], 10, 6); im[ouro, :3] = g[ouro, :3]; return im
def junta(d, largura=256):
    """as peças numa folha, em fileiras: a folha e o retângulo de cada uma"""
    x = y = alto = 0; r = {}; ordem = sorted(d, key=lambda k: -d[k].shape[0])
    for k in ordem:
        h, w = d[k].shape[:2]
        if x + w > largura: x, y, alto = 0, y + alto + 1, 0
        r[k] = [x, y, w, h]; x += w + 1; alto = max(alto, h)
    t = np.zeros((y + alto, max(q[0] + q[2] for q in r.values()), 4), 'uint8')
    for k, (x, y, w, h) in r.items(): t[y:y + h, x:x + w] = d[k]
    return t, {k: r[k] for k in d}
