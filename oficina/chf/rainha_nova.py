"""a Rainha das Doze, a segunda montagem: a roda das doze joias, o corpo de escama com os braços, os pescoços em S com a cabeça de cada filho e o que fica no chão.
uso: rainha_nova.py ver SAIDA frente[,esq,dir[,cansada]] ...   -> prova na escala do jogo, sem gravar
     rainha_nova.py leva [filhos|corpo]                         -> docs/cenas/chefes/rainha/ e a receita. Tudo no pixel do jogo, a partir do pé dela"""
import sys, os, json; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from corta import fina, paleta
from monta import reduz
from pescoco_guia import GOLA, MUDA
import rainha_escolhas as E
K, KT = 2.9, 4.0
TRONO = dict(tras=[[-40, -28], [44, -28]], caido=[[-34, -30], [44, -28]], garra=[150, -2], ferrao=[138, -48], ovo=[4, -66], cores=E.GEM)  # onde nascem os pescoços de trás (o da esquerda, espelhado, e o da direita), a garra da cauda quando bate e o ovo que fica
CAUDA = dict(arte='r142/cauda-ergue_1.png', k=6.0, erguida=(-6, 46, -8), batida=(-46, 50, -26))  # a ponta da cauda com a garra: (giro, x, y) da base dela, a partir do pé
W, H, X0, Y0 = 1044, 870, 145, 203; PE = (338, 611); PX, PY = round((X0 + PE[0]) / K), round((Y0 + PE[1]) / K)  # a tela, o canto do corpo nela e o pé
PE_V, BASE_V = (333, 610), (112, 616)  # o pé e a base do pescoço de trás na montagem antiga: é deles que contam os pontos guardados
RESTO = 'chf/ref/rainha-ninho.png'  # r148/rainha11-ninho_3, com as pintas inteiras
NX, NY = 220, -76  # onde entra a pintura do pescoço da frente
RODA = dict(calma='r132/roda-calma_2.png', furia='r132/roda-furia_2.png', ferida='r132/roda-ferida_2.png', k=1.286, meio=(320, 330), centro=(333, 203))
CORPO = dict(calma='r138/sem-lisa_2.png', furia='r144/rainha10-furia_5.png', ferida='chf/ref/rainha-ferida.png', cansada='r144/rainha10-cansada_5.png', **{'cansada-ferida': 'r148/rainha11-cansada-ferida_4.png'})  # a ferida passou por rainha_brasa.py: a rachadura é de luz, e não de sangue
TIRA = {}  # o que a pintura pôs a mais
PESC = dict(calmo='r134/pesc4-calmo_1.png', bote='r134/pesc4-bote_1.png')
TUBO = [(296, 214), (300, 262), (322, 306), (350, 336), (332, 352), (250, 492), (212, 640), (0, 640), (0, 552), (104, 546), (182, 400), (262, 262), (286, 218)]  # o pescoço antigo, que sai de trás da gola
ARCO = dict(calma=[(60, 380), (296, 380), (308, 392), (314, 420), (310, 448), (290, 470), (282, 492), (290, 512), (270, 517), (244, 510), (222, 502), (206, 497), (199, 492), (150, 478), (100, 470), (60, 470)])
ARCOS = [[(60, 380), (300, 380), (312, 400), (314, 424), (306, 450), (290, 468), (280, 490), (284, 516), (268, 517), (244, 510), (222, 502), (206, 497), (199, 492), (150, 484), (100, 480), (60, 480)], [(420, 380), (640, 380), (640, 484), (560, 480), (500, 484), (472, 492), (462, 497), (440, 505), (420, 512), (396, 518), (408, 496), (417, 470), (420, 440)]]  # o que fica atrás dos pescoços: os dois lados do arco do fundo e o miolo da enroscada
FORA = {('ent', 'calmo'): [[(170, 158), (215, 163), (255, 168), (274, 179), (290, 197), (300, 215), (300, 290), (170, 290)]], ('sombra', 'calmo'): [[(243, 286), (276, 286), (276, 312), (243, 312)], [(314, 306), (339, 312), (350, 338), (340, 348), (314, 346)]]}  # a folha de trás do Ent, que tapava o rosto dela, e dois restos do véu
def abre(f): return Image.open(f).convert('RGB')
def poli(ps, shape):
    g = Image.new('L', (shape[1], shape[0])); ImageDraw.Draw(g).polygon(ps, fill=255); return np.array(g) > 0
