"""do tamanho da pintura para o pixel do jogo: as poses de um chefão na mesma paleta, cada uma numa célula com o pé no mesmo lugar. uso: monta.py CHAVES
saída: chf/jogo/<chave>.png (6 colunas x 2 linhas: a e b c d r / as cinco feridas e a extra) e chf/jogo/<chave>.json (a célula e o pé)"""
import sys, os, json; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from corta import encolhe, contorno, paleta, franja, hsv, TINTA
from limpa import mascara, arquivo
from escolhas import POSES
from fichas import ESC
PE = 530
TOPO = 24  # linhas livres em cima: a pose que sobe para pisar no chão não dá a volta pela beira
ORDEM = [['a', 'e', 'b', 'c', 'd', 'r'], ['f', 'fe', 'fb', 'fc', 'fd', 'x']]
def reduz(im, m, k, cheio=.42, linha=.72):
    a = np.array(im); bg = np.median(a[:10].reshape(-1, 3), 0); d = ndi.distance_transform_edt(~m, return_indices=True)[1]; a = a[d[0], d[1]]
    W, H = round(im.width / k), round(im.height / k); c = encolhe(Image.fromarray(a), W, H); al = np.array(Image.fromarray(m.astype('uint8') * 255).resize((W, H), Image.BOX)) > 255 * cheio
    q = np.dstack([c, al.astype('uint8') * 255]); q = franja(q, bg, 1, True); v = q[..., 3] > 0
    viz = ndi.convolve(v.astype(int), np.ones((3, 3), int), mode='constant') - v; v &= viz >= 2; lab, n = ndi.label(v, np.ones((3, 3))); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; v &= np.isin(lab, np.nonzero(t >= 5)[0]); q[..., 3] = v * 255
    q = contorno(q, linha); v = q[..., 3] > 0; L = q[..., :3] @ np.array([.3, .59, .11]); p = np.pad(v, 1); beira = v & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])  # o pontinho claro perdido na linha de fora vira linha
    soma = ndi.convolve(np.where(v, L, 0), np.ones((3, 3)), mode='constant') - L * v; n = ndi.convolve(v.astype(int), np.ones((3, 3), int), mode='constant') - v; solto = beira & (L > 105) & (soma / np.maximum(1, n) < L * .62); q[solto, :3] = TINTA
    return q
def largura(k): m = mascara(k, 'a')[1]; x = np.nonzero(m.any(0))[0]; return x.max() - x.min() + 1
RARAS = {'sombra': 22}  # quem tem o olho de outra cor em poucos pontos guarda mais cores raras
def todas(k, n=54, raras=10):
    raras = RARAS.get(k, raras)
    esc = largura(k) / ESC[k][2]; out = {}
    for p in ['a', *POSES.get(k, {})]:
        im, m = mascara(k, p); q = reduz(im, m, esc); out[p] = np.vstack([np.zeros((TOPO, *q.shape[1:]), q.dtype), q])
    pe = round(PE / esc) + TOPO
    if not ESC[k][3]:  # quem pisa no chão pisa sempre na mesma linha
        for p, q in out.items(): out[p] = np.roll(q, pe - 1 - int(np.nonzero(q[..., 3].any(1))[0].max()), 0)
    ajusta(k, out, pe); paleta(list(out.values()), n, raras); return esc, out
def olho_deitado(q, pe, cx, cy, rx, ry, vermelho=False):
    """o olho do polvo: a pupila é uma barra deitada"""
    H, W = q.shape[:2]; X, Y = W // 2 + cx, pe + cy; c = q[..., :3].astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]; ouro = (r > 140) & (g > 90) & (b < 150) & (r - b > 50); yy, xx = np.mgrid[:H, :W]; dentro = ((xx - X) / (rx + 1.5)) ** 2 + ((yy - Y) / (ry + 1.5)) ** 2 <= 1
    fora = ~(ouro & dentro); d = ndi.distance_transform_edt(fora, return_indices=True)[1]; olho = ((xx - X) / rx) ** 2 + ((yy - Y) / ry) ** 2 <= 1; tampa = ndi.binary_dilation(ouro & dentro, iterations=2) & olho; q[tampa, :3] = q[d[0], d[1]][tampa][:, :3]
    p = (np.abs(yy - Y - 1) <= 1) & (np.abs(xx - X - 1) <= rx * .55) | ((yy == Y + 1) & (np.abs(xx - X - 1) <= rx * .55 + 1)); p &= tampa; q[p, :3] = (150, 24, 30) if vermelho else TINTA; q[(yy == Y - 1) & (np.abs(xx - X + 3) <= 1) & tampa, :3] = (255, 246, 214)
