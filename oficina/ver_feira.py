"""ver_feira.py SAIDA niveis...: a Feira com as bancas novas no chão, para acertar o tom"""
import sys; sys.path.insert(0, '.')
from monta_bancas import *
import colorsys
ORIG = Image.open('/home/rcorbellini/aidlepets-bosque/docs/cenas/feira/pintura.png').convert('RGB'); BASE = Image.open('corte/feiraChao_71.png').convert('RGB')
PES = {'quitanda': (94, 217), 'boticario': (285, 217), 'ferreiro': (94, 401), 'atelie': (284, 401)}
def tom(im, sat=.82, roxo=(.93, .9, 1.02), gama=1.08):
    """puxa a peça para o tom da cena: menos saturada, com a sombra roxa"""
    a = np.array(im).astype(float); c = a[..., :3] / 255; l = (c @ [.3, .59, .11])[..., None]
    c = l + (c - l) * sat; k = np.clip(1 - l * 1.3, 0, 1); c = c * (1 - k * (1 - np.array(roxo))); c = np.clip(c, 0, 1) ** gama
    sombra = np.array([.115, .085, .235]); c = c * (1 - .16 * (1 - l) ** 2) + sombra * .16 * (1 - l) ** 2
    a[..., :3] = np.clip(c, 0, 1) * 255; return Image.fromarray(a.round().astype('uint8'))
def sombra(cv, x, y, w):  # a sombra no chão, para a direita e para baixo, na cor da sombra da praça
    a = np.array(cv).astype(float); H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; rng = np.random.default_rng(7); borda = np.interp(np.arange(H), np.arange(0, H, 3), rng.integers(-3, 4, len(np.arange(0, H, 3))))[:, None]
    m = (yy > y - 34) & (yy < y + 12) & (xx > x - w + 6 + borda) & (xx < x + w + 14 + borda - np.abs(yy - (y - 10)) * .25) & (yy < y + 12 - np.abs(xx - x - 8) * .05)
    a[m] = a[m] * [.74, .70, .86]; return Image.fromarray(a.round().astype('uint8'))
if __name__ == '__main__':
    P = pecas(); telas = [ORIG.convert('RGBA')]
    for lv in map(int, sys.argv[2:]):
        cv = BASE.copy()
        for k, (x, y) in PES.items(): cv = sombra(cv, x, y, 36 if lv < 3 else 42)
        cv = cv.convert('RGBA')
        for k, (x, y) in PES.items(): b = tom(desenha(k, lv, P)); cv.alpha_composite(b, (x - 64, y - 114)) if x >= 64 else None
        telas.append(cv)
    im = Image.new('RGB', (len(telas) * 380, 600))
    for i, q in enumerate(telas): im.paste(q.convert('RGB'), (i * 380, 0))
    im.save(sys.argv[1])