class Tela:  # a pintura grande, com a máscara do que já entrou
    def __init__(s): s.a = np.full((H, W, 3), 225, 'uint8'); s.m = np.zeros((H, W), bool)
    def poe(s, a, m, x, y):
        a = np.array(a)[..., :3]; h, w = m.shape; ya, xa = max(0, -y), max(0, -x); yb, xb = min(h, H - y), min(w, W - x); k = m[ya:yb, xa:xb]
        s.a[y + ya:y + yb, x + xa:x + xb][k] = a[ya:yb, xa:xb][k]; s.m[y + ya:y + yb, x + xa:x + xb] |= k; return s
    def jogo(s, k=K): return reduz(Image.fromarray(s.a), s.m, k)
def roda(humor='calma', gira=0):
    f = RODA[humor]; im = abre(f); m0 = im; im = Image.fromarray(tinge(np.array(im))); m = fina(m0, 9 if humor == 'ferida' else 9999); w = round(640 / RODA['k']); return im.resize((w, w), Image.LANCZOS), np.array(Image.fromarray(m.astype('uint8') * 255).resize((w, w), Image.LANCZOS)) > 127
def tinge(a):  # cada pedra branca na cor de um filho, da esquerda para a direita, com a luz e a sombra que ela já tem
    from roda_guia import ANG, ponto, CX, CY, RX, RY
    a = a.astype(float); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    for g, (k, h) in zip(ANG, [(k, E.GEM[k]) for k in E.JOIAS]):
        r = np.radians(g); u = np.array([np.sin(r) * RX, -np.cos(r) * RY]); u /= np.hypot(*u); x, y = np.array(ponto(g, 1.03)) + u * 17; on = (xx - x) ** 2 + (yy - y) ** 2 <= 15.5 ** 2; c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)])
        l = (a[on] @ np.array([.3, .59, .11]))[:, None] / 255; a[on] = np.where(l < .22, a[on], c * (.42 + .66 * l) + (255 - c) * np.clip(l - .95, 0, 1) * 9)
    return a.clip(0, 255).round().astype('uint8')
def poe_roda(t, humor='calma'):
    im, m = roda(humor); cx, cy = (v / RODA['k'] for v in RODA['meio']); x, y = RODA['centro']; t.poe(im, m, round(X0 + x - cx), round(Y0 + y - cy)); return t
VAO = []  # entre o braço e o peito, o buraco é buraco; no resto do corpo, é o claro do nácar que a máscara furou
RABO = [(30, 200), (130, 200), (152, 330), (157, 392), (168, 424), (172, 448), (120, 482), (100, 500), (50, 490), (20, 380)]  # a ponta da cauda sai: é onde fica a cabeça de trás da esquerda
def corpo(humor):
    f = CORPO[humor]
    if not os.path.exists(f): f = CORPO['cansada']
    im = abre(f); m = fina(im, 40); cheio = ndi.binary_fill_holes(ndi.binary_closing(m, iterations=2)); m |= cheio & ~ndi.binary_dilation(~ndi.binary_fill_holes(m), iterations=2); m &= ~poli(RABO, m.shape); m &= ~poli(TIRA[humor], m.shape) if humor in TIRA else True; return im, m
