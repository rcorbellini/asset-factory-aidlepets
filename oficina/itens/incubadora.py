"""a chocadeira em duas peças da mesma pintura: o armário com o ninho, já sem o vidro, e a redoma transparente. As duas saem na mesma grade, então uma cai
em cima da outra sem conta. `separa(k)` devolve as peças e os pontos (o ninho, a frente da palha, a lamparina, a asa da manivela e onde a redoma pousa).
uso: incubadora.py PROVA.png"""
import sys; sys.path.insert(0, 'itens')
from icone import *
F = 'r202/chocadeira_3.png'
CX, CY = 283, 293                      # o meio da boca do armário
NINHO, BOCA = (124, 42), (134, 46)     # os raios da palha e da boca
GRANDE, PEQUENA = 4.4, 7.95            # quantos pixels da pintura cabem num da tela: na abertura e na cena
LAMPADA, ASA, PE, FRENTE = (296, 427, 36), (423, 355, 452, 427), 321, 306
PALHA = np.array([[46, 14, 40], [116, 48, 22], [196, 92, 20], [236, 148, 38], [250, 204, 68], [255, 240, 140]], float)


def mascaras():
    a = np.asarray(Image.open(F).convert('RGB')).copy(); H, W = a.shape[:2]; y, x = np.mgrid[:H, :W]; m = mascara(a, 70)
    h, s, v = hsv(np.dstack([a, np.full((H, W), 255, 'uint8')])); h = h * 360 if h.max() <= 1.01 else h
    m &= ~((x > 424) & (y > 430) & (h > 220) & (h < 330) & (s < .45) & (v > .5)); lab, n = ndi.label(m); t = np.bincount(lab.ravel()); t[0] = 0; m = np.isin(lab, np.nonzero(t > 120)[0]); m |= ndi.binary_fill_holes(m) & (y < 300)  # a sombra no chão sai, e a faixa do vidro que tem a cor do fundo fica
    curva = lambda rx, ry, sinal=1: CY + sinal * ry * np.sqrt(np.clip(1 - ((x - CX) / rx) ** 2, 0, None))
    redoma = m & (x >= 146) & (x <= 419) & (y <= curva(*BOCA)); boca = redoma & (y >= curva(*BOCA, -1)) & (abs(x - CX) < BOCA[0])
    palha = (h > 12) & (h < 62) & (s > .36) & (v > .3); tufo = redoma & palha & (y > 236) & (abs(x - CX) < NINHO[0] - 2); tufo = ndi.binary_closing(tufo, OITO, iterations=2) & redoma
    ninho = (redoma & (y >= curva(*NINHO, -1)) & (y <= curva(NINHO[0], BOCA[1] - 3)) & (abs(x - CX) < NINHO[0])) | tufo; lab, n = ndi.label(ninho); t = np.bincount(lab.ravel()); t[0] = 0; ninho = lab == t.argmax()
    b = a.astype(float).copy(); L = b @ LUZ; outro = ninho & ~palha; q = np.clip(np.digitize(L, [52, 92, 128, 160, 204]), 0, 5); b[outro] = PALHA[q][outro]; b[boca & ~ninho] = (40, 12, 44)
    return a, b.clip(0, 255).astype('uint8'), m, redoma, (m & ~redoma) | ninho | boca, ninho, (h, s, v)


