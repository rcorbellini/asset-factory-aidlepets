"""o pescoço que vai virando a cabeça (o dono, 26/12/2026): a pele de cada filho desce da cabeça e se desfaz na escama da Rainha.
O guia: o pescoço já pintado, com as manchas da pele do filho em cor chapada (cheias na nuca, soltas no meio), sem a gola; a pintura dá o acabamento.
uso: passagem.py guia [filhos] [jeitos]            -> chf/ref/tia-<filho>-<calmo|bote>.png
     passagem.py pedidos pNN.json [filhos] [jeitos]"""
import sys, json; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image, ImageDraw
SOBE = 40  # no guia o pescoço fica mais baixo, para a crista caber
COR = {  # a pele (claro, meio, escuro) e a garganta (claro, escuro)
    'reigosma': [(222, 198, 230), (196, 168, 206), (146, 118, 172), (238, 208, 232), (204, 172, 210)],
    'dragao': [(168, 44, 40), (122, 28, 38), (70, 18, 34), (214, 150, 110), (170, 100, 80)], 'kraken': [(150, 78, 170), (112, 52, 140), (72, 32, 100), (206, 150, 200), (170, 110, 170)],
    'ent': [(150, 104, 66), (112, 74, 50), (70, 46, 44), (196, 158, 110), (150, 112, 80)], 'golem': [(150, 152, 166), (116, 118, 136), (74, 76, 98), (180, 182, 192), (140, 142, 156)],
    'mamute': [(104, 90, 92), (76, 64, 72), (48, 40, 54), (140, 120, 116), (104, 90, 92)], 'grifo': [(246, 232, 208), (222, 186, 120), (168, 120, 74), (252, 244, 228), (220, 204, 196)],
    'avetrovao': [(58, 124, 196), (36, 84, 158), (24, 48, 104), (120, 176, 224), (80, 132, 196)], 'escorpiao': [(70, 58, 64), (44, 36, 46), (26, 20, 34), (214, 160, 70), (150, 98, 50)],
    'devoradorrei': [(110, 132, 164), (78, 96, 130), (48, 58, 88), (206, 198, 184), (168, 158, 152)], 'saporei': [(122, 170, 84), (84, 130, 66), (50, 82, 56), (240, 150, 170), (206, 110, 140)],
    'sombra': [(52, 38, 92), (30, 22, 60), (16, 12, 36), (90, 70, 140), (54, 42, 96)]}
PELE = {  # no que as manchas viram, e a garganta
    'reigosma': ('thick glossy pearly lilac jelly that runs down over the scales in long smooth drips with small pink and mint reflections, and the lowest pieces are single round drops of the same jelly', 'smooth glossy pale pink-lilac jelly'),
    'dragao': ('fiery red dragon hide with a row of small black obsidian spikes along the nape and thin glowing orange cracks', 'tan dragon belly plates'),
    'kraken': ('smooth wet purple octopus skin with a few pale round barnacles', 'pinkish lilac octopus skin with a row of small round suckers'),
    'ent': ('rough brown tree bark with green moss and a few small green leaves, and the lowest pieces are thin twisting roots', 'pale wood'),
    'golem': ('carved grey stone blocks with green moss in the joints and one small glowing teal rune', 'light grey stone plates'),
    'mamute': ('shaggy dark woolly fur, and the lowest pieces are tufts of fur with a few pale blue ice crystals', 'lighter woolly fur'),
    'grifo': ('layered cream and golden feathers, and the lowest pieces are single golden feathers', 'soft cream down feathers'),
    'avetrovao': ('layered storm-blue feathers with small yellow tips, and the lowest pieces are single blue feathers', 'light blue down feathers'),
    'escorpiao': ('glossy black-brown scorpion armour plates with thin gold edges', 'amber chitin plates'),
    'devoradorrei': ('slate-blue armoured deep-sea fish plates with a few small spiky fins along the nape', 'pale fish skin'),
    'saporei': ('wet green frog skin with round warts', 'soft pink frog throat skin'),
    'sombra': ('black living shadow with thin violet edges, and the lowest pieces are torn smoky wisps', 'dark violet shadow'),
}
GUARDA = {  # o que não pode sumir da cabeça
    'reigosma': ' It keeps the two round see-through jelly bubbles, one big and one small, with the little round pink slime babies inside, on the back of its head, exactly as in image 1.',
    'mamute': ' It keeps its two long curved ivory tusks that come out beside the trunk, exactly as in image 1, and the pale blue ice crystal on its forehead.',
    'devoradorrei': ' It keeps the thin curved blue rod that grows from its forehead, with the round glowing amber lantern hanging from its tip in front of the open mouth, exactly as in image 1.',
    'sombra': ' The head and its long torn hair are solid black with violet edges, with no holes, no grey smoke and no see-through parts.',
    'ent': ' The face is complete, with no holes.', 'golem': ' It keeps the glowing teal rune on its forehead.'}