def lado(j, shape): x0, y0, x1, y1 = GOLA[j]; yy, xx = np.mgrid[:shape[0], :shape[1]]; return ((xx - x0) * (y1 - y0) - (yy - y0) * (x1 - x0)) / np.hypot(x1 - x0, y1 - y0)
def encurva(im, m, y0=330):  # a base do pescoço vem para dentro da enroscada: cada linha anda um tanto, mais embaixo
    a = np.array(im); b, n = a.copy(), np.zeros_like(m)
    for y in range(a.shape[0]):
        t = np.clip((y - y0) / 250, 0, 1); d = round(118 * t * t * (3 - 2 * t)); b[y] = np.roll(a[y], -d, 0); n[y] = np.roll(m[y], -d); n[y, m.shape[1] - d:] = False
    return Image.fromarray(b), n
def tubo(j, solta=False):  # o pescoço novo, até a gola
    im = abre(PESC[j]); m = fina(im, 70); im, m = (im, m) if solta else encurva(im, m); dx, dy, _ = MUDA[j]; d = np.roll(lado(j, m.shape), (dy, dx), (0, 1)); return im, m & (d < -14)
def cheia(k, m): return ndi.binary_fill_holes(ndi.binary_closing(m, iterations=1)) if k == 'reigosma' else m  # a gelatina é quase da cor do fundo: o que o contorno fecha é dela
def cabeca(k, j):  # a cabeça de um filho com a gola, tirada do pescoço antigo, já no lugar novo
    im = E.arruma(E.CABECAS[k][0 if j == 'calmo' else 1], abre(E.CABECAS[k][0 if j == 'calmo' else 1])); m = cheia(k, fina(im, 70)); a = np.array(im).astype(int); d = lado(j, m.shape); t = ndi.binary_dilation(poli(TUBO, m.shape), iterations=5) & (d < -26) & ~ndi.binary_dilation(gola(im, j)[1], iterations=4)
    if k == 'sombra': r, g, b = a[..., 0], a[..., 1], a[..., 2]; fio = ndi.binary_opening(m & t & (b > r + 6) & (a.max(2) < 96), iterations=3); t &= ~ndi.binary_dilation(fio, iterations=3)
    m = m & ~t & ~np.any([poli(v, m.shape) for v in FORA.get((k, j), [])] + [np.zeros_like(m)], 0); lab, n = ndi.label(m); c = np.bincount(lab.ravel()); c[0] = 0; m &= np.isin(lab, np.nonzero(c > (1500 if k == 'sombra' else 260))[0]); return im, m, MUDA[j][:2]
OURO = np.array([(40, 22, 40), (96, 58, 40), (150, 104, 46), (196, 150, 66), (232, 196, 104), (252, 236, 168), (255, 252, 226)], float)  # o ouro da pulseira e da roda, do escuro ao claro
def gola(im, j):  # a gola de todos no mesmo ouro da pulseira
    a = np.array(im).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; d = lado(j, a.shape[:2]); on = (d > -30) & (d < 34) & (r > g) & (g > b + 8) & (r - b > 60) & (r > 90); on &= ndi.binary_dilation(ndi.binary_opening(on, iterations=2), iterations=2)
    lab, n = ndi.label(on); c = np.bincount(lab.ravel()); c[0] = 0; on = lab == c.argmax(); l = np.clip((a @ np.array([.3, .59, .11]))[on] / 250, 0, 1) * (len(OURO) - 1); i = np.minimum(l.astype(int), len(OURO) - 2); f = (l - i)[:, None]
    a[on] = OURO[i] * (1 - f) + OURO[i + 1] * f; return Image.fromarray(a.round().astype('uint8')), on
def pescoco(t, k, j, x, y, solta=False):  # o pescoço com a cabeça, na tela
    im, m = tubo(j, solta); t.poe(im, m, x, y)
    im, m, (dx, dy) = cabeca(k, j); sem = (k, j) == ('ent', 'calmo'); im, _ = (im, 0) if sem else gola(im, j); t.poe(im, m, x + dx, y + dy)
    if sem: im, m, (dx, dy) = cabeca('dragao', j); im, on = gola(im, j); t.poe(im, m & ndi.binary_dilation(on, iterations=4) & (lado(j, m.shape) < 30), x + dx, y + dy)  # a copa dele cobria a gola na pintura
    return t
