"""salas7.py: as plantas da Ilha sobre as praias de r63: sem as pegadas em arco, com a areia pisada na linha em que ele anda"""
from salas6 import *
import salas6; O7 = 'planta/salas7/'; os.makedirs(O7, exist_ok=True)
def save7(n, a): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(O7 + n + '.png'); print(n, flush=True)
def limpa(f, y0=196):  # tira as pegadas: o risco lilás fino some na mediana da areia em volta
    a = load(f); s = a[::2, ::2]; med = np.stack([ndi.median_filter(s[..., i], size=(21, 31)) for i in range(3)], -1)
    d = np.abs(s - med).sum(-1); sand = (s[..., 0] > 150) | (med[..., 0] > 190); thin = (d > 26) & (med[..., 0] > 195) & (med[..., 0] > med[..., 2]) & (yy[::2, ::2] > y0)
    lab, n = ndi.label(ndi.binary_closing(thin, iterations=2), np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=n + 1); bx = ndi.find_objects(lab)
    ok = np.zeros(n + 1, bool); far = ndi.distance_transform_edt(lab > 0)
    for i, b in enumerate(bx, 1): ok[i] = b is not None and far[b][lab[b] == i].max() < 4.6
    m = ndi.binary_dilation(ok[lab], iterations=1) & (med[..., 0] > 195); s = s.copy(); s[m] = med[m]; return np.repeat(np.repeat(s, 2, 0), 2, 1)
def pisada(a, seed, x0=0, x1=W, tom='#b5a1bd'):  # a trilha: a areia um tom mais funda e as pegadas em duas linhas, na altura do pé dele
    sand = (a[..., 0] > 195) & (a[..., 0] > a[..., 2] + 14); e = 24 + 5 * ragged(40, 40, seed); b = sand & (np.abs(yy - 292) < e) & (xx >= x0) & (xx < x1); a[b] = a[b] * np.array([.955, .945, .95])
    r = np.random.default_rng(seed); x = x0 + 14; k = 0
    while x < x1 - 14:
        u, v = x, 292 + (-7 if k % 2 else 6) + 4 * np.sin(x / 85 + seed); m = b & (((xx - u) / 6.5) ** 2 + ((yy - v) / 2.6) ** 2 < 1); m = lo(m[::2, ::2]); a[m] = a[m] * .45 + hx(tom) * .55
        x += r.integers(17, 24) + (60 if r.random() < .07 else 0); k += 1
def cor(f, box, chao, thr=60, least=60):  # recorta de uma pintura o que não é areia dentro da caixa
    s = load(f); x0, y0, x1, y1 = box; d = np.min([np.abs(s - hx(c)).sum(-1) for c in chao], 0); m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = d[y0:y1, x0:x1] > thr
    m = ndi.binary_fill_holes(ndi.binary_closing(m, iterations=1)); lab, n = ndi.label(m, np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=n + 1); c[0] = 0; return c[lab] >= least
S7 = lambda k, s: f'r60/ilha-{k}_{s}.png'
def pega(a, f, pts, box, neg=(), dx=0, dy=0, sh=None, pick=None):
    m = sam(f, pts, neg, box, pick, clip=(max(0, box[0] - 6), max(0, box[1] - 6), min(W, box[2] + 6), min(H, box[3] + 6)))
    if sh: shadow(a, *sh, k=.42)
    cola(a, f, m, dx, dy); return m
