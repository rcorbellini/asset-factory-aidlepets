"""Uma peça solta (a asa da forma rara, a luva do cafuné) na grade do jogo. A da forma rara perde a linha de fora, que a página refaz em
volta do corpo inteiro; a dos cuidados fica com ela. uso: pecas.py raros|mimos DESTINO"""
import os, sys, json; sys.path.insert(0, os.path.expanduser('~/gerador-cenarios/pet')); os.chdir(os.path.expanduser('~/gerador-cenarios'))
import warnings; warnings.filterwarnings('ignore')
from ossos import *
# a pintura, o tamanho na grade (largura ou altura, em pixels da pintura: dois por unidade) e de onde ela nasce
RAROS = {
 'asas_chama': ('r163/raro-asas_chama_1.png', ('w', 40), 'baixo-direita'), 'asas_petala': ('r163/raro-asas_petala_1.png', ('w', 38), 'baixo-direita'), 'asas_raio': ('r163/raro-asas_raio_1.png', ('w', 40), 'baixo-direita'),
 'barbatanas': ('r163/raro-barbatanas_2.png', ('h', 32), 'baixo'), 'cauda_peixe': ('r163/raro-cauda_peixe_1.png', ('w', 31), 'baixo-direita'), 'casca': ('r163/raro-casca_2.png', ('w', 38), 'baixo'),
 'manto': ('r163/raro-manto_1.png', ('h', 40), 'alto-direita'), 'placas': ('r191/placas-a_1.png', ('w', 42), 'baixo'), 'punhos': ('r163/raro-punhos_2.png', ('w', 18), 'esquerda'),
}
# (a pintura, o tamanho, o recorte da pintura em px de 640, de ponta-cabeça)
MIMOS = {
 'mao': ('r178/mimo-mao2_1.png', ('w', 26), (0, 88, 640, 640), False), 'braco': ('r178/mimo-braco2_1.png', ('h', 31), None, False), 'manga': ('r173/mimo-braco_1.png', ('w', 34), None, False), 'pena': ('r173/mimo-pena_1.png', ('w', 26), None, False),
 'bola': ('r173/mimo-bola_2.png', ('w', 18), None, False), 'corda': ('r173/mimo-corda_1.png', ('w', 66), (46, 0, 640, 640), False), 'pote': ('r173/mimo-pote_2.png', ('w', 25), None, True), 'almofada': ('r173/mimo-almofada_1.png', ('w', 25), None, False), 'nuvem': ('r173/mimo-nuvem_2.png', ('w', 42), None, False),
}
RUMO = {'baixo-direita': (1, 1), 'baixo': (0, 1), 'alto-direita': (1, -1), 'esquerda': (-1, -.35), 'meio': (0, 0)}