TIA = {('dragao', 'calmo'): 'r141/tia-dragao-calmo_3.png', ('dragao', 'bote'): 'r141/tia-dragao-bote_3.png', ('kraken', 'calmo'): 'r141/tia-kraken-calmo_1.png', ('kraken', 'bote'): 'r141/tia-kraken-bote_2.png',
       ('ent', 'calmo'): 'r141/tia-ent-calmo_2.png', ('ent', 'bote'): 'r141/tia-ent-bote_3.png', ('golem', 'calmo'): 'r141/tia-golem-calmo_1.png', ('golem', 'bote'): 'r141/tia-golem-bote_2.png',
       ('grifo', 'calmo'): 'r141/tia-grifo-calmo_2.png', ('grifo', 'bote'): 'r141/tia-grifo-bote_2.png', ('avetrovao', 'calmo'): 'r141/tia-avetrovao-calmo_1.png', ('avetrovao', 'bote'): 'r141/tia-avetrovao-bote_1.png',
       ('escorpiao', 'calmo'): 'r141/tia-escorpiao-calmo_1.png', ('escorpiao', 'bote'): 'r141/tia-escorpiao-bote_2.png', ('saporei', 'calmo'): 'r141/tia-saporei-calmo_1.png', ('saporei', 'bote'): 'r141/tia-saporei-bote_1.png',
       ('sombra', 'calmo'): 'r143/tia-sombra-calmo_4.png', ('sombra', 'bote'): 'r143/tia-sombra-bote_5.png', ('mamute', 'calmo'): 'r143/tia-mamute-calmo_5.png', ('mamute', 'bote'): 'r143/tia-mamute-bote_7.png', ('devoradorrei', 'calmo'): 'r143/tia-devoradorrei-calmo_7.png', ('devoradorrei', 'bote'): 'r143/tia-devoradorrei-bote_7.png'}  # a semente escolhida de cada pescoço que vira a cabeça: (filho, jeito) -> o arquivo
TIA.update({(k, 'caido'): f for k, f in dict(dragao='r145/tia-dragao-caido_3.png', mamute='r147/tia-mamute-caido_1.png', escorpiao='r146/tia-escorpiao-caido_1.png', devoradorrei='r147/tia-devoradorrei-caido_3.png', sombra='r146/tia-sombra-caido_3.png',
    **{k: f'chf/ref/tia-{k}-caido.png' for k in ('kraken', 'ent', 'golem', 'grifo', 'avetrovao', 'saporei')}).items()})  # nestes seis, o próprio guia (o pescoço pintado, levado pela curva da pose caída) ficou melhor que a repintura
TIA.update({('reigosma', 'calmo'): 'chf/ref/tia-reigosma-calmo-tom4.png', ('reigosma', 'bote'): 'r150/tia-reigosma-bote_2.png', ('reigosma', 'caido'): 'chf/ref/tia-reigosma-caido5.png'})  # a calma passou por gosma_tom.py: o mesmo lilás do bote; a caída é r151/…_5, sem a bolha a mais
def inteiro(m):  # o maior pedaço, sem os furinhos que o claro do nácar abre no pescoço
    lab, _ = ndi.label(m); c = np.bincount(lab.ravel()); c[0] = 0; m = lab == c.argmax(); lab, _ = ndi.label(ndi.binary_fill_holes(m) & ~m); c = np.bincount(lab.ravel()); c[0] = 0; f = np.isin(lab, np.nonzero((c > 0) & (c < 700))[0]); f[:300] = False; return m | f
def tapa(im, m):  # o vão entre a nuca e a cabeça da Sombra fecha no escuro dela: aberto, mostrava a roda e lia como sujeira
    lab, n = ndi.label(ndi.binary_fill_holes(m) & ~m); c = np.bincount(lab.ravel()); c[0] = 0; big = [i for i in np.nonzero(c > 700)[0]]
    alto = min(big, key=lambda i: np.nonzero(lab == i)[0].mean()); v = ndi.binary_dilation(lab == alto, iterations=5); a = np.array(im).copy(); a[v] = (9, 6, 22); print('tapa', int(c[alto]), [int(c[i]) for i in big]); return (Image.fromarray(a) if isinstance(im, Image.Image) else a), m | v