if __name__ == '__main__':
    only = sys.argv[1:]; vai = lambda k: not only or k in only
    if vai('coqueiral'):
        a = limpa('r63/selva_92.png'); pisada(a, 1); f = S7('coqueiral', 81); shadow(a, 540, 374, 80, 13)
        m = sam(f, [(465, 210), (400, 215), (525, 340), (520, 260), (450, 150), (540, 200)], neg=[(400, 60), (560, 60)], box=(370, 128, 596, 382), clip=(366, 130, 596, 380)); cola(a, f, m)
        for x, y in ((424, 328), (464, 344), (444, 316)): q = ((xx - x) / 9) ** 2 + ((yy - y) / 8) ** 2 < 1; put(a, q, '#3a2a44'); put(a, ((xx - x) / 7) ** 2 + ((yy - y) / 6) ** 2 < 1, '#7a4a3a'); put(a, ((xx - x + 2) / 3) ** 2 + ((yy - y + 2) / 2) ** 2 < 1, '#b0785a')
        save7('ilha-coqueiral', a)
    if vai('caranguejos'):
        a = limpa('r63/enseada_92.png'); pisada(a, 2); f = S7('caranguejos', 81)
        for b, foot in (((352, 176, 430, 246), (392, 240)), ((500, 142, 624, 248), (566, 244)), ((464, 194, 510, 238), (488, 234)), ((386, 316, 470, 378), (430, 372)), ((532, 294, 632, 380), (584, 376))): pega(a, f, [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), ((b[0] + b[2]) / 2, b[3] - 16)], b, sh=(foot[0] + 8, foot[1] - 2, (b[2] - b[0]) * .55, 9))
        put(a, ((xx - 524) / 30) ** 2 + ((yy - 252) / 8) ** 2 < 1, '#c9ae9a'); put(a, ((xx - 524) / 20) ** 2 + ((yy - 242) / 12) ** 2 < 1, '#1d1a35')
        save7('ilha-caranguejos', a)
    if vai('gruta'):  # o rochedo com a boca da gruta: as pedras da enseada, juntas, e a poça da maré na trilha
        a = limpa('r63/enseada_92.png'); pisada(a, 3); src = load('r63/enseada_92.png')[0:196, 0:470]; t = np.zeros_like(a); q = np.array(Image.fromarray(src.astype('uint8')).resize((690, 262), Image.LANCZOS)).astype(float); t[0:262, 0:690] = q
        pedra = (t.sum(-1) > 0) & ((t[..., 0] < 150) | (t[..., 1] > t[..., 0])) & (xx < 690) & (yy < 262); pedra = ndi.binary_fill_holes(ndi.binary_closing(pedra, iterations=2)); lab, n = ndi.label(pedra); c = np.bincount(lab.ravel()); c[0] = 0; pedra = lab == c.argmax()
        shadow(a, 380, 256, 330, 12, .42); a[pedra] = t[pedra]
        bloco = np.zeros_like(pedra); bloco[20:214, 128:372] = pedra[20:214, 128:372]; bloco &= ((xx - 250) / 128) ** 2 + ((yy - 128) / 96) ** 2 < 1 + .12 * noise(16, 16, 31); ys, xs = np.nonzero(bloco); shadow(a, 520, 254, 150, 12, .42); a[ys + 44, xs + 232] = t[ys, xs]; b2 = np.zeros_like(pedra); b2[ys + 44, xs + 232] = True; put(a, b2 & ~ndi.binary_erosion(b2, iterations=3), '#1c1f45')
        boca = (((xx - 482) / 48) ** 2 + ((yy - 208) / 58) ** 2 < 1 + .1 * noise(10, 10, 6)) & (yy < 250) | ((np.abs(xx - 482) < 47) & (yy > 208) & (yy < 250)); aro = ndi.binary_dilation(boca, iterations=14) & (yy < 252) & (ragged(12, 10, 8) > -.9)
        put(a, aro, '#5d5b86'); put(a, aro & (xx < 470) & (yy < 190), '#8a87ad'); put(a, aro & (noise(14, 8, 9) > .7), '#7e8f5f'); put(a, ndi.binary_dilation(boca, iterations=3), '#1c1f45'); put(a, boca, '#12122e'); put(a, boca & (yy > 228) & (np.abs(xx - 482) < 36), '#232a50')
        poca = ((xx - 482) / 92) ** 2 + ((yy - 292) / 32) ** 2 < 1 + .12 * noise(12, 12, 5); put(a, ndi.binary_dilation(poca, iterations=6), '#c2a99f'); put(a, poca, '#4fb9c4'); put(a, ((xx - 470) / 66) ** 2 + ((yy - 288) / 19) ** 2 < 1, '#74d3d2'); put(a, poca & ~ndi.binary_erosion(poca, iterations=3), '#dff0ee')
        for x in (450, 514): put(a, ((xx - x) / 22) ** 2 + ((yy - 292) / 11) ** 2 < 1, '#1f2a50'); put(a, ((xx - x) / 20) ** 2 + ((yy - 289) / 9) ** 2 < 1, '#7f7ea6'); put(a, ((xx - x + 3) / 13) ** 2 + ((yy - 287) / 5) ** 2 < 1, '#a9a6c6')
        save7('ilha-gruta', a)
    if vai('fogueira'):
        a = limpa('r63/tarde_92.png'); pisada(a, 4, tom='#a184b4'); f = S7('fogueira', 81); shadow(a, 506, 256, 52, 8); pega(a, f, [(500, 236), (470, 250), (530, 250), (500, 215)], (456, 188, 544, 266)); shadow(a, 400, 254, 50, 7); pega(a, f, [(390, 240)], (344, 220, 436, 260)); save7('ilha-fogueira', a)
    if vai('conchas'):
        a = limpa('r63/lagoa_91.png'); pisada(a, 5); f = S7('conchas', 82); shadow(a, 546, 256, 52, 8); pega(a, f, [(538, 230), (500, 235), (576, 235)], (482, 192, 592, 262)); m = cor(f, (424, 258, 700, 304), ['#eadccc', '#e2d1bf', '#d8c4b4', '#d5c0ab', '#dccab6', '#f3ead6', '#e9dcc4'], 90, 40); cola(a, f, m); save7('ilha-conchas', a)
    if vai('cristal'):
        a = limpa('r63/naufragio_91.png'); pisada(a, 6); f = S7('cristal', 81); shadow(a, 492, 250, 50, 8); pega(a, f, [(484, 232), (484, 200), (460, 210), (508, 210)], (434, 174, 532, 256)); save7('ilha-cristal', a)
    if vai('ninho'):
        a = limpa('r63/selva_91.png', 230); pisada(a, 7); b = load('planta/salas5/ilha-ninho.png'); f = 'planta/salas5/ilha-ninho.png'; shadow(a, 508, 262, 58, 9); m = cor(f, (430, 180, 562, 274), ['#eadccc', '#e2d1bf', '#d8c4b4', '#cdb8b2'], 130, 400); m &= ~((b[..., 0] > 165) & (np.abs(xx - 496) > 52)); cola(a, f, m); save7('ilha-ninho', a)
    if vai('chegada'):
        a = limpa(S7('chegada', 82)); v = a.copy(); alto = yy < 104; d = np.stack([ndi.gaussian_filter1d(a[:, 412:470, i].mean(1) - a[:, 350:408, i].mean(1), 6) for i in range(3)], -1)
        k = np.clip((xx - 60) / 340, 0, 1) * (xx < 410) * alto; a += d[:, None] * k[..., None] * np.clip((104 - yy) / 40, 0, 1)[..., None]
        sel = load('r63/selva_91.png'); f = (sel[..., 0] < 178) | (sel[..., 1] > sel[..., 0] + 4); f &= (yy < 236) & (xx > 160 + 34 * noise(40, 22, 15) + 12 * noise(9, 7, 16)) & (xx < 720); f = ndi.binary_fill_holes(ndi.binary_opening(f, iterations=1)); f &= ~((yy > 196) & (sel[..., 2] > sel[..., 1]) & (sel[..., 0] > 120))
        areia = (xx > 372 + 30 * np.sin(yy / 40)) & (yy > 60) & (yy < 250); put(a, areia, '#e6d7bd'); ys, xs = np.nonzero(f); u = xs + 262; g = u < W; a[ys[g], u[g]] = sel[ys[g], xs[g]]; put(a, (xx > 420) & (yy > 196) & (yy < 222 + 6 * noise(20, 8, 12)) & areia & ~np.roll(f, 262, 1), '#b7a3c4', .75)
        canto2 = load('r63/selva_92.png'); m = (xx > 736) & (yy > 304) & ((canto2[..., 0] < 190) & ~((canto2[..., 0] > 165) & (canto2[..., 2] > 150))); m = ndi.binary_fill_holes(m); mato = ndi.binary_dilation((xx > 740) & (yy > 316) & (a[..., 0] < 170), iterations=8); a[mato] = hx('#eee3d0'); a[m] = canto2[m]
        pisada(a, 9, x0=310); save7('ilha-chegada', a)
    if vai('rochedo'):
        a = load(S7('mar', 81)); r1 = poly((502, 60), (520, 34), (546, 28), (566, 44), (578, 74), (594, 104), (604, 150), (622, 176), (624, 206), (598, 214), (520, 216), (490, 206), (480, 176), (488, 132), (494, 92)); r2 = poly((606, 210), (612, 184), (630, 172), (650, 184), (660, 208), (640, 216)); r3 = poly((462, 212), (468, 190), (482, 180), (496, 196), (500, 214))
        esp = ((xx - 556) / 128) ** 2 + ((yy - 212) / 19) ** 2; put(a, esp < 1 + .3 * noise(14, 8, 9), '#7fc4cf'); put(a, (esp < .8 + .3 * noise(10, 6, 10)), '#e6ecf6')
        for m, k in ((r1, 0), (r2, 1), (r3, 2)):
            put(a, m, '#6d6a92'); lx = xx - xx[m].mean(); put(a, m & (lx < -2 + .25 * (yy - 120) * (k == 0) + 8 * noise(14, 20, 21 + k)), '#8f8bb0'); put(a, m & (lx > 22 + 10 * noise(12, 22, 23 + k)) , '#4b4a74'); put(a, m & (noise(18, 9, 25 + k) > .8), '#a5a1c2'); put(a, m & (yy > 196), '#3d3f68'); put(a, m & ~ndi.binary_erosion(m, iterations=3), '#1c1f45')
        put(a, r1 & (yy < 74 + 10 * noise(12, 8, 27)), '#6f8f56'); put(a, r1 & (np.abs(xx - 530 - 5 * np.sin(yy / 9)) < 5) & (yy > 70) & (yy < 128), '#e4e4ee'); put(a, r1 & ~ndi.binary_erosion(r1, iterations=3), '#1c1f45')
        nin = ((xx - 542) / 30) ** 2 + ((yy - 32) / 11) ** 2 < 1; put(a, nin, '#3a2a3a'); put(a, ((xx - 542) / 27) ** 2 + ((yy - 30) / 8) ** 2 < 1, '#9a6e4a'); put(a, ((xx - 542) / 18) ** 2 + ((yy - 27) / 4) ** 2 < 1, '#4a3440'); save7('ilha-rochedo', a)
    ks = ['coqueiral', 'caranguejos', 'gruta', 'fogueira', 'conchas', 'cristal', 'ninho', 'chegada', 'rochedo']; q = Image.new('RGB', (2 * 964, 5 * 436))
    for i, k in enumerate(ks):
        if os.path.exists(O7 + f'ilha-{k}.png'): q.paste(Image.open(O7 + f'ilha-{k}.png'), (i % 2 * 964, i // 2 * 436))
    q.resize((1446, 1635), Image.LANCZOS).save('/tmp/claude-1000/s/905935378736/scratchpad/planta7.png')
