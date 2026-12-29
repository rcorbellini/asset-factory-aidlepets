"""o boneco pronto para a página: uma imagem por idade (as camadas empilhadas) e os ossos em json.
As camadas, de cima para baixo: a pele, os pesos dela (vermelho: o osso + 1, vezes 8; verde: o vizinho + 1, vezes 8; azul: quanto é do osso),
a pele de trás e o osso dela. O canto do quadro dos pesos leva a marca (8, 16, 24): quem lê confere antes de usar."""
import sys, os; sys.path.insert(0, os.path.expanduser('~/gerador-cenarios/pet'))
import numpy as np
from ossos import *
def camadas(Q):
    H, W = Q['H'], Q['W']; al = Q['al']; q = np.zeros((H, W, 4), 'uint8'); q[al, :3] = Q['cor'][al]; q[al, 3] = 255
    p = np.zeros((H, W, 4), 'uint8'); p[..., 3] = 255; p[al, 0] = (Q['um'][al] + 1) * 8; p[al, 1] = (Q['dois'][al] + 1) * 8; p[al, 2] = (Q['peso'][al] * 255).round()
    f = Q['fundo'].copy(); r = np.zeros((H, W, 4), 'uint8'); r[..., 3] = 255; g = Q['fum'] >= 0; r[g, 0] = (Q['fum'][g] + 1) * 8
    p[0, 0] = (8, 16, 24, 255); return [q, p, f, r]
def cabeca(Q):
    """os pixels do rosto: a peça da cabeça (no bloco, a metade de cima)"""
    n = {o.nome: i for i, o in enumerate(Q['ossos'])}; i = n.get('head', 0); m = Q['al'] & (Q['um'] == i)
    return m if m.any() else Q['al'] & (Q['um'] == 0)
def rosto(Q, corpo):
    """onde fica a boca (entre os dois olhos, abaixo deles) e o bico ou o focinho: o ponto mais à frente do rosto"""
    ol = Q['olhos']; m = cabeca(Q); yy, xx = np.nonzero(m)
    if not ol: c = [xx.mean() + 1, np.quantile(yy, .7)]; return c, [xx.max(), c[1]]
    a = ol[0]; b = ol[1] if len(ol) > 1 else (a[0] + a[2] * 1.6, *a[1:]); x = a[0] * .35 + b[0] * .65; y = max(a[1], b[1]) + a[3] * 1.3
    y = min(y, yy.max() - 1); f = m & (np.indices(m.shape)[0] > a[1] + a[3] * .3) & (np.indices(m.shape)[0] < a[1] + a[3] * 2.4); fy, fx = np.nonzero(f if f.any() else m); j = fx.max(); return [x, y], [j, fy[fx >= j - 1].mean()]
def ficha(Q, corpo='', extra=None):
    O = Q['ossos']; n = {o.nome: i for i, o in enumerate(O)}; v = lambda x: round(float(x), 1); ys, xs = np.nonzero(Q['al']); boca, bico = rosto(Q, corpo)
    return {**base(Q, O, n, v), 'caixa': [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], 'boca': [v(boca[0] + .5), v(boca[1] + .5)], 'bico': [v(bico[0] + 1), v(bico[1] + .5)], **(extra or {})}
def base(Q, O, n, v):
    return dict(w=Q['W'], h=Q['H'], pe=[v(Q['pe'][0]), v(Q['pe'][1])], tinta='#%02x%02x%02x' % tuple(int(x) for x in np.clip(Q['tinta'] * .62, 0, 255)),
                ossos=[[o.nome, n.get(o.pai, -1), v(o.a[0] + .5), v(o.a[1] + .5), v(o.b[0] + .5), v(o.b[1] + .5), o.z] for o in O], olhos=[[v(x + .5), v(y + .5), v(w), v(h)] for x, y, w, h in Q['olhos']])
def imagem(Q): return Image.fromarray(np.concatenate(camadas(Q)))
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); J = json.load(open(f'{out}/bonecos.json')) if os.path.exists(f'{out}/bonecos.json') else {}
    AJ = json.load(open(os.path.expanduser('~/gerador-cenarios/pet/ajustes.json')))
    for a in sys.argv[2:]:
        nome, p, L, corpo, idade = a.split(':'); aj = AJ.get(nome, {}) or AJ.get(nome.split('.')[0], {}) if idade == 'adulto' else AJ.get(nome, {})
        Q = mestre(p, L, corpo, idade, ajuste=aj.get('ajuste', ())); imagem(Q).save(f'{out}/{nome}.png'); J[nome] = dict(ficha(Q, corpo, aj.get('ficha')), corpo=corpo)
        print(nome, (Q['W'], Q['H']), int(Q['al'].sum()), ' '.join(o.nome for o in Q['ossos']), '| olhos', len(Q['olhos']))
    json.dump(J, open(f'{out}/bonecos.json', 'w')); print(len(J), os.path.getsize(f'{out}/bonecos.json'))
