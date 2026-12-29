"""Os três que voltaram a ser quem eram (28/12/2026): os mapas da Bibi e do Jougofix acertados à mão, e o pano do pé da gema em ouro."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
def poli(tam, *ps):
    im = Image.new('1', tam); d = ImageDraw.Draw(im)
    for p in ps: d.polygon(p, fill=1)
    return np.asarray(im)
V, M, B, C, G, Y, P, A = (255, 0, 0), (255, 0, 255), (255, 255, 255), (0, 255, 255), (0, 200, 0), (255, 255, 0), (128, 0, 255), (0, 90, 255)
# a Bibi
a = np.asarray(Image.open('r186/bibi-mapa_1.png').convert('RGB')).copy(); t = (a.shape[1], a.shape[0]); fig = a.max(2) > 60; r, g, b = [a[..., i].astype(int) for i in range(3)]
verm = (r > 180) & (g < 70) & (b < 70); branco = (r > 235) & (g > 235) & (b > 235)
perto = poli(t, [(132, 184), (240, 180), (305, 222), (338, 262), (338, 322), (322, 318), (300, 352), (290, 408), (246, 408), (234, 376), (176, 384), (150, 330), (126, 300), (146, 240)]); longe = poli(t, [(492, 236), (520, 200), (556, 186), (574, 192), (568, 240), (590, 282), (574, 340), (566, 376), (520, 356), (540, 320), (524, 262), (508, 240)])
a[(perto | longe) & fig & ~verm & ~branco] = M
frente = poli(t, [(276, 430), (290, 396), (312, 384), (336, 392), (346, 412), (336, 446), (334, 478), (346, 512), (340, 528), (296, 530), (280, 505), (274, 470)]); a[frente & fig & ~((b > 200) & (g > 200) & (r < 80))] = A
creme = fig & (r > 220) & (g > 210) & (b > 120) & (b < 240); a[creme] = G
for cx, cy, w, h in ((406, 288, 72, 72), (514, 272, 30, 66)): a[((np.indices(r.shape)[1] - cx) / (w / 2)) ** 2 + ((np.indices(r.shape)[0] - cy) / (h / 2)) ** 2 <= 1] = B  # o olho inteiro
Image.fromarray(a).save('pet/m/bibi-dragao.png')
# o Jougofix
im = np.asarray(Image.open('r185/jougofix-a_2.png').convert('RGB')).copy(); a = np.asarray(Image.open('r186/jougofix-mapa_1.png').convert('RGB')).copy(); fig = a.max(2) > 60; r, g, b = [a[..., i].astype(int) for i in range(3)]; Yy, Xx = np.indices(r.shape)
ciano = (b > 200) & (g > 200) & (r < 90); azul = (b > 120) & (g < 130) & (r < 100); rosa = (r > 200) & (b > 120) & (g < 90) & ~((Xx > 236) & (Xx < 384) & (Yy < 262))
gema = poli(t, [(120, 150), (240, 150), (244, 60), (300, 40), (368, 80), (380, 150), (440, 140), (470, 150), (462, 232), (400, 236), (384, 246), (340, 262), (300, 266), (244, 256), (236, 242), (160, 244)]) & ~rosa
anel = ciano & poli(t, [(214, 220), (410, 215), (410, 236), (372, 244), (346, 268), (334, 312), (214, 312)])
viseira = poli(t, [(330, 336), (334, 288), (350, 260), (376, 242), (412, 229), (452, 230), (488, 245), (513, 262), (526, 290), (516, 280), (480, 272), (440, 280), (400, 297), (376, 317), (360, 345), (357, 376), (344, 364), (334, 348)]) & ~rosa & ~azul
corpo = fig & ~ciano & ~azul & ~rosa & ~((r > 180) & (g < 80) & (b < 80)) & ~((r > 235) & (g > 235) & (b > 235))
a[corpo] = G; a[gema & fig] = P; a[anel & ~gema] = G; a[viseira & fig] = V
a[azul & poli(t, [(319, 400), (350, 400), (350, 470), (331, 470), (325, 432)])] = G; a[azul & poli(t, [(342, 515), (372, 515), (372, 540), (342, 540)])] = G
Image.fromarray(a).save('pet/m/jougofix-lanterna.png')
creme = anel | (ndi.binary_dilation(anel, iterations=4) & ~gema); lum = im.astype(float) @ np.array([.3, .59, .11]) / 255; hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)
ouro = np.array([hx(c) for c in ('5a2c10', 'a45a1c', 'd98a2e', 'f0b050', 'ffe49a')]); q = np.clip((lum - .25) / .68, 0, 1) * 4; i0 = np.clip(q.astype(int), 0, 3); f = (q - i0)[..., None]; novo = ouro[i0] * (1 - f) + ouro[i0 + 1] * f
sat = (im.max(2).astype(int) - im.min(2)) / (im.max(2) + 1e-9); pinta = creme & (sat < .38) & (lum > .3); im[pinta] = novo[pinta].astype('uint8'); Image.fromarray(im).save('pet/m/jougofix-pintura.png')
o = Image.new('RGB', (1920, 640)); [o.paste(Image.open(f), (k * 640, 0)) for k, f in enumerate(('pet/m/bibi-dragao.png', 'pet/m/jougofix-lanterna.png', 'pet/m/jougofix-pintura.png'))]; o.save('/tmp/claude-1000/s/877454578875/scratchpad/pets/tres-mapas.png')
# a membrana das barbatanas da Bibi: do creme (a cor do cachecol) para a menta da pele dela
im = np.asarray(Image.open('r185/bibi-a_2.png').convert('RGB')).astype(float); m = np.asarray(Image.open('pet/m/bibi-dragao.png').convert('RGB')).astype(int); nad = (m[..., 0] > 200) & (m[..., 2] > 200) & (m[..., 1] < 80)
Yy, Xx = np.indices(nad.shape); nad &= ~((Xx > 310) & (Xx < 440) & (Yy < 212)); nad = ndi.binary_dilation(nad, iterations=3) & ~((Xx > 338) & (Xx < 500))
lum = im @ np.array([.3, .59, .11]) / 255; quente = (im[..., 0] > im[..., 2] - 30) & (im[..., 0] > 120) & (lum > .42)
R = [(.42, '1f8f96'), (.60, '3fb9b6'), (.76, '7fdccb'), (.90, 'c4f4dd'), (1.0, 'effff0')]; x = [a for a, _ in R]; tom = np.stack([np.interp(lum, x, [hx(h)[i] for _, h in R]) for i in range(3)], -1)
pinta = nad & quente & ~(ndi.binary_dilation(m.max(2) < 60, iterations=2) & (lum < .7) & (im[..., 0] > im[..., 1] + 40)); im[pinta] = tom[pinta]; Image.fromarray(im.clip(0, 255).astype('uint8')).save('pet/m/bibi-pintura.png')
# o filhote da Bibi: as barbatanas, a barriga e os pés no mapa
a = np.asarray(Image.open('r190/bibi-mapa_3.png').convert('RGB')).copy(); fig = a.max(2) > 60; r, g, b = [a[..., i].astype(int) for i in range(3)]; Yy, Xx = np.indices(r.shape)
ciano = (b > 180) & (g > 180) & (r < 110); a[ciano & (Yy > 262)] = M; a[fig & (r > 200) & (g > 170) & (b > 120) & (b < 240) & (Yy > 400)] = V
a[fig & (b > 90) & (r < 90) & (g < 130) & (Yy < 330)] = V  # as sobrancelhas
pes = poli(t, [(208, 498), (222, 488), (282, 492), (298, 506), (296, 560), (208, 560)], [(394, 506), (430, 486), (468, 480), (488, 520), (484, 546), (424, 548)]); a[pes & fig & ~((r > 235) & (g > 235))] = A
Image.fromarray(a).save('pet/m/bibi-filhote.png'); Image.fromarray(a).resize((480, 480), 0).save('/tmp/claude-1000/s/877454578875/scratchpad/pets/bibi-filhote-mapa.png')
