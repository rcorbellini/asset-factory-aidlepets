"""as peças das armas em uso: docs/cenas/magias/armas.png, em prateleiras, com o canto de cada quadro a partir da âncora (o meio, ou o pé).
além do que o `habilidades.py` faz: `giro` roda a pintura vista de cima e só depois a achata (o vento girando em volta dele), `angulos`
inclina a pintura inteira antes de reduzir (o bafo no rumo do alvo) e `soltas` corta cada pedaço separado (os espinhos)."""
import sys; sys.path.insert(0, 'magia')
src = open('magia/habilidades.py').read().split("E = json.load"); exec(src[0])
def recorte(a, m, folga=8):
    ys, xs = np.nonzero(m); y0, y1, x0, x1 = max(0, ys.min() - folga), min(a.shape[0], ys.max() + 1 + folga), max(0, xs.min() - folga), min(a.shape[1], xs.max() + 1 + folga); dd = ndi.distance_transform_edt(~m, return_indices=True)[1]; return a[dd[0], dd[1]].astype('uint8')[y0:y1, x0:x1], m[y0:y1, x0:x1]
def gira(c, m, graus, centro):
    """roda em volta do centro (em pixels do recorte), sem perder pedaço: a cor pelo vizinho, a borda pela cobertura"""
    h, w = m.shape; R = int(np.ceil(np.hypot(max(centro[0], w - centro[0]), max(centro[1], h - centro[1])))) + 4; g = np.zeros((2 * R, 2 * R, 3), 'uint8'); mm = np.zeros((2 * R, 2 * R), 'uint8'); y0, x0 = R - round(centro[1]), R - round(centro[0]); g[y0:y0 + h, x0:x0 + w] = c; mm[y0:y0 + h, x0:x0 + w] = m * 255
    return np.asarray(Image.fromarray(g).rotate(graus, Image.NEAREST)), np.asarray(Image.fromarray(mm).rotate(graus, Image.BILINEAR)) > 127, (R, R)
def reduz2(c, m, kx, ky, centro):
    """para a grade com kx e ky pixels da pintura por pixel do jogo, e a âncora no centro dado"""
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    i0, i1 = int(np.floor((x0 - centro[0]) / kx)), int(np.ceil((x1 - centro[0]) / kx)); j0, j1 = int(np.floor((y0 - centro[1]) / ky)), int(np.ceil((y1 - centro[1]) / ky)); w, h = i1 - i0, j1 - j0; X0, Y0 = centro[0] + i0 * kx, centro[1] + j0 * ky
    dd = ndi.distance_transform_edt(~m, return_indices=True)[1]; cc = c[dd[0], dd[1]]; caixa = (X0, Y0, X0 + w * kx, Y0 + h * ky); P = 40; ci = Image.fromarray(np.pad(cc, ((P, P), (P, P), (0, 0)), mode='edge')); mi = Image.fromarray(np.pad(m.astype('uint8') * 255, P)); caixa = tuple(v + P for v in caixa); g = 6
    cor = encolhe(ci.transform((w * g, h * g), Image.EXTENT, caixa, Image.NEAREST), w, h); al = np.asarray(mi.transform((w * g, h * g), Image.EXTENT, caixa, Image.NEAREST).resize((w, h), Image.BOX)) / 255 > .45
    q = np.dstack([cor, al.astype('uint8') * 255]); yy, xx = np.nonzero(al); q = q[yy.min():yy.max() + 1, xx.min():xx.max() + 1]; return q, [i0 + int(xx.min()), j0 + int(yy.min())]
