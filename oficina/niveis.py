"""niveis.py: os 40 visuais finais. Cada nível parte de uma célula pintada e leva peças de outras células, para nada do que cada nível trazia se perder.
Caixas em (x0, u0, x1, u1): x a partir do meio, u para cima a partir do pé, em pixels da arte"""
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from corta_niveis import celula, cruas, janela, folha10
S = '/tmp/claude-1000/s/905935378736/scratchpad/'
W, H, PE = 132, 128, 14; X, Y = W // 2, H - PE
def cx(b): x0, u0, x1, u1 = b; return slice(max(0, Y - u1), min(H, Y - u0 + 1)), slice(max(0, X + x0), min(W, X + x1 + 1))
# por nível: de que folha vem; t = tira o chão que ficou preso; f = força (o que o recorte comeu); a = apaga tudo; p = peças de outras células (folha, nível, caixa, dx, du, atrás?)
PLQ = ('A72', 4, (-9, 79, 9, 89))  # a plaquinha de madeira da quitanda
PLB = ('C72', 1, (-9, 71, 9, 86))
PLF = ('A73', 4, (-10, 77, 11, 95))
FORJA = ('A73', 3, (34, 0, 57, 48), 0, 0, 0, dict(f=[(41, 14, 53, 30)]))  # a mesma fornalha do nível 3 em diante
SF = [(39, -4, 60, 40), (44, 38, 60, 50)]
N = {
 'quitanda': [
  dict(b='C72'),
  dict(b='A71', a=[(-12, 73, 12, 90)], p=[(*PLQ, 0, -7)]),
  dict(b='A71', a=[(-13, 81, 13, 100)], p=[(*PLQ, 0, 1)]),
  dict(b='A72'), dict(b='C72'), dict(b='C71'),
  dict(b='A72', a=[(31, -4, 56, 40)], p=[('A72', 8, (31, 0, 54, 30), 0, 0)]),
  dict(b='A72', a=[(-20, -10, 20, -6)]),
  dict(b='A71', t=[(30, 0, 38, 40), (-38, 0, -30, 40)]), dict(b='A71', t=[(29, 0, 36, 40), (-38, 0, -29, 30)])],
 'boticario': [
  dict(b='C72', a=[(28, -4, 56, 18)]), dict(b='A73', p=[(*PLB, 0, 0)]), dict(b='C72'), dict(b='C71'), dict(b='C72'), dict(b='B72'),
  dict(b='A73', t=[(33, 12, 47, 36)], p=[('B72', 6, (-7, 15, 7, 22), 0, 0)]),
  dict(b='C72', t=[(33, 12, 47, 36)], a=[(-22, -10, 22, -5), (-44, 38, -33, 58), (33, 38, 44, 58)], p=[('A73', 7, (-42, 38, -33, 58), 0, 0), ('A73', 7, (33, 38, 42, 58), 0, 0), ('B72', 6, (-7, 15, 7, 22), 0, 0)]),
  dict(b='A71', p=[('B72', 6, (-22, 19, -11, 36), 0, 0), ('C71', 9, (-18, -8, 18, 0), 0, 0)]), dict(b='A71', t=[(-66, 14, -26, 52)], p=[('B72', 6, (-22, 19, -11, 36), 0, 0), ('C71', 9, (-18, -8, 18, 0), 0, -1)])],
 'atelie': [
  dict(b='C71', a=[(-60, -4, -28, 26)], t=[(-24, 20, 23, 55)]), dict(b='A71', f=[(-50, 9, -30, 24)]),
  dict(b='A71', a=[(-56, -4, -34, 20)], p=[('A71', 2, (-50, 0, -30, 24), -4, 0, 0, dict(f=[(-50, 9, -30, 24)]))]),
  dict(b='C71', a=[(-54, -4, -34, 30)], p=[('B71', 5, (-50, 0, -33, 28), 0, 0)]), dict(b='B71'), dict(b='B71'),
  dict(b='A71', a=[(-56, -6, -32, 40)], p=[('C71', 6, (-58, 0, -31, 40), 0, 0), ('B71', 5, (5, 19, 22, 37), 8, 0)]),
  dict(b='B72', f=[(-42, 38, -33, 58), (33, 38, 42, 58)], a=[(-22, -10, 22, -6)]), dict(b='B71', F=[(36, 0, 50, 12)]),
  dict(b='A71', p=[('B71', 10, (-60, 0, -44, 40), 0, 0), ('B71', 10, (36, 14, 54, 38), 0, 0)])],
 'ferreiro': [
  dict(b='C72', F=[(14, 22, 16, 41)], f=[(-24, 20, -8, 31)]), dict(b='A71', a=[(-14, 73, 14, 90)], p=[(*PLF, 0, -5)]),
  dict(b='A73', a=[(-14, 79, 14, 106)], f=[(41, 14, 53, 30)], p=[(*PLF, 0, 1)]), dict(b='A73', a=SF, p=[FORJA]), dict(b='B72', a=SF, p=[FORJA]), dict(b='C71', a=[(-40, 78, -5, 84), *SF], p=[FORJA]), dict(b='A73', a=SF, p=[FORJA]), dict(b='A72', a=SF, p=[FORJA]),
  dict(b='A71', a=SF, p=[FORJA, ('A71', 10, (-20, -11, 20, 0), 0, 0)]), dict(b='A71', a=SF, t=[(32, 8, 48, 46)], p=[FORJA])],
}
def corpo(key, seed, lv, spec=None):
    """(banca RGBA, sombra) com os retoques da célula"""
    spec = spec or {}; b, sm = celula(key, seed, lv); a, _, _ = folha10(key, seed); liso, som, halo, m = (janela(v, lv) for v in cruas(key, seed)); rgb = janela(a, lv); al = b[..., 3] > 0
    # a lona: cada fileira do toldo é cheia, do contorno da esquerda ao da direita
    for y in range(Y - 104, Y - 57):
        q = np.nonzero(al[y, X - 46:X + 47])[0]
        if len(q) >= 44: al[y, X - 46 + q.min():X - 46 + q.max() + 1] = True
    for c in spec.get('f', ()):  # força: tudo o que não é o chão claro, e o miolo fechado
        s = cx(c); q = ~(liso[s] & (m[s] > .93)); q = ndi.binary_fill_holes(q); al[s] |= q
    for c in spec.get('F', ()): al[cx(c)] = True
    for c in spec.get('t', ()):  # tira: o chão, a sombra e o clarão
        s = cx(c); al[s] &= ~(liso[s] | (som[s] & (m[s] > .5)) | (halo[s] & (m[s] > .8)))
    for c in spec.get('a', ()): al[cx(c)] = False
    # a beira clara que sobrou do fundo
    for _ in range(2):
        beira = al & ndi.binary_dilation(~al); al &= ~(beira & (liso | (halo & (m > .86))) & (rgb.astype(int).min(2) > 120))
    lab, n = ndi.label(al, np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=n + 1); al &= c[lab] >= 12
    out = np.dstack([rgb, al.astype('uint8') * 255]); sm = sm & ~al; lab, n = ndi.label(sm); 
    if n: c = np.bincount(lab.ravel(), minlength=n + 1); c[0] = 0; sm = lab == c.argmax()
    return out, sm
