from salas6 import *
import json
# a figueira, com a copa da amoreira pintada (o mesmo tipo de copa, com os frutos) por cima do tronco e do muro
f = 'r72/ruinas-figueira_81.png'; a = load(f); c = 'r26/trilha-amoreira_71.png'; s = load(c)
m = sam(c, [(745, 70), (680, 100), (820, 100), (745, 40)], neg=[(745, 200), (560, 110)], box=(620, 10, 870, 160), clip=(618, 8, 872, 152)); m = ndi.binary_dilation(m, iterations=2) & (yy < 156)
velha = (((xx - 484) / 134) ** 2 + ((yy - 62) / 62) ** 2 < 1.05); src = load('planta/_fundo-C-cd_92.png'); a[velha & (yy < 146)] = src[np.minimum(yy, 175).astype(int), xx.astype(int)][velha & (yy < 146)]
b = a.copy(); r67 = load('r67/ruinas-figueira_81.png')
tr = (np.abs(xx - 486) < 20) & (yy > 96) & (yy < 160); put(a, tr & (np.abs(xx - 486 - 4 * np.sin(yy / 14)) < 17), '#b89f94'); put(a, tr & (xx > 492) & (np.abs(xx - 486) < 17), '#7f6a74'); put(a, tr & (np.abs(np.abs(xx - 486) - 17) < 3), '#2a2145')
t = s.copy(); g = m & (s[..., 2] <= s[..., 0] + 30); t[g] = s[g] * np.array([1.22, 1.16, .98]) + np.array([10, 8, 0]); fr = m & ((s[..., 2] > s[..., 0] + 24) & (s[..., 0] > s[..., 1] + 4) | (s.sum(-1) > 560)); t[ndi.binary_dilation(fr, iterations=1) & m] = hx('#8a4a80'); t[fr] = hx('#b06a9c')
ys, xs = np.nonzero(m); a[np.clip(ys - 10, 0, H - 1), xs - 262] = t[ys, xs]; save('ruinas-figueira10', a)
# o píer: a praia de r70, com as tábuas da pintura de r60, mais curto
a = load('r70/costa_91.png'); p = 'r60/ilha-pier_82.png'; s = load(p); x0, x1 = 424, 704
z = caixa = (xx >= x0) & (xx < x1) & (yy > 318) & (yy < 344); a[z] = a[z] * .62 + hx('#12305a') * .38
corpo = s[250:332, 360:640 - 0]; fim = s[250:332, 792:828]
tab = np.zeros((H, W, 3)); tab[250:332, x0:x0 + 246] = s[250:332, 360:606]; tab[250:332, x0 + 246:x0 + 282] = fim
teal = (tab[..., 2] > tab[..., 0] + 34) & (tab[..., 1] > tab[..., 0] + 20); mm = (tab.sum(-1) > 0) & ~teal; mm &= (yy > 262) | (tab[..., 0] < 150); mm = ndi.binary_opening(mm, iterations=1); mm[264:314, x0 + 4:x0 + 276] = True; a[mm] = tab[mm]
Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save('planta/salas7/ilha-pier.png')
P = json.load(open('p72.json')); q = P['ruinas-figueira']; q['refs'][0] = 'planta/salas6/ruinas-figueira10.png'
I = json.load(open('p66.json'))['ilha-conchas']; i = I['p'].index('It is a wide view'); est = I['p'][:i]; fim_ = I['p'][I['p'].index(' Keep the same layout'):]
N = {'ruinas-figueira': q, 'ilha-pier': {**I, 'refs': ['planta/salas7/ilha-pier.png', 'r70/costa_91.png'], 'p': est + "It is a wide view of a quiet beach in the morning, seen from slightly above. On the left a pale golden sand beach with a leaning palm tree and smooth grey rocks at the top, and a big leafy plant with red hibiscus flowers in the bottom left corner. The shoreline with white foam runs diagonally down the picture. On the right the open deep teal sea. At two thirds of the height a straight old wooden pier of brown planks, with short thick posts on both sides, starts on the sand and goes horizontally over the water to the right, and ends in the open water; it casts a dark shadow on the water." + fim_}}
json.dump(N, open('p73.json', 'w'), indent=1, ensure_ascii=False)