def base_de_agua(q):
    """a onda não termina num corte reto: a linha do pé ondula, sem o contorno escuro, e acaba numa espuma rente ao chão"""
    q = q.copy(); h, w = q.shape[:2]
    for x in range(w):
        ys = np.nonzero(q[:, x, 3])[0]
        if not len(ys): continue
        corte = ys.max() + 1 - (2 + int(round(1.3 + 1.3 * np.sin(x * .9) + .9 * np.sin(x * .37 + 1)))); borda = min(x, w - 1 - x)
        if borda < 5: corte -= (5 - borda)
        q[max(ys.min(), corte):, x] = 0
        if corte - 1 > ys.min(): q[corte - 1, x, :3] = (190, 228, 250) if (x // 2) % 3 else (122, 184, 240)
    return q
def ajusta(q, e):
    if e.get('onda'): q = base_de_agua(q)
    if e.get('rampa'): q = tinge(q, e['rampa'])
    return q
E = json.load(open('magia/armas.json')); P = []
def bicho(e):
    """o monstrinho do jogo em miniatura, na mesma pintura: sai da folha dele, com os olhos no lugar"""
    R = json.loads((SAI.parent / 'monstros' / 'receita.json').read_text()); f = next(k for k, v in R['folhas'].items() if e['mob'] in v); im = Image.open(SAI.parent / 'monstros' / f'{f}.png').convert('RGBA'); cw, ch = R['celula']; l = R['folhas'][f].index(e['mob']); out = []; base = None
    for p in e['poses']:
        t = np.asarray(im.crop((p * cw, l * ch, (p + 1) * cw, (l + 1) * ch)).resize((cw * 4, ch * 4), Image.NEAREST)); m = t[..., 3] > 0; ys, xs = np.nonzero(m); base = base or np.ptp(xs) + 1; k = base / e['px']; out.append(quadro(t[..., :3].astype(int), m, k, k, 'pe', centro=((R['pe'][0] * 4 - xs.min()) / (np.ptp(xs) + 1), 1)))
    return out
for nome, e in E.items():
    if 'mob' in e:
        qs = [(tinge(q, e['rampa']), at) for q, at in bicho(e)]; paleta([q for q, _ in qs], 24, 6); P += [(nome, j, q, at) for j, (q, at) in enumerate(qs)]; print(nome, [q.shape[1::-1] for q, _ in qs]); continue
    a, ms = ache(e); qs = []
    if 'giro' in e:
        m = ms[e['giro']['i']]; c, mm = recorte(a, m); ys, xs = np.nonzero(mm); centro = ((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2); k = (np.ptp(xs) + 1) / e['px']
        for j in range(e['giro']['n']): cg, mg, ce = gira(c, mm, -360 / e['giro'].get('volta', 1) * j / e['giro']['n'], centro); qs.append(reduz2(cg, mg, k, k * e['giro']['chato'], ce))
    elif 'angulos' in e:
        for i in e['quadros']:
            m = ms[i]; c, mm = recorte(a, m); ys, xs = np.nonzero(mm); raiz = (xs.min(), float(np.median(ys[xs < xs.min() + 12]))); k = (np.ptp(np.nonzero(ms[e['base']])[1]) + 1) / e['px']
            for g in e['angulos']: cg, mg, ce = gira(c, mm, -g, raiz); qs.append(reduz2(cg, mg, k, k, ce))
    elif 'soltas' in e:
        m = ms[e['soltas']['i']]; lab, n = ndi.label(m, OITO); t = np.bincount(lab.ravel()); ids = [i for i in range(1, n + 1) if t[i] > e['soltas'].get('min', 400)]; cy, cx = [float(np.mean(v)) for v in np.nonzero(np.isin(lab, ids))]; k = (np.ptp(np.nonzero(m)[1]) + 1) / e['px']; ang = []
        for i in ids: ys, xs = np.nonzero(lab == i); ang.append((float(np.arctan2(ys.mean() - cy, xs.mean() - cx)), i, (float(xs.mean()), float(ys.mean()))))
        for an, i, ce in sorted(ang): c, mm = recorte(a, lab == i, 0); ys, xs = np.nonzero(lab == i); qs.append(reduz2(c, mm, k, k, (ce[0] - xs.min(), ce[1] - ys.min())))
        P.append((nome + ':rumos', 0, [round(x[0], 2) for x in sorted(ang)], None))
    else:
        base = e.get('base', 0)
        for i in e['quadros']:
            o = {**e, **(i if isinstance(i, dict) else {})}; aa, mm_ = ache(o) if isinstance(i, dict) else (a, ms); m = mm_[o['i'] if isinstance(i, dict) else i].copy()
            for x0, y0, x1, y1 in o.get('tira', []): ys, xs = np.nonzero(m); H0, W0 = np.ptp(ys) + 1, np.ptp(xs) + 1; m[round(ys.min() + y0 * H0):round(ys.min() + y1 * H0), round(xs.min() + x0 * W0):round(xs.min() + x1 * W0)] = False
            ref = m if isinstance(i, dict) else ms[base]; k = (np.ptp(np.nonzero(ref)[1]) + 1) / o['px']; q, at = quadro(aa, m, k, k * o.get('chato', 1), o.get('ancora', 'meio'), bool(o.get('vira')), o.get('centro')); qs.append((q, at))
    qs = [(ajusta(q, e), at) for q, at in qs]; paleta([q for q, _ in qs], e.get('cores', 32), 6); P += [(nome, j, q, at) for j, (q, at) in enumerate(qs)]; print(nome, [q.shape[1::-1] for q, _ in qs], flush=True)
rumos = {p[0].split(':')[0]: p[2] for p in P if p[3] is None}; P = [p for p in P if p[3] is not None]
P.sort(key=lambda p: -p[2].shape[0]); W = 512; x = y = alto = 0; R = {}; pos = []
for nome, j, q, at in P:
    h, w = q.shape[:2]
    if x + w > W: x = 0; y += alto + 1; alto = 0
    R.setdefault(nome, {})[j] = [x, y, w, h, *at]; pos.append((x, y)); x += w + 1; alto = max(alto, h)
im = Image.new('RGBA', (W, y + alto))
for (nome, j, q, at), p in zip(P, pos): q = q.copy(); q[q[..., 3] == 0] = 0; im.paste(Image.fromarray(q), p)
if '--ver' in sys.argv: f = sys.argv[sys.argv.index('--ver') + 1]; bg = Image.new('RGB', im.size, '#a99a80'); bg.paste(im, (0, 0), im); bg.resize((im.width * 3, im.height * 3), 0).save(f); print(im.size, rumos); sys.exit()
im.save(SAI / 'armas.png', optimize=True); f = SAI / 'receita.json'; J = json.loads(f.read_text()); J['armas'] = {n: [v[j] for j in sorted(v)] for n, v in sorted(R.items())}; J['rumos'] = rumos; f.write_text(json.dumps(J, ensure_ascii=False, indent=1) + '\n'); print(im.size)