def separa(k, cores=40):
    a, b, m, redoma, caixa, ninho, (h, s, v) = mascaras(); ys, xs = np.nonzero(m); w0, h0 = np.ptp(xs) + 1, np.ptp(ys) + 1; W, H = int(np.ceil(w0 / k)) + 2, int(np.ceil(h0 / k)) + 2; x0, y0 = xs.min() - (W * k - w0) / 2, ys.max() + 1 - (H - 1) * k
    def corta(img, modo='RGB'): q = Image.new(modo, (round(W * k), round(H * k))); q.paste(Image.fromarray(img), (-round(x0), -round(y0))); return q
    cobre = lambda q: np.asarray(corta((q * 255).astype('uint8'), 'L').resize((W, H), Image.BOX)) / 255
    miolo = ndi.binary_erosion(caixa, OITO, iterations=max(1, round(k * .3))); d = ndi.distance_transform_edt(~miolo, return_indices=True)[1]; cor = encolhe(corta(b[d[0], d[1]]), W, H).astype(float); al = cobre(caixa) > .45; c, _ = linha(cor, al)
    im = np.dstack([c.clip(0, 255).round().astype('uint8'), (al * 255).astype('uint8')]); paleta([im], cores, 6)
    # o vidro, por matéria: a linha de fora, a linha clara de dentro, o brilho, a faixa pálida, o véu, e o punho com o aro, que são cheios
    y, x = np.mgrid[:a.shape[0], :a.shape[1]]; L = a.astype(float) @ LUZ; punho = redoma & (y < 107) & (x > 240) & (x < 325) & ((s > .34) | (L < 90)); escuro = redoma & (L < 70) & ~punho & (y < 312) & ((x < 164) | (x > 402) | (y < 240)) & ~ninho; branco = redoma & (s < .12) & (L > 190) & ~punho
    brilho = redoma & (L > 236) & (y < 205) & (x < 245) & ~branco; faixa = redoma & ~punho & ~branco & ~brilho & ~ninho & (h > 8) & (h < 42) & (L > 150)
    K = [('punho', punho, None, 255), ('escuro', escuro, (58, 34, 88), 225), ('branco', branco, (240, 246, 255), 215), ('brilho', brilho, (255, 255, 244), 225), ('faixa', faixa, (255, 246, 236), 62), ('veu', redoma, (226, 226, 255), 30)]
    cob = [cobre(q) for _, q, _, _ in K]; dentro = cobre(redoma) > .45; r = np.zeros((H, W, 4), 'uint8'); feito = np.zeros((H, W), bool); cru = encolhe(corta(a), W, H)
    for (nome, _, tinta, alfa), q in zip(K, cob):
        p = dentro & ~feito & (q > {'punho': .45, 'escuro': .34, 'branco': .4, 'brilho': .5, 'faixa': .5, 'veu': -1}[nome]); r[p, :3] = cru[p] if tinta is None else tinta; r[p, 3] = alfa; feito |= p
    ox, oy = (lambda X: (X - x0) / k), (lambda Y: (Y - y0) / k)
    for i in range(W):  # o aro de ouro na beira de baixo do vidro, que só aparece quando ela sobe
        X = x0 + (i + .5) * k; u = (X - CX) / BOCA[0]
        if abs(u) < 1: j = round(oy(CY + BOCA[1] * (1 - u * u) ** .5) - .6); r[max(0, j - 1):j + 1, i] = [[250, 206, 92, 255], [150, 92, 30, 255]][-min(2, j + 1):]; r[j + 1:, i] = 0
    g = r.copy(); g[r[..., 3] < 255] = 0; paleta([g], 14, 6); r[r[..., 3] == 255] = g[r[..., 3] == 255]
    def caixa_de(q): Y, X = np.nonzero(q[..., 3]); return X.min(), Y.min(), X.max() + 1, Y.max() + 1
    A, B = caixa_de(im), caixa_de(r); px, py = (lambda X: round(ox(X)) - int(A[0])), (lambda Y: round(oy(Y)) - int(A[1]))
    P = {'ninho': [px(CX), py(PE)], 'beira': [px(CX), py(CY), round(NINHO[0] / k), round((FRENTE - CY) / k), round((CY + BOCA[1] - FRENTE) / k)], 'lampada': [px(LAMPADA[0]), py(LAMPADA[1]), round(LAMPADA[2] / k)], 'asa': [px(ASA[0]), py(ASA[1]), px(ASA[2]), py(ASA[3])], 'redoma': [int(B[0] - A[0]), int(B[1] - A[1])]}
    return im[A[1]:A[3], A[0]:A[2]], r[B[1]:B[3], B[0]:B[2]], P


if __name__ == '__main__':
    t = Image.new('RGB', (1500, 1000), '#8fa08c'); X = 10
    for k, z in ((GRANDE, 5), (PEQUENA, 7)):
        im, r, P = separa(k); print(k, im.shape, r.shape, P); h = im.shape[0] - P['redoma'][1]; w = im.shape[1]
        so = Image.fromarray(im); jun = Image.new('RGBA', (w, h)); jun.alpha_composite(so, (0, -P['redoma'][1])); jun.alpha_composite(Image.fromarray(r), (P['redoma'][0], 0))
        for q in (so, Image.fromarray(r), jun): q = q.resize((q.width * z, q.height * z), 0); t.paste(q, (X, 10 if z == 5 else 640), q); X += q.width + 20
        X = 10
    t.save(sys.argv[1])
