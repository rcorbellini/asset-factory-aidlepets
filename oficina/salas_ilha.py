from salas_final import *
from salas_ruinas import poligono
R66 = lambda k, s=81: f'r66/ilha-{k}_{s}.png'
P = lambda pts: lo(poligono(pts))
def agua_de(a, zona, claro=150, escuro=34):  # o mar pela cor: o azul e o verde da água, e a espuma encostada nela
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = ((b > r + 22) | (g > r + 18)) & zona & (lum(a) > escuro); esp = (lum(a) > claro) & (b >= r - 5) & zona
    m |= esp & ndi.binary_dilation(m, iterations=10); m = ndi.binary_opening(ndi.binary_closing(m, iterations=2), iterations=2); lab, n = ndi.label(m); c = np.bincount(lab.ravel()); c[0] = 0; m = np.isin(lab, np.nonzero(c > 900)[0]); furos = ndi.binary_fill_holes(m) & ~m; lab, n = ndi.label(furos); c = np.bincount(lab.ravel()); c[0] = 0; return (m | np.isin(lab, np.nonzero((c > 0) & (c < 160))[0])) & zona
def folha(a, x0, x1, y0, lim=138, pe=212): return (canto_ilha(a, x0, x1, y0, lim), pe, 'folha', 1)
def solta(f, pts, box, pe, como='', neg=(), livre=0): return (suja(load(f), sam(f, pts, neg, box)), pe, como, livre)
def remenda(a, m, voltas=60):  # tapa a máscara com a cor em volta
    m = ndi.binary_dilation(m, iterations=2); b = a.copy(); b[m] = np.nan
    for _ in range(voltas):
        falta = np.isnan(b[..., 0])
        if not falta.any(): break
        ok = ~falta; peso = ndi.uniform_filter(ok.astype(float), 3); viz = np.stack([ndi.uniform_filter(np.where(ok, b[..., i], 0), 3) for i in range(3)], -1); novo = falta & (peso > .01); b[novo] = viz[novo] / peso[novo][:, None]
    a[m] = b[m]; return a
@sala
def pier():
    a = load('r73/ilha-pier_81.png'); r = caixa(424, 254, 712, 318)
    for x in (433, 481, 529, 577, 625, 681): r |= caixa(x - 9, 250, x + 9, 330)
    ag = agua_de(a, P([(330, 0), (W, 0), (W, H), (480, H), (430, 330), (400, 270), (330, 190), (280, 130), (270, 74), (316, 62)])) & ~r; c = canto_ilha(a, 0, 262, 232, 120)
    grava('pier', a, [(c, 212, 'folha', 1)], agua=ag, luzes=[], coisas=[('tree', 14, 99)])
@sala
def mar(): a = load('r60/ilha-mar_81.png'); grava('mar', a, agua=caixa(0, 50, W, H), luzes=[])
@sala
def ondas(): a = load('r60/ilha-ondas_81.png'); grava('ondas', a, agua=caixa(0, 52, W, H), luzes=[])
@sala
def noite(): a = load('r60/ilha-noite_81.png'); grava('noite', a, agua=caixa(0, 52, W, H), luzes=[])
@sala
def rochedo():
    f = R66('rochedo'); a = load(f); marca = (lum(a) > 168) & P([(490, 66), (590, 66), (598, 196), (505, 196)]); remenda(a, ndi.binary_dilation(marca, iterations=2))
    Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save('planta/_rochedo.png'); g = 'planta/_rochedo.png'
    pedra = suja(a, sam(g, [(540, 120), (520, 180), (545, 30), (620, 200), (460, 200)], box=(446, 12, 668, 226))) & (yy < 224); ag = caixa(0, 50, W, H) & ~ndi.binary_dilation(pedra, iterations=2)
    grava('rochedo', a, [(pedra, 118, '', 0)], agua=ag, luzes=[])
@sala
def chegada():
    a = load('r70/desembarque_91.png'); ag = agua_de(a, P([(0, 0), (560, 0), (600, 84), (560, 120), (420, 200), (430, 270), (280, 320), (260, 372), (150, 400), (130, 432), (0, 432)]), escuro=112)
    grava('chegada', a, [(canto_ilha(a, 764, W, 262, 120), 212, 'folha', 1)], agua=ag, luzes=[[370, 32], [401, 17]], coisas=[('tree', 330, 62)])
@sala
def coqueiral():
    f = R66('coqueiral'); a = load(f); c = solta(f, [(525, 350), (510, 280), (470, 200), (420, 240), (530, 200), (440, 160)], (374, 130, 568, 384), 190, 'folha', livre=1)
    grava('coqueiral', a, [c, folha(a, 0, 196, 236, 118)], luzes=[[88, 58], [195, 70], [354, 68]], coisas=[('tree', 262, 190)])