def peca(pintura, lado, rumo, linha_fica=False, recorte=None):
    im = Image.open(pintura).convert('RGB'); m0 = fina(im)
    if recorte: im = im.crop(recorte); m0 = m0[recorte[1]:recorte[3], recorte[0]:recorte[2]]
    a = np.asarray(im).copy(); m = m0; lab, n = ndi.label(m, OITO); t = np.bincount(lab.ravel()); t[0] = 0; m = ndi.binary_fill_holes(ndi.binary_closing(np.pad(lab == t.argmax(), 12), OITO, iterations=9 if 'nuvem' in pintura else 1))[12:-12, 12:-12] if linha_fica else lab == t.argmax()
    ys, xs = np.nonzero(m); w0, h0 = np.ptp(xs) + 1, np.ptp(ys) + 1; k = (w0 if lado[0] == 'w' else h0) / lado[1]; x0, y0 = xs.min() - k, ys.min() - k; W, H = int(np.ceil(w0 / k + 2)), int(np.ceil(h0 / k + 2))
    def corta(img): q = Image.new('RGB', (round(W * k), round(H * k))); q.paste(Image.fromarray(img), (-round(x0), -round(y0))); return q
    miolo = ndi.binary_erosion(m, OITO, iterations=2); miolo |= m & ~ndi.binary_dilation(miolo, OITO, iterations=4); d = ndi.distance_transform_edt(~miolo, return_indices=True)[1]
    cor = encolhe(corta(a[d[0], d[1]]), W, H); cob = np.asarray(corta(np.repeat((m * 255).astype('uint8')[..., None], 3, 2)).convert('L').resize((W, H), Image.BOX)) / 255; al = liga(cob > .42, cob); L = cor @ LUZ
    p1 = np.pad(al, 1); beira = al & ~(p1[:-2, 1:-1] & p1[2:, 1:-1] & p1[1:-1, :-2] & p1[1:-1, 2:]); tinta = np.median(cor[beira & (L < 100)], 0) if (beira & (L < 100)).sum() > 6 else np.median(cor[al], 0) * .3
    if linha_fica:  # solta na cena: a linha de fora fecha em volta, de um pixel, na cor escura dela
        cor = cor.copy(); claro = beira & (L > 78); cor[claro] = cor[claro] * .35 + tinta * .65
    else:
        dl = np.where(al & ~beira, L, np.nan)
        with np.errstate(all='ignore'): viz = np.nanmax(np.stack([np.roll(dl, (dy, dx), (0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]), 0)
        al = al & ~(beira & (L < 96) & (np.nan_to_num(viz, nan=-1) > L + 16))
    lab, n = ndi.label(al, OITO); t = np.bincount(lab.ravel()); t[0] = 0; al = np.isin(lab, np.nonzero(t >= 4)[0]); ys, xs = np.nonzero(al); X0, Y0 = xs.min(), ys.min(); al, cor = al[Y0:ys.max() + 1, X0:xs.max() + 1], cor[Y0:ys.max() + 1, X0:xs.max() + 1]
    peca.quadro = (a, m, x0 + X0 * k, y0 + Y0 * k, k, al.shape)  # para a pintura inteira (raro_cheio)
    ys, xs = np.nonzero(al); u, v = RUMO[rumo]; s = xs * u + ys * v; q = s >= s.max() - 1.6
    raiz = [round(float(xs[q].mean()) + .5, 1), round(float(ys[q].mean()) + .5, 1)] if u or v else [al.shape[1] / 2, al.shape[0] / 2]
    return Image.fromarray(np.dstack([cor.clip(0, 255).astype('uint8'), (al * 255).astype('uint8')])), raiz


def raro_cheio(Z=8):
    """a mesma peça, na pintura inteira: Z pixels por pixel da cena, no mesmo quadro. Chame logo depois de `peca`"""
    a, m, x0, y0, k, (H, W) = peca.quadro; d = ndi.distance_transform_edt(~ndi.binary_erosion(m, iterations=2), return_indices=True)[1]; al = np.clip(ndi.gaussian_filter(ndi.binary_erosion(m).astype(float), .9) * 1.6 - .3, 0, 1)
    q = np.dstack([a[d[0], d[1]] * al[..., None], al * 255]).astype(float); g = np.meshgrid((np.arange(H * Z) + .5) / Z * k + y0 - .5, (np.arange(W * Z) + .5) / Z * k + x0 - .5, indexing='ij'); g = np.stack([ndi.map_coordinates(q[..., i], g, order=1, cval=0) for i in range(4)], -1); t = g[..., 3:] / 255
    return Image.fromarray(np.dstack([np.where(t > .004, g[..., :3] / np.maximum(t, .004), 0), g[..., 3]]).round().clip(0, 255).astype('uint8'))


def tranca(im):
    """a corda entre os dois nós é fina demais para a pintura: a trança é feita na grade, com a cor dela"""
    a = np.asarray(im).copy(); alt = [np.nonzero(a[:, x, 3])[0] for x in range(a.shape[1])]; esp = np.array([np.ptp(y) + 1 if len(y) else 0 for y in alt]); fino = np.nonzero(esp <= 5)[0]; x0, x1 = fino[fino > 6].min(), fino[fino < a.shape[1] - 7].max()
    y0 = int(round(np.median([alt[x].mean() for x in range(x0, x1)]))) - 2; T = {'o': (92, 56, 40), 'l': (250, 236, 204), 'm': (222, 190, 142), 's': (172, 128, 84)}
    linhas = ('oooo', 'llms', 'lmsl', 'msll', 'oooo')
    for x in range(x0, x1 + 1):
        a[:, x] = 0
        for j, l in enumerate(linhas): a[y0 + j, x] = (*T[l[(x - x0) % 4]], 255)
    return Image.fromarray(a)


def cabo(im):
    """o cabo da pena, que some na grade: mais quatro pixels na mesma diagonal"""
    a = np.asarray(im); H, W = a.shape[:2]; b = np.zeros((H + 4, W + 4, 4), 'uint8'); b[:H, :W] = a; x = np.nonzero(a[H - 1, :, 3])[0].max(); y = H - 1
    for i in range(1, 5):
        b[y + i, x + i] = (246, 226, 186, 255)
        for dx, dy in ((-1, 0), (0, 1)):
            if not b[min(H + 3, y + i + dy), x + i + dx, 3]: b[min(H + 3, y + i + dy), x + i + dx] = (122, 88, 72, 255)
    return Image.fromarray(b)


if __name__ == '__main__':
    qual, dest = sys.argv[1:3]; os.makedirs(dest, exist_ok=True); F = {}
    if qual == 'raros':
        for n, (p, lado, rumo) in RAROS.items(): im, raiz = peca(p, lado, rumo); im.save(f'{dest}/{n}.png', optimize=True); raro_cheio().save(f'{dest}/{n}-pintura.webp', quality=90, method=6, alpha_quality=90); F[n] = raiz; print(n, im.size, raiz)
    else:
        for n, (p, lado, recorte, vira) in MIMOS.items():
            im, _ = peca(p, lado, 'meio', True, recorte); im = im.transpose(Image.FLIP_TOP_BOTTOM) if vira else im; im = {'corda': tranca, 'pena': cabo}.get(n, lambda i: i)(im); im.save(f'{dest}/{n}.png', optimize=True); print(n, im.size)
    if qual == 'raros': open(f'{dest}/raiz.json', 'w').write(json.dumps(F, indent=1) + '\n')
