"""a Rainha das Doze para o jogo: o corpo em cada humor (duas camadas: atrás e na frente do pescoço da fase) e as quatro poses do pescoço de cada filho.
uso: rainha_leva.py [filhos]  ->  chf/jogo/rainha/*.png, docs/cenas/chefes/rainha/ e a receita. Tudo no pixel do jogo, a partir do pé dela"""
import sys, os, json; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
from rainha_jogo import *
from rainha_prova import escuro, solto
import rainha_escolhas as E
REPO = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); PX, PY = round((130 + 333) / K), round((150 + 610) / K); KT = 4.0
def junta(*ls):
    cv = Image.new('RGBA', (ls[0].shape[1], ls[0].shape[0])); [cv.alpha_composite(Image.fromarray(l)) for l in ls]; return np.array(cv)
def humor(f, com=None):  # o corpo com os braços, e o que fica na frente do pescoço da fase: o arco de cá da enroscada e as mãos
    im = E.arruma(f, abre(f)); m = E.mascara(f, fina(im, 40)); A = arco(m.shape); yy = np.mgrid[:m.shape[0], :m.shape[1]][0]
    if com is None: return camada(im, m), camada(im, m & A)
    if com == 'dela':  # a pose que já tem os braços: na frente do pescoço ficam só o arco e a mão que crava
        from PIL import ImageDraw
        g = Image.new('L', im.size); ImageDraw.Draw(g).polygon(E.MAO, fill=255); return camada(im, m), camada(im, m & (A | (np.array(g) > 0)))
    bi, bm = bracos(com); return junta(camada(im, m), camada(bi, bm)), junta(camada(im, m & A), camada(bi, bm & (yy > 455)))
def joias(q, menos=()):  # cada joia da roda na cor de um filho; `menos` é a que o braço cobre
    for k, (x, y) in E.JOIAS.items():
        if k in menos: continue
        X, Y = (130 + x) / K, (150 + y) / K; c = [int(E.GEM[k][i:i + 2], 16) for i in (1, 3, 5)]
        for j in range(int(Y) - 5, int(Y) + 6):
            for i in range(int(X) - 5, int(X) + 6):
                if (i + .5 - X) ** 2 + (j + .5 - Y) ** 2 > 3.6 ** 2 or not q[j, i, 3]: continue
                l = float(q[j, i, :3] @ np.array([.3, .59, .11])) / 255
                if l < .17: continue
                t = min(1, max(0, (l - .17) / .6)); a = np.array(c) * (.45 + .55 * min(1, t * 1.5)); q[j, i, :3] = (a + (255 - a) * max(0, t - .72) * 2.6).clip(0, 255).round()
    return q
def celulas(linhas, pe):  # as peças numa folha de células iguais, todas com o pé no mesmo lugar
    ext = [0, 0, 0, 0]
    for l in linhas:
        for q, (px, py) in l:
            ys, xs = np.nonzero(q[..., 3]); ext = [max(ext[0], px - xs.min()), max(ext[1], xs.max() + 1 - px), max(ext[2], py - ys.min()), max(ext[3], ys.max() + 1 - py)]
    ext = [int(v) + 1 for v in ext]; W, H = ext[0] + ext[1], ext[2] + ext[3]; cv = Image.new('RGBA', (W * max(map(len, linhas)), H * len(linhas)))
    for j, l in enumerate(linhas):
        for i, (q, (px, py)) in enumerate(l): im = Image.fromarray(q); g = Image.new('RGBA', (W, H)); g.paste(im, (ext[0] - px, ext[2] - py)); cv.paste(g, (i * W, j * H))
    return cv, [W, H], [ext[0], ext[2]]
def corpo_folha():
    ls = []
    for nome in E.HUMORES:
        f, com = E.CORPO.get(nome) or E.CORPO['calma']; a, b = humor(f, com); ls.append([a, b])
    todos = [q for l in ls for q in l]; paleta(todos, 72, 14)
    for nome, l in zip(E.HUMORES, ls): joias(l[0], ['devoradorrei'] if nome == 'bate' else ())
    resto = [E.pousa(f) for f in E.RESTOS]
    if resto: paleta([q for q, _ in resto], 48, 8)
    return celulas([[(q, (PX, PY)) for q in l] for l in ls] + ([resto] if resto else []), None)
def filho_folha(k):
    c, b, tc, tx = E.CABECAS[k]; out = []
    for f in (c, b): p = abre(f); out.append((camada(p, E.mascara(f, fina(p, 70)), K, DX, DY), (PX, PY)))
    for f in (tc, tx): q, base = solto(f, KT); out.append((escuro(q, .8), base))
    paleta([q for q, _ in out], 56, 10); return celulas([out], None)
if __name__ == '__main__':
    os.makedirs(f'{REPO}/rainha', exist_ok=True); path = f'{REPO}/receita.json'; plano = json.load(open(path)); r = plano.get('rainha') or {}
    ks = sys.argv[1].split(',') if len(sys.argv) > 1 else list(E.CABECAS)
    if 'corpo' in ks or len(sys.argv) < 2:
        cv, cel, pe = corpo_folha(); cv.save(f'{REPO}/rainha/corpo.png'); r.update(anda='ondula', base=40, corpo=dict(celula=cel, pe=pe, humores=E.HUMORES, restos=len(E.RESTOS)), joias={k: [round((130 + x) / K) - PX, round((150 + y) / K) - PY] for k, (x, y) in E.JOIAS.items()}); print('corpo', cv.size, cel, pe)
    fs = r.setdefault('filhos', {})
    for k in ks:
        if k not in E.CABECAS: continue
        cv, cel, pe = filho_folha(k); cv.save(f'{REPO}/rainha/{k}.png'); fs[k] = dict(celula=cel, pe=pe, **E.PONTOS.get(k, E.PONTOS['dragao'])); print(k, cv.size, cel, pe)
    r['filhos'] = {k: fs[k] for k in sorted(fs)}; r['trono'] = E.TRONO; plano['rainha'] = r; open(path, 'w').write(json.dumps(plano, ensure_ascii=False, indent=1) + '\n')