def campo(j, shape):  # em cada ponto: quanto já subiu pelo pescoço (0 na base, 1 na cabeça), o lado (-1 costas, 1 barriga) e se está dentro dele
    from pescoco_guia import LINHA, RAIO, catmull
    from scipy.spatial import cKDTree
    ps = [np.array(p, float) for p in LINHA[j]]; v = ps[-1] - ps[-2]; v /= np.hypot(*v); ps.append(ps[-1] + v * 46 + np.array([0, 8])); rs = RAIO[j] + [RAIO[j][-1] - 2]
    c = catmull(ps); r = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(rs)), rs); d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))]); s /= s[-1]
    yy, xx = np.mgrid[:shape[0], :shape[1]]; p = np.stack([xx.ravel(), yy.ravel()], 1).astype(float); _, i = cKDTree(c).query(p); o = ((p - c[i]) * n[i]).sum(1) / r[i]; q = np.hypot(*(p - c[i]).T) / r[i]
    return s[i].reshape(shape), o.reshape(shape), q.reshape(shape), (c, n, r, s)
def celulas(k, s, o):  # as manchas, iguais em todos os jeitos do mesmo filho: vivem na linha do pescoço, e não na tela
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(sum(map(ord, k))); g = [(u + rng.uniform(-.018, .018), w + rng.uniform(-.2, .2)) for i, u in enumerate(np.arange(.02, 1.06, .036)) for w in (np.array([-.9, -.55, -.2, .15, .6]) + (.17 if i % 2 else 0))]
    pele = np.array([np.clip((u - .24) / .42, 0, 1) ** 1.25 > rng.uniform(.05, .92) for u, _ in g]); garganta = np.array([u > .60 + rng.uniform(-.03, .03) for u, _ in g]); esc = np.array([6.5, 1.0]); _, i = cKDTree(np.array(g) * esc).query(np.stack([s.ravel(), o.ravel()], 1) * esc); return pele[i].reshape(s.shape), garganta[i].reshape(s.shape), i.reshape(s.shape)