def peca(key, seed, lv, box, spec=None):
    b, _ = corpo(key, seed, lv, spec); q = b[cx(box)].copy(); return q
def nivel(key, lv):
    r = N[key][lv - 1]; b, sm = corpo(key, r['b'], lv, r); im = Image.new('RGBA', (W, H)); base = Image.fromarray(b)
    def poe(p):
        k2, (sd, l2, box, dx, du) = (p[0], p[1:6]) if isinstance(p[0], str) and p[0] in N else (key, p[:5]); q = Image.fromarray(peca(k2, sd, l2, box, p[6] if len(p) > 6 and isinstance(p[6], dict) else None)); im.alpha_composite(q, (max(0, X + box[0] + dx), max(0, Y - box[3] - du)))
    for p in r.get('atras', ()): poe(p)
    im.alpha_composite(base)
    for p in r.get('p', ()): poe(p)
    return im, sm
def ver(key, z=3, niveis=range(1, 11), cor=(96, 128, 104)):
    cv = Image.new('RGB', (5 * W * z, ((len(niveis) + 4) // 5) * H * z), cor); d = ImageDraw.Draw(cv)
    for i, lv in enumerate(niveis):
        b, sm = nivel(key, lv); q = np.zeros((H, W, 4), 'uint8'); q[sm] = (52, 40, 110, 92); im = Image.fromarray(q); im.alpha_composite(b); im = Image.alpha_composite(Image.new('RGBA', im.size, (*cor, 255)), im).convert('RGB').resize((W * z, H * z), Image.NEAREST)
        x0, y0 = i % 5 * W * z, i // 5 * H * z; cv.paste(im, (x0, y0))
        for v in range(-60, 61, 10): d.line((x0 + (X + v) * z, y0, x0 + (X + v) * z, y0 + (6 if v % 20 else 12)), fill=(255, 255, 0))
        for u in range(0, 111, 10): d.line((x0, y0 + (Y - u) * z, x0 + (6 if u % 20 else 12), y0 + (Y - u) * z), fill=(255, 255, 0))
        d.line((x0, y0, x0, y0 + H * z), fill=(0, 0, 0)); d.text((x0 + 14, y0 + 2), f'{lv} {N[key][lv - 1]["b"]}', fill=(255, 255, 255))
    return cv
if __name__ == '__main__':
    for k in sys.argv[1].split(','): ver(k).save(S + f'niv-{k}.png')
