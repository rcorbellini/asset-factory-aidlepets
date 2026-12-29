"""a cabeça que já lutou, caída de olho fechado, com o pescoço que vira a cabeça: a pintura do pescoço calmo do mesmo filho, levada pela curva da pose caída, e a cabeça antiga sem a gola.
uso: caido.py guia [filhos] -> chf/ref/tia-<filho>-caido.png; caido.py pedidos pNN.json [filhos]"""
import sys, json, os; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import rainha_nova as R, passagem as T
from pescoco_guia import catmull
LINHA = [(150, 676), (166, 590), (190, 500), (228, 408), (282, 322), (350, 268), (420, 268), (462, 306)]; RAIO = [50, 49, 47, 45, 43, 42, 41, 40]
VELHO = [(0, 400), (0, 335), (20, 335), (60, 318), (58, 262), (72, 250), (98, 255), (145, 165), (180, 112), (225, 106), (268, 106), (270, 165), (264, 232), (238, 230), (236, 192), (216, 188), (196, 212), (168, 262), (174, 295), (158, 342), (140, 342), (124, 384), (124, 400)]  # o pescoço antigo, na régua de 400
CAIXA = dict(reigosma=(206, 100, 280, 170), dragao=(232, 112, 280, 230), kraken=(160, 132, 222, 226), ent=(226, 98, 262, 226), golem=(212, 108, 226, 190), mamute=(186, 120, 214, 262), grifo=(222, 112, 278, 190), avetrovao=(228, 116, 272, 222), escorpiao=(228, 114, 266, 232), devoradorrei=(222, 106, 272, 226), saporei=(206, 114, 250, 206), sombra=(200, 104, 246, 180))  # onde está a gola de cada um
ATE = dict(dragao=257, golem=219, grifo=217, avetrovao=233)  # até onde vai o pescoço antigo
ABAIXO = dict(avetrovao=lambda x, y: y > x - 236 + 100)  # a ponta da crista passa na frente da gola: só sai o ouro de baixo dela
def curva():
    c = catmull(LINHA); r = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(RAIO)), RAIO); d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))]); return c, r, n, s / s[-1]
def guia(k, ate=.9):
    f = R.TIA.get((k, 'calmo')) or f'r141/tia-{k}-calmo_1.png'; src = R.abre(f); ms = R.fina(src, 70); src = np.array(src); _, _, _, (cs, ns, rs, ss) = T.campo('calmo', (640, 640)); c, r, n, s = curva()
    yy, xx = np.mgrid[:640, :640]; p = np.stack([xx.ravel(), yy.ravel()], 1).astype(float); _, i = cKDTree(c).query(p); o = ((p - c[i]) * n[i]).sum(1) / r[i]; q = np.hypot(*(p - c[i]).T) / r[i]; j = np.searchsorted(ss, np.clip(s[i] * ate, 0, 1)).clip(0, len(ss) - 1)
    de = cs[j] + ns[j] * (o * rs[j])[:, None] + [0, T.SOBE]; X, Y = de[:, 0].round().astype(int).clip(0, 639), de[:, 1].round().astype(int).clip(0, 639); on = ((q < 1.22) & ms[Y, X] & (np.abs(o) < 1.2)).reshape(640, 640); a = np.full((640, 640, 3), (218, 208, 246), 'uint8'); a[on] = src[Y, X].reshape(640, 640, 3)[on]
    h = R.E.CABECAS[k][3]; im = R.E.arruma(h, R.abre(h)); m = R.cheia(k, R.fina(im, 70)); ha = np.array(im); cr, cg, cb = (ha[..., t].astype(int) for t in range(3)); x0, y0, x1, y1 = [v * 1.6 for v in CAIXA[k]]; cx = (xx > x0) & (xx < x1) & (yy > y0) & (yy < y1); cx &= ABAIXO[k](xx / 1.6, yy / 1.6) if k in ABAIXO else True
    ouro = (cr > cg) & (cg > cb + 8) & (cr - cb > (96 if k == 'ent' else 60)) & (cr > (150 if k == 'ent' else 84)); vinho = (cr > cg * 2) & (cb > cg * .8) & (cr > cb * 1.15) & (cr > 38); fora = cx & ouro
    if k not in ('dragao', 'saporei', 'grifo'): fora |= ndi.binary_opening(cx & vinho, iterations=2)
    g = Image.new('L', (640, 640)); ImageDraw.Draw(g).polygon([(x * 1.6, y * 1.6) for x, y in VELHO], fill=255); velho = (np.array(g) > 0) & (xx < (ATE[k] * 1.6 if k in ATE else x0 + 8)); mh = m & ~velho & ~ndi.binary_dilation(ndi.binary_opening(fora, iterations=1), iterations=5); mh = ndi.binary_opening(mh, iterations=2) | (mh & (xx > x1))
    lab, _ = ndi.label(mh); t = np.bincount(lab.ravel()); t[0] = 0; mh = lab == t.argmax(); mh |= m & ndi.binary_fill_holes(mh); a[mh] = ha[mh]; return Image.fromarray(a)
def pedido(k):
    a, b = T.PELE[k]
    return (f"Finish the picture of image 1. A long serpent neck comes up from the lower left, bends over and lets a tired sleeping head hang down on the right, with its eyes closed. The head stays exactly as it is, in the same place, size, colours and expression, with closed eyes.{T.GUARDA.get(k, '')} "
            f"The neck stays in the same place with the same curve, width and colours: dark wine-red diamond scales and white nacre belly plates at the bottom, and near the head {a}. The only thing to finish is the join: the neck and the head are one single living creature, so the skin of the neck flows into the back of the head with no border, no gap, no golden collar and no ring. "
            f"Everything in the same hand-pixeled 16-bit art style, brush language, pixel density and thin dark navy outlines as the head. The background stays one plain flat pale lavender colour exactly as in image 1, empty, with no floor, no shadow, no frame and no lines. No text.")
if __name__ == '__main__':
    arg = sys.argv[2:] if sys.argv[1] == 'guia' else sys.argv[3:]; ks = arg[0].split(',') if arg else list(T.PELE)
    if sys.argv[1] == 'guia': [guia(k).save(f'chf/ref/tia-{k}-caido.png') for k in ks]
    else: json.dump({f'tia-{k}-caido': dict(cru=1, w=640, h=640, n=8, refs=[f'chf/ref/tia-{k}-caido.png'], p=pedido(k)) for k in ks}, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1); print(len(ks))