def guia(k, j):
    from scipy import ndimage as ndi
    import rainha_nova as R
    im = R.abre(R.PESC[j]); a = np.array(im); m = R.fina(im, 70); s, o, perto, (c, n, r, sc) = campo(j, m.shape); dentro = perto <= 1;  pele, garganta, cel = celulas(k, s, o); L, M, E, GL, GE = [np.array(c, float) for c in COR[k]]; TINTA = (26, 18, 44)
    d = np.roll(R.lado(j, m.shape), (R.MUDA[j][1], R.MUDA[j][0]), (0, 1)); velho = m & (d < -14) & (perto < 1.1); i = np.searchsorted(sc, np.clip(s + .18, 0, 1)); de = c[i] + n[i] * (o * r[i])[..., None]; anel = (s < .27) & (perto < 1.35); X, Y = de[..., 0].round().astype(int).clip(0, 639), de[..., 1].round().astype(int).clip(0, 639); a[anel] = a[Y, X][anel]; velho = np.where(anel, dentro, velho)  # o anel da base sai: a escama de cima desce
    tubo = (velho | (dentro & (d > -40))) & (s > .0); q = np.full((640, 640, 3), (218, 208, 246), 'uint8'); q[velho] = a[velho]
    costas = o <= .12; on = tubo & costas & pele; cor = np.where((o < -.5)[..., None], E, np.where((o < -.05)[..., None], M, L)); q[on] = cor[on]; bar = tubo & ~costas & garganta; cor = np.where((o > .72)[..., None], GE, GL); q[bar] = cor[bar]
    falta = tubo & ~velho & ~on & ~bar; q[falta] = np.where(costas[falta][:, None], M, GL); faixa = on | (falta & costas); borda = faixa & ndi.binary_dilation(tubo & costas & ~faixa, iterations=2); linha = tubo & (np.abs(o - .12) < .035) & (s > .55); fora = tubo & ndi.binary_dilation(~tubo, iterations=4) & (s > .5) & (d < 6); q[borda | linha | fora] = TINTA
    h, mh, (dx, dy) = R.cabeca(k, j); ha = np.array(h); dl = R.lado(j, m.shape); x0, y0, x1, y1 = R.GOLA[j]; yy, xx = np.mgrid[:640, :640]; ao = ((xx - x0) * (x1 - x0) + (yy - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2); r, g, b = (ha[..., i].astype(int) for i in range(3)); ouro = (np.abs(dl) < 40) & (ao > -.16) & (ao < 1.12) & (r > g) & (g > b + 8) & (r - b > 60) & (r > (168 if k == 'ent' else 90)) & (r - b > (84 if k == 'ent' else 60)); lab, n0 = ndi.label(ndi.binary_dilation(ouro, iterations=2)); tam = np.bincount(lab.ravel()); tam[0] = 0; ouro &= np.isin(lab, np.nonzero(tam > 420)[0]); mh = mh & ~ndi.binary_dilation(ouro, iterations=5)
    antes = R.cabeca(k, j)[1]
    if k not in ('dragao', 'saporei', 'ent'): verm = (r > g * 2) & (b > g * .8) & (r > 38) & (dl > -40) & (dl < 60) & (ao > -.2) & (ao < 1.15); mh &= ~ndi.binary_dilation(ndi.binary_opening(verm, iterations=2), iterations=4)
    lab, n = ndi.label(mh); c = np.bincount(lab.ravel()); c[0] = 0; mh = np.isin(lab, np.nonzero(c > 700)[0]); furo = antes & ~mh & ndi.binary_erosion(ndi.binary_closing(mh, iterations=14), iterations=3) & (dl > 26); mh |= furo; t = R.Tela(); t.poe(q, np.ones((640, 640), bool), 200, 115); t.poe(ha, mh, 200 + dx, 115 + dy); f = t.a[115 - SOBE:115 - SOBE + 640, 200:840].copy(); nada = ~t.m[115 - SOBE:115 - SOBE + 640, 200:840]; f[nada] = (218, 208, 246); return Image.fromarray(f)
def pedido(k):
    a, b = PELE[k]
    return (f"Finish the picture of image 1. The head stays exactly as it is, in the same place, size, colours and expression.{GUARDA.get(k, '')} The long S-curved serpent neck is still a rough sketch: the flat coloured patches on it are unfinished. "
            f"Paint the neck now as one single living creature with the head, in the same hand-pixeled 16-bit art style, brush language, pixel density and thin dark navy outlines as the head, with volume and light coming from the upper left. "
            f"The flat patches become {a}. Right behind the head they join completely and flow into the head with no border, and lower down they break up into separate pieces between the dark wine diamond scales, exactly where the sketch has them. "
            f"The coloured belly plates near the head become {b}, and they change softly into the white nacre plates lower down. The lower half of the neck stays dark wine-red diamond scales and white nacre, exactly as in image 1, with the same wine colour. "
            f"There is no golden collar and no necklace. The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no shadow, no frame and no lines. No text.")
if __name__ == '__main__':
    arg = sys.argv[2:] if sys.argv[1] == 'guia' else sys.argv[3:]; ks = arg[0].split(',') if arg and arg[0] else list(PELE); js = arg[1].split(',') if len(arg) > 1 else ['calmo', 'bote']
    if sys.argv[1] == 'guia': [guia(k, j).save(f'chf/ref/tia-{k}-{j}.png') for k in ks for j in js]
    else: json.dump({f'tia-{k}-{j}': dict(cru=1, w=640, h=640, n=8, refs=[f'chf/ref/tia-{k}-{j}.png'], p=pedido(k)) for k in ks for j in js}, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print(len(ks) * len(js))