def novo(k, j):  # o pescoço que vira a cabeça, com a base puxada para dentro da enroscada
    f = TIA.get((k, j)) or f'r141/tia-{k}-{j}_1.png'
    if not os.path.exists(f): return None
    im = abre(f); m = cheia(k, fina(im, 70))
    if k == 'reigosma':  # a pele de gelatina entre as escamas é da cor do fundo: dentro da linha do pescoço, tudo é dela
        import passagem; s, _, perto, _ = passagem.campo(j, m.shape); m |= np.roll(ndi.binary_erosion((perto < 1) & (s > .12) & (s < .86), iterations=3), passagem.SOBE, 0)
    m = inteiro(m)
    if (k, j) == ('sombra', 'calmo'): im, m = tapa(im, m)
    return encurva(im, m, 370)
def da_fase(k, j):  # o pescoço da frente: o que passaria por fora da enroscada, embaixo, não aparece
    q = novo(k, j); t = Tela().poe(*q, X0 + NX, Y0 + NY - 40) if q else pescoco(Tela(), k, j, X0 + NX, Y0 + NY); yy, xx = np.mgrid[:H, :W]; t.m &= ~((yy > Y0 + 505) & ~cobre()); return t
def cobre():
    if 'q' not in cobre.__dict__: im, m = corpo('calma'); cobre.q = Tela().poe(im, m & ~np.any([poli(a, m.shape) for a in ARCOS], 0), X0, Y0).m
    return cobre.q
def cauda(jeito):  # a ponta da cauda sai de trás da enroscada: erguida como um ferrão, ou batida no chão
    giro, x, y = CAUDA[jeito]; im = abre(CAUDA['arte']); m = fina(im, 70); lab, _ = ndi.label(m); c = np.bincount(lab.ravel()); c[0] = 0; m = lab == c.argmax(); n = 1500; g = Image.new('RGB', (n, n), tuple(int(v) for v in np.array(im)[~m].mean(0))); g.paste(im, (400, 400)); mm = Image.new('L', (n, n)); mm.paste(Image.fromarray(m.astype('uint8') * 255), (400, 400))
    if giro: g, mm = (v.rotate(giro, Image.BICUBIC, center=(400, 960)) for v in (g, mm))
    q = reduz(g, np.array(mm) > 127, CAUDA['k']); bx, by = round(400 / CAUDA['k']), round(1032 / CAUDA['k']); return q, (bx - x, by - y)
def escuro(q, f=.8, tom=(28, 14, 48)): q = q.copy(); c = q[..., :3].astype(float); q[..., :3] = (c * f + np.array(tom) * (1 - f)).round().astype('uint8'); return q
def camadas(q, humor='calma'):  # do corpo já no pixel do jogo: o arco do fundo e o resto, que fica na frente do pescoço
    g = Image.new('L', (W, H)); [ImageDraw.Draw(g).polygon([(X0 + x, Y0 + y) for x, y in a], fill=255) for a in ARCOS]; m = np.array(g.resize((q.shape[1], q.shape[0]), Image.BOX)) > 127; a, b = q.copy(), q.copy(); a[~m] = 0; b[m] = 0; return a, b
def atras(k, cansada=False):  # um pescoço de trás, menor e mais escuro, com a base na origem
    if cansada:
        f = TIA.get((k, 'caido')) or f'r145/tia-{k}-caido_1.png'
        if os.path.exists(f): im = abre(f); m = inteiro(cheia(k, fina(im, 70)))
        else: f = E.CABECAS[k][3]; im = E.arruma(f, abre(f)); m = fina(im, 70)
        q = reduz(im, m, KT)
    else: q = novo(k, 'calmo'); t = Tela().poe(*q, 200, 160) if q else pescoco(Tela(), k, 'calmo', 200, 200); t.m[200 + 530:] = False; q = reduz(Image.fromarray(t.a), t.m, KT)
    ys, xs = np.nonzero(q[..., 3]); y1 = ys.max(); base = xs[ys > y1 - 6]; return escuro(q), (int(base.mean()), int(y1))
