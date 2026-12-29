from salas6 import *
COL = Z('colunas', 81)
def sala(n, seed, fundo, top, cantos, corpo, trilha=((0, W, 0),), estelas=()):
    a = chao(seed, R(fundo), top)
    for x0, x1, dy in trilha: road(a, seed + 50, x0=x0, x1=x1, dy=dy)
    for (bx, x, y) in estelas:  # as cartas de pedra em pé, longe da estrada
        b = {'a': (28, 84, 78, 178), 'b': (110, 108, 162, 174), 'c': (192, 84, 246, 178)}[bx]; m = sam(COL, [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)], box=b, clip=(b[0] - 4, b[1] - 4, b[2] + 4, b[3] + 4))
        ys, xs = np.nonzero(m); shadow(a, x + 6, y - 2, 26, 7); cola(a, COL, m, x - int(xs.mean()), y - ys.max())
    corpo(a)
    for k, left in zip(cantos, (1, 0)):
        if k: canto(a, k, left)
    save('ruinas-' + n, a)
def peca(n, s, pts, box, neg=(), fora=None, dx=0, dy=0, sh=None, pick=None):
    def f(a):
        m = sam(Z(n, s), pts, neg, box, pick, clip=(box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6))
        if fora is not None: m &= ~fora
        if sh: shadow(a, *sh)
        cola(a, Z(n, s), m, dx, dy)
    return f
caixa = lambda x0, y0, x1, y1: (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
only = sys.argv[1:] or ['guardiao', 'portal', 'cripta', 'figueira', 'colunas', 'caida', 'ponte', 'escada']
if 'guardiao' in only: sala('guardiao', 1, 'B-cd_92', 150, ('B-cc_92', 'B-cc_92'), peca('guardiao', 81, [(480, 110), (480, 180), (480, 236)], (426, 84, 536, 250), sh=(492, 246, 62, 10)), estelas=(('b', 250, 214), ('a', 690, 206)))
if 'portal' in only: sala('portal', 2, 'A-cd_92', 146, ('A-cd_92', 'A-cd_92'), peca('portal', 82, [(480, 60), (480, 107), (418, 180), (540, 180), (480, 247)], (390, 30, 572, 262), fora=caixa(438, 126, 522, 238), sh=(490, 254, 100, 10)), estelas=(('c', 236, 216),))
if 'cripta' in only: sala('cripta', 3, 'C-cd_91', 152, ('C-cd_92', 'A-cd_91'), peca('cripta', 81, [(480, 150), (420, 190), (560, 190), (490, 225)], (382, 118, 606, 256), sh=(510, 250, 110, 12)), estelas=(('a', 240, 210), ('b', 730, 214)))
if 'figueira' in only: sala('figueira', 4, 'C-cd_92', 146, ('A-cd_92', 'C-cd_92'), peca('figueira', 81, [(475, 70), (475, 180), (430, 290), (530, 290), (420, 235)], (386, 22, 590, 352), sh=(490, 262, 90, 14)))
def colunas(a):
    for x, y, b in ((298, 248, (272, 122, 324, 252)), (440, 248, (396, 196, 484, 252)), (540, 248, (514, 118, 566, 252)), (660, 248, (632, 122, 688, 252)), (358, 344, (332, 220, 386, 348)), (478, 344, (452, 220, 504, 348)), (600, 344, (572, 220, 628, 348))):
        peca('colunas', 81, [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), ((b[0] + b[2]) / 2, b[3] - 10), ((b[0] + b[2]) / 2, b[1] + 14)], b, sh=(x + 8, y - 3, 34, 8))(a)
if 'colunas' in only: sala('colunas', 5, 'A-cd_91', 156, ('A-cd_91', 'A-cd_91'), colunas)
if 'caida' in only: sala('caida', 6, 'B-cc_91', 172, ('B-cd_91', 'B-cc_92'), peca('caida', 81, [(470, 290), (400, 222), (550, 355), (440, 262)], (366, 196, 586, 384), sh=(490, 322, 90, 30)), estelas=(('b', 700, 222),))
def ponte(a):
    m = poly((372, 164), (586, 164), (596, 432), (364, 432)) | poly((352, 200), (366, 196), (612, 196), (630, 204), (630, 336), (612, 340), (366, 340), (352, 336)) & (caixa(350, 196, 372, 340) | caixa(604, 196, 632, 340) | caixa(364, 240, 612, 334))
    e = 10 * noise(8, 8, 77); m &= ~((yy < 190 + e) & ((np.abs(xx - 478) > 50 + (yy - 150) * 1.6))); cola(a, Z('ponte', 81), m)
if 'ponte' in only: sala('ponte', 7, 'B-cc_92', 166, ('B-cc_92', 'C-cd_92'), ponte, trilha=((0, 352, 0), (628, W, 0)), estelas=(('c', 250, 220),))
def escada(a):
    m = poly((398, 336), (398, 262), (424, 256), (424, 246), (448, 244), (448, 234), (468, 232), (468, 224), (492, 222), (514, 216), (544, 216), (544, 286), (960, 286), (960, 336)); cola(a, Z('escada', 82), m, 0, -12); shadow(a, 700, 326, 270, 5, .3)
    peca('escada', 82, [(566, 160), (566, 190)], (550, 114, 592, 206), sh=(574, 200, 26, 7), dy=-4)(a); peca('escada', 82, [(360, 210), (360, 244)], (336, 180, 390, 256), sh=(368, 248, 30, 8), dy=0)(a)
if 'escada' in only: sala('escada', 8, 'B-cd_91', 154, ('B-cd_91', None), escada, trilha=((0, 404, 0), (520, W, -46)))
q = Image.new('RGB', (2 * 964, 4 * 436))
for i, k in enumerate(['escada', 'ponte', 'colunas', 'caida', 'portal', 'cripta', 'figueira', 'guardiao']):
    if os.path.exists(O + f'ruinas-{k}.png'): q.paste(Image.open(O + f'ruinas-{k}.png'), (i % 2 * 964, i // 2 * 436))
q.resize((1446, 1308), Image.LANCZOS).save('/tmp/claude-1000/s/905935378736/scratchpad/planta6.png')