def inclina(q, pe, d=4, solo=.34):  # o corpo pende para um lado: o pé fica, e cada faixa de cima escorrega um pouco mais
    ys = np.nonzero(q[..., 3].any(1))[0]; y0, y1 = ys.min(), pe; o = q.copy()
    for y in range(y0, y1): f = max(0, ((y1 - y) / (y1 - y0) - solo) / (1 - solo)); o[y] = np.roll(q[y], round(d * f ** 1.15), 0)
    return o
INCLINA = {'ent': dict(e=('a', 4), fe=('f', 4))}
def ajusta(k, out, pe):
    for p, (de, d) in INCLINA.get(k, {}).items():
        if p not in out and de in out: out[p] = inclina(out[de], pe, d)
    if k == 'kraken':
        for p, q in out.items():
            if p == 'r': continue
            c = q[..., :3].astype(float); L = c @ [.3, .59, .11]; sat = (c.max(2) - c.min(2)) / np.maximum(1, c.max(2)); yy = np.mgrid[:q.shape[0], :q.shape[1]][0]; v = q[..., 3] > 0
            azul = v & (c[..., 2] > c[..., 0] + 30) & (c[..., 2] > c[..., 1] + 10) & (L < 110); agua = ndi.binary_dilation(azul, iterations=3)
            espuma = v & (L > 175) & (sat < .3) & agua & (yy > pe - 17); q[espuma, :3] = (126, 164, 218)  # a espuma branca piscava de uma pose para a outra
            if p[0] == 'f':  # ferido ele desbota, mas a pele continua lilás
                cinza = v & (sat < .2) & (L > 70) & ~agua; q[cinza, :3] = (c[cinza] * np.array([.86, .74, .99])).round().astype('uint8')
        for p, o in dict(a=(22, -77, 9, 8), b=(21, -77, 9, 8), c=(19, -78, 9, 8), e=(28, -76, 9, 8), d=(23, -77, 9, 9)).items(): olho_deitado(out[p], pe, *o)
def folha(k):
    esc, qs = todas(k); falta = []
    for p in ['e', 'b', 'c', 'd', 'r', 'f', 'fe', 'fb', 'fc', 'fd']:  # a pose que ainda não foi pintada usa a mais parecida, para a página já rodar
        if p not in qs: qs[p] = qs[p[-1]] if len(p) > 1 and p[-1] in 'ebcd' else qs['a']; falta.append(p)
    pe = round(PE / esc) + TOPO; base = max(np.nonzero(q[..., 3].any(1))[0].max() for q in qs.values()) + 1; W0 = next(iter(qs.values())).shape[1]; meio = W0 // 2
    y0 = min(np.nonzero(q[..., 3].any(1))[0].min() for q in qs.values()); r = max(max(meio - np.nonzero(q[..., 3].any(0))[0].min(), np.nonzero(q[..., 3].any(0))[0].max() + 1 - meio) for q in qs.values()); r, y0, base = int(r), int(y0), int(base); W, H = 2 * r + 2, base - y0 + 2
    cv = Image.new('RGBA', (W * 6, H * 2))
    for j, linha in enumerate(ORDEM):
        for i, p in enumerate(linha):
            if p not in qs: continue
            q = qs[p][y0:base]; x0 = meio - r; q = q[:, max(0, x0):meio + r]; cv.paste(Image.fromarray(q), (i * W + 1 + max(0, -x0), j * H + 1))
    os.makedirs('chf/jogo', exist_ok=True); cv.save(f'chf/jogo/{k}.png'); json.dump(dict(celula=[W, H], pe=[r + 1, pe - y0 + 1], k=round(esc, 3)), open(f'chf/jogo/{k}.json', 'w')); print(k, 'k', round(esc, 2), 'célula', (W, H), 'pé', (r + 1, pe - y0 + 1), 'falta', ' '.join(falta), 'cores', len({tuple(c) for q in qs.values() for c in q[q[..., 3] > 0][:, :3]}))
def ver(k, z=3):
    im = Image.open(f'chf/jogo/{k}.png'); bg = Image.new('RGBA', im.size, (96, 112, 88, 255)); bg.alpha_composite(im); bg.resize((im.width * z, im.height * z), 0).convert('RGB').save('chf/jogo/ver.png')
if __name__ == '__main__':
    for k in sys.argv[1].split(','): folha(k)
    ver(sys.argv[1].split(',')[0], int(sys.argv[2]) if len(sys.argv) > 2 else 2)