def cola(cv, q, x, y, vira=False, b=(0, 0)):
    im = Image.fromarray(q); bx = b[0]
    if vira: im = im.transpose(Image.FLIP_LEFT_RIGHT); bx = im.width - 1 - bx
    g = Image.new('RGBA', cv.size); g.paste(im, (x - bx, y - b[1])); cv.alpha_composite(g)
def prova(f, atr=(), humor='calma', fundo=(104, 126, 92, 255), entre=True, bote='calmo'):
    ro = poe_roda(Tela(), next((h for h in ('furia', 'ferida') if h in humor), 'calma')).jogo(); im, m = corpo(humor); co = Tela().poe(im, m, X0, Y0).jogo(); ne = da_fase(f, bote).jogo(); co, fr = camadas(co, humor); cv = Image.new('RGBA', (co.shape[1], co.shape[0]), fundo)
    solto = [(*atras(k, c), TRONO['caido' if c else 'tras'][i], not i) for i, (k, c) in enumerate(atr)]
    cola(cv, ro, 0, 0); cola(cv, co, 0, 0)
    for q, b, (x, y), v in solto: cola(cv, q, PX + x, PY + y, v, b)
    for q in (ne, fr): cola(cv, q, 0, 0)
    return cv
REPO = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); HUMORES = ['calma', 'furia', 'ferida', 'cansada', 'cansada-ferida']
def celulas(linhas):  # as peças numa folha de células iguais, todas com o pé no mesmo lugar
    ext = [0, 0, 0, 0]
    for l in linhas:
        for q, (px, py) in filter(None, l): ys, xs = np.nonzero(q[..., 3]); ext = [max(ext[0], px - xs.min()), max(ext[1], xs.max() + 1 - px), max(ext[2], py - ys.min()), max(ext[3], ys.max() + 1 - py)]
    ext = [int(v) + 1 for v in ext]; w, h = ext[0] + ext[1], ext[2] + ext[3]; cv = Image.new('RGBA', (w * max(map(len, linhas)), h * len(linhas)))
    for j, l in enumerate(linhas):
        for i, c in enumerate(l):
            if c: q, (px, py) = c; g = Image.new('RGBA', (w, h)); g.paste(Image.fromarray(q), (ext[0] - px, ext[2] - py)); cv.paste(g, (i * w, j * h))
    return cv, [w, h], [ext[0], ext[2]]
def joias():  # onde cada pedra fica, a partir do pé, no pixel do jogo
    from roda_guia import ANG, ponto, RX, RY
    out = {}; cx, cy = (v / RODA['k'] for v in RODA['meio'])
    for g, k in zip(ANG, E.JOIAS):
        r = np.radians(g); u = np.array([np.sin(r) * RX, -np.cos(r) * RY]); u /= np.hypot(*u); x, y = np.array(ponto(g, 1.03)) + u * 17
        out[k] = [round((X0 + RODA['centro'][0] - cx + x / RODA['k']) / K) - PX, round((Y0 + RODA['centro'][1] - cy + y / RODA['k']) / K) - PY]
    return out