@sala
def caranguejos():
    f = R66('caranguejos'); a = load(f); ag = agua_de(a, P([(436, 0), (W, 0), (W, 30), (925, 30), (862, 56), (830, 94), (850, 110), (800, 150), (700, 184), (600, 184), (520, 150), (500, 100), (466, 92), (456, 50)]))
    grava('caranguejos', a, [solta(f, [(430, 340), (440, 360)], (386, 306, 472, 376), 186), solta(f, [(570, 330), (600, 360)], (532, 292, 634, 380), 189), folha(a, 786, W, 225, 118), (canto_ilha(a, 0, 112, 296, 118), 214, '', 0)], agua=ag, luzes=[[88, 57], [145, 32], [176, 31]], coisas=[('rock', 196, 120), ('rock', 243, 116), ('rock', 283, 123)])
@sala
def gruta():
    f = R66('gruta', 82); a = load(f); ag = agua_de(a, P([(612, 0), (W, 0), (W, 30), (925, 30), (862, 58), (830, 95), (850, 108), (800, 150), (700, 186), (606, 176), (606, 130), (676, 120), (650, 66), (612, 56)])); poca = agua_de(a, caixa(388, 256, 582, 332)); pedras = solta(f, [(450, 290)], (424, 276, 476, 306), 0)[0] | solta(f, [(514, 290)], (490, 276, 540, 306), 0)[0]
    grava('gruta', a, [folha(a, 786, W, 225, 118), (canto_ilha(a, 0, 112, 296, 118), 214, '', 0)], agua=ag | (poca & ~pedras), luzes=[[129, 77], [206, 38], [258, 38]], coisas=[('rock', 45, 104)])
@sala
def fogueira():
    f = R66('fogueira', 82); a = load(f); beira = [(0, 148), (150, 151), (200, 160), (250, 172), (300, 183), (350, 193), (400, 197), (450, 196), (560, 186), (600, 180), (650, 167), (700, 157), (760, 149), (850, 149), (W, 153)]
    palmas = solta(f, [(105, 80), (110, 180), (70, 60), (160, 90)], (38, 16, 202, 214), 0)[0] | solta(f, [(780, 90), (870, 90), (872, 180), (806, 160)], (720, 28, 934, 214), 0)[0] | caixa(0, 100, 74, 160) | caixa(858, 104, W, 160)
    ag = P([(0, 50), (W, 50)] + beira[::-1]) & ~ndi.binary_dilation(palmas, iterations=2) & ~caixa(484, 186, 520, 210); fogo = (a[..., 0] > 236) & (a[..., 1] > 110) & (a[..., 2] < 190) & P([(478, 252), (480, 226), (502, 190), (526, 226), (528, 252)])
    grava('fogueira', a, [folha(a, 0, 134, 296, 110), folha(a, 762, W, 296, 110)], agua=ag, mexe=[(ndi.binary_closing(fogo, iterations=1), 'flame', 2, {})], luzes=[], coisas=[('log', 184, 124), ('torch', 250, 130)])
@sala
def conchas():
    f = R66('conchas'); a = load(f); ag = agua_de(a, P([(0, 0), (W, 0), (W, 118), (860, 140), (740, 172), (560, 196), (440, 198), (370, 182), (330, 152), (250, 134), (130, 130), (0, 130)]), claro=170, escuro=138)
    grava('conchas', a, [folha(a, 0, 262, 232, 126), (canto_ilha(a, 690, W, 282, 126), 214, '', 0)], agua=ag, luzes=[[14, 67], [460, 160], [450, 185], [397, 201], [472, 185], [471, 76]], coisas=[('shell', 270, 128), ('shell', 217, 140), ('star', 283, 151), ('star', 316, 152), ('shell', 305, 147), ('shell', 260, 141)])
@sala
def cristal():
    f = R66('cristal', 82); a = load(f); ag = agua_de(a, P([(150, 0), (720, 0), (746, 120), (700, 150), (600, 176), (520, 200), (380, 188), (300, 160), (200, 148), (120, 100), (170, 60)])); ag &= ~caixa(436, 170, 530, 260); cr = sam(f, [(460, 205), (500, 205), (480, 215)], neg=[(484, 240)], box=(440, 176, 528, 228), clip=(438, 174, 530, 230))
    grava('cristal', a, [folha(a, 760, W, 242, 110), (canto_ilha(a, 0, 262, 284, 110), 212, '', 0)], agua=ag, mexe=[(ndi.binary_closing(cr, iterations=1), 'shine', 3, {})], luzes=[[14, 67], [241, 117]], coisas=[('crystal', 242, 122)])
@sala
def ninho():
    f = R66('ninho', 82); a = load(f); risco = (lum(a) < 110) & caixa(410, 420, 440, H); remenda(a, risco)
    grava('ninho', a, [folha(a, 0, 272, 232, 120), (canto_ilha(a, 766, W, 300, 120), 212, '', 0)], luzes=[[153, 71], [305, 62], [57, 62], [82, 91]], coisas=[('sign', 248, 131)])
if __name__ == '__main__':
    for k in sys.argv[1:] or [k for k in SALAS if TIPO[k] == 'ilha']: SALAS[k]()
