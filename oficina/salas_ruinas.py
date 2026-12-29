from salas_final import *
R67 = lambda k, s=81: f'r67/ruinas-{k}_{s}.png'
def sombra_canto(a, f):  # o canto da esquerda da escada e da coluna caída veio com um retângulo mais escuro: entra o canto da calçada das colunas
    s = load(f); m = caixa(0, 320, 262 + 0, H) & (xx < 252 + 10 * noise(8, 14, 3)); a[m] = s[m]; m2 = caixa(0, 236, 170, 322) & ((lum(s) < 118) & (s[..., 2] > s[..., 0] - 2)); m2 = ndi.binary_fill_holes(ndi.binary_closing(m2, iterations=2)); a[m2] = s[m2]; return a
def poligono(pts):  # a máscara de um polígono (coordenadas da pintura grande), no meio tamanho
    from PIL import ImageDraw
    im = Image.new('L', (W // 2, H // 2)); ImageDraw.Draw(im).polygon([(x / 2, y / 2) for x, y in pts], fill=1); return np.array(im).astype(bool)
def samambaias(a, esq=(0, 175), dir_=(790, W), pe=(210, 212), y0=(236, 236)):  # as folhas dos cantos balançam: soltas da pintura
    out = []
    if esq: out.append((canto_ruinas(a, *esq, y0[0]), pe[0], 'folha', 1))
    if dir_: out.append((canto_ruinas(a, *dir_, y0[1]), pe[1], 'folha', 1))
    return out
@sala
def escada(): a = sombra_canto(load(R67('escada')), R67('colunas')); grava('escada', a, samambaias(a, (0, 150), (812, W), y0=(236, 314)), luzes=[[197, 58], [306, 62]], coisas=[('statue', 182, 126), ('pillar', 284, 100)])
@sala
def colunas():
    f = R67('colunas'); a = load(f); fr = []
    for x in (356, 477, 600): fr.append((suja(a, sam(f, [(x, 240), (x, 290), (x, 332)], box=(x - 28, 224, x + 28, 346), clip=(x - 30, 220, x + 30, 348))), 171, '', 0))
    grava('colunas', a, fr + samambaias(a, (0, 150), (770, W)), luzes=[[15, 68]], coisas=[('rock', 104, 119), ('statue', 210, 125), ('statue', 268, 125)])
@sala
def caida(): a = sombra_canto(load(R67('caida')), R67('colunas')); grava('caida', a, samambaias(a, (0, 150), (790, W)), luzes=[[198, 57], [306, 61], [58, 62]], coisas=[('rock', 368, 150)])
@sala
def portal(): a = load(R67('portal')); grava('portal', a, samambaias(a, (0, 175), (800, W)), luzes=[], coisas=[('rock', 103, 117), ('statue', 240, 124)])
@sala
def cripta(): a = load(R67('cripta')); grava('cripta', a, samambaias(a, (0, 132), (795, W)), luzes=[[195, 56], [57, 62], [82, 66], [12, 67]], coisas=[('rock', 103, 116), ('statue', 248, 122)])
@sala
def guardiao():
    a = load(R67('guardiao'))
    nicho = caixa(456, 146, 506, 214); a[nicho] = hx('#4a3f66'); a[nicho & (yy < 156)] = hx('#2c2650'); a[nicho & (xx < 464)] = hx('#2c2650'); a[nicho & (noise(18, 14, 5) > .3)] *= .9; a[caixa(456, 206, 506, 214)] = hx('#6f628a')  # a carta sai do lugar na luta: atrás dela, o nicho
    grava('guardiao', a, samambaias(a, (0, 160), (800, W)), luzes=[[388, 64]], coisas=[('rock', 111, 116), ('statue', 270, 122)])
@sala
def ponte():
    f = 'r71/ruinas-ponte_82.png'; a = load(f); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    tab = lo(np.array(poligono([(368, 275), (392, 275), (400, 281), (425, 281), (440, 285), (545, 285), (560, 281), (585, 277), (612, 273), (612, 311), (590, 316), (560, 320), (532, 324), (458, 324), (440, 320), (410, 315), (392, 310), (368, 310)])))
    poste = (caixa(355, 202, 370, 212) | caixa(357, 202, 368, 327) | caixa(610, 202, 625, 212) | caixa(612, 202, 624, 329)); tab &= ~poste
    grava('ponte', a, [(tab, 157, 'ripas', 1), (poste, 163, '', 0)] + samambaias(a, (0, 165), (795, W)), luzes=[[391, 63], [303, 121]], coisas=[('rock', 111, 119), ('rock', 318, 96)])
@sala
def figueira(): a = load('r73/ruinas-figueira_81.png'); grava('figueira', a, samambaias(a, (0, 160), (800, W)), luzes=[[88, 58], [342, 56]], coisas=[('tree', 242, 124), ('bush', 78, 70)])
if __name__ == '__main__':
    for k in sys.argv[1:] or [k for k in SALAS if TIPO[k] == 'ruinas']: SALAS[k]()
