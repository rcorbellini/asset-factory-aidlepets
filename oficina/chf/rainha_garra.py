"""o golpe da garra, com o corpo de cada humor e o braço esticado da pintura em que ela bate, e o cansaço ferido. Saem com a máscara no alfa, em chf/ref/bate*.png e cansada-ferida.png"""
import sys; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import rainha_nova as R
GARRA = dict(calma='r137/garra-calma_2.png', furia='r137/garra-furia_2.png', ferida='r137/garra-ferida_2.png')
ANTES = [(400, 246), (440, 246), (478, 300), (512, 350), (535, 395), (531, 425), (514, 446), (532, 505), (527, 522), (517, 548), (507, 562), (470, 568), (440, 562), (402, 540), (396, 522), (406, 498), (416, 470), (421, 430), (420, 380), (408, 330)]  # onde estava o braço pousado
BRACO = [(402, 258), (420, 258), (442, 275), (454, 302), (484, 335), (504, 355), (524, 375), (540, 405), (544, 428), (554, 430), (566, 465), (580, 490), (597, 510), (606, 530), (631, 558), (632, 615), (622, 626), (576, 626), (548, 620), (550, 608), (566, 580), (566, 562), (554, 532), (548, 526), (538, 522), (528, 524), (515, 545), (500, 566), (494, 556), (500, 540), (500, 500), (506, 482), (494, 455), (468, 427), (455, 392), (448, 380), (424, 367), (412, 347), (404, 300)]
ROSTO = [(332, 100), (440, 100), (446, 240), (396, 242), (352, 216), (332, 180)]
def poli(ps): g = Image.new('L', (640, 640)); ImageDraw.Draw(g).polygon(ps, fill=255); return np.array(g) > 0
def junta(humor):
    base, mb = R.corpo(humor); base = np.array(base).astype(float); g = R.abre(GARRA[humor]); mg = R.fina(g, 40); g = np.array(g).astype(float); fundo = np.median(base[:8].reshape(-1, 3), 0)
    if humor == 'furia':  # a enroscada debaixo do braço ganha a brasa da fúria, linha por linha
        d = np.array([(base[y, 335:392] - g[y, 335:392]).mean(0) if y > 520 else (base[y, 535:570] - g[y, 535:570]).mean(0) * .5 for y in range(640)]); d = ndi.gaussian_filter1d(d, 5, axis=0); arco = np.zeros((640, 640), bool); arco[424:612, 396:560] = True; arco &= mg & ~poli(BRACO); g[arco] = (g + d[:, None])[arco].clip(0, 255)
    g[~mg] = fundo; base[~mb] = fundo; dura = poli(ANTES) | (poli(BRACO) & mg) | (poli(ROSTO) if humor == 'calma' else False); w = ndi.gaussian_filter(dura.astype(float), 3); braco = ndi.binary_dilation(poli(BRACO) & mg, iterations=1); w[braco & mg] = 1; w = np.where(mb & mg & ~braco, w, dura); a = base * (1 - w[..., None]) + g * w[..., None]; m = np.where(dura, mg, mb)
    lab, n = ndi.label(m); c = np.bincount(lab.ravel()); c[0] = 0; m &= np.isin(lab, np.nonzero(c > 900)[0])
    out = Image.fromarray(np.dstack([a.round().clip(0, 255).astype('uint8'), m.astype('uint8') * 255]), 'RGBA'); out.save('chf/ref/bate.png' if humor == 'calma' else f'chf/ref/bate-{humor}.png'); return out
def cansaco():  # ferida e de cabeça baixa: o corpo da ferida com a cabeça da cansada
    (a, ma), (b, mb) = R.corpo('ferida'), R.corpo('cansada'); on = poli([(318, 100), (470, 100), (470, 262), (396, 262), (372, 236), (346, 214), (326, 190)]); w = np.where(ma & mb, ndi.gaussian_filter(on.astype(float), 2), on)[..., None]; out = Image.fromarray(np.dstack([(np.array(a) * (1 - w) + np.array(b) * w).round().astype('uint8'), np.where(on, mb, ma).astype('uint8') * 255]), 'RGBA'); out.save('chf/ref/cansada-ferida.png'); return out
if __name__ == '__main__':
    os = [junta(h) for h in GARRA] + [cansaco()]; z = Image.new('RGBA', (2560, 640), (104, 126, 92, 255)); [z.alpha_composite(o, (i * 640, 0)) for i, o in enumerate(os)]; z.convert('RGB').save(sys.argv[1])