def leva_corpo(r):
    P = (PX, PY); ls = []
    for h in HUMORES:
        im, m = corpo(h); q = Tela().poe(im, m, X0, Y0).jogo(); ls.append([(q, P), None, (poe_roda(Tela(), h).jogo(), P) if h in RODA else None])
    paleta([c[0] for l in ls for c in (l[0],)], 96, 12); rodas = [l[2][0] for l in ls if l[2]]; antes = [q.copy() for q in rodas]; paleta(rodas, 48, 12); yy, xx = np.mgrid[:rodas[0].shape[0], :rodas[0].shape[1]]
    for q, v in zip(rodas, antes):  # as doze joias ficam fora da conta das cores: cada uma tem a do filho dela
        for x, y in joias().values(): on = np.hypot(xx - PX - x, yy - PY - y) < 6.5; q[on] = v[on]
    for h, l in zip(HUMORES, ls): a, b = camadas(l[0][0], h); l[0], l[1] = (a, P), (b, P)
    im = abre(RESTO); m = ndi.binary_fill_holes(fina(im, 40)); q = reduz(im, m, K); paleta([q], 48, 8); ys, xs = np.nonzero(q[..., 3]); rabo = [cauda(j) for j in ('erguida', 'batida')]; paleta([c[0] for c in rabo], 40, 8)
    ls.append([(q, (int(round((xs.min() + xs.max() + 1) / 2)), int(ys.max()) + 1)), *rabo])
    cv, cel, pe = celulas(ls); cv.save(f'{REPO}/rainha/corpo.png'); r.update(anda='ondula', base=42, corpo=dict(celula=cel, pe=pe, humores=HUMORES), joias=joias()); print('corpo', cv.size, cel, pe)
def pontos(k, bases):  # a boca, o meio da cabeça e a gola em cada um dos quatro jeitos, levados do pescoço antigo para o novo
    v = E.PONTOS.get(k, E.PONTOS['dragao']); o = {}; bc, bx = bases
    def f(p, i):
        x, y = p[0], p[1]
        if i < 2: u, w = x * K + PE_V[0] - 180, y * K + PE_V[1] + 86; dx, dy, _ = MUDA['calmo' if i == 0 else 'bote']; return [round((u + dx + NX - PE[0]) / K), round((w + dy + NY - PE[1]) / K)]
        if i == 2: u, w = x * KT + BASE_V[0], y * KT + BASE_V[1]; return [round((u - bc[0]) / KT), round((w - bc[1]) / KT)]
        return [x, y]
    for n in ('boca', 'cabeca', 'lanterna'):
        if n in v: o[n] = [f(p, i) + list(p[2:]) for i, p in enumerate(v[n])]
    o['gola'] = [-122, -119, -78, v['gola'][3]]; return o
def leva_filho(k, r):
    out = []
    for j in ('calmo', 'bote'): out.append((da_fase(k, j).jogo(), (PX, PY)))
    out += [atras(k), atras(k, True)]; paleta([q for q, _ in out], 60, 12); cv, cel, pe = celulas([out]); cv.save(f'{REPO}/rainha/{k}.png'); b = out[2][1]
    r.setdefault('filhos', {})[k] = dict(celula=cel, pe=pe, **pontos(k, ((b[0] * KT - 200, b[1] * KT - 200), None))); print(k, cv.size, cel, pe)
if __name__ == '__main__':
    if sys.argv[1] == 'ver':
        out = []
        for s in sys.argv[3:]:
            p = s.split(','); out.append(prova(p[0], [(k.rstrip('*'), k.endswith('*')) for k in p[1:3]], entre='fora' not in p))
        w, h = out[0].size; z = Image.new('RGB', (w * len(out), h)); [z.paste(o.convert('RGB'), (i * w, 0)) for i, o in enumerate(out)]; z.resize((z.width * 3, z.height * 3), 0).save(sys.argv[2]); print(z.size)
    elif sys.argv[1] == 'leva':
        path = f'{REPO}/receita.json'; plano = json.load(open(path)); r = plano['rainha']; ks = sys.argv[2].split(',') if len(sys.argv) > 2 else ['corpo', *E.CABECAS]
        if 'corpo' in ks: leva_corpo(r)
        for k in ks:
            if k in E.CABECAS: leva_filho(k, r)
        r['filhos'] = {k: r['filhos'][k] for k in sorted(r['filhos'])}; r['trono'] = TRONO; open(path, 'w').write(json.dumps(plano, ensure_ascii=False, indent=1) + '\n')
