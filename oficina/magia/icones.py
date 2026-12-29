"""os ícones das habilidades: acha o desenho em cima do fundo liso, recorta para ele encher o ladrilho e reduz para 48, 38 e 24.
uso: icones.py [chave…]  (sem chave, todos). Escreve docs/cenas/magias/icones.png (ladrilhos) e glifos.png (o desenho solto, com contorno, do que sobe na luta)"""
import sys, os; sys.path.insert(0, 'magia')
from corta import *
import json
from pathlib import Path
SAI = Path.home() / 'aidlepets-bichinhos/docs/cenas/magias'
G = json.load(open('magia/icones-galhos.json')); E = json.load(open('magia/icones.json'))
COR = dict(golpe='#a3482f', tanque='#2b664f', arcano='#59459d', suporte='#266376', brasa='#8a2a1c', mare='#24508c', folha='#2c6a38', raio='#3a4488', sombra='#4a2a78', rocha='#6a5240', neutro='#7a6a2c')
GALHO = {k: g for g, ks in G.items() for k in ks} | {'poder-' + e: e for e in ('brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha', 'neutro')}
LADOS = (48, 38, 24); rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def arquivo(k): s = E.get(k, {}).get('s', 1); p = E.get(k, {}).get('r') or ('r230' if k.startswith('poder-') else 'r229'); return f'{p}/{k}_{s}.png'
def sujeito(k):
    """o fundo é o que se alcança da beira por cores do tom do fundo (mais claro, mais escuro ou com um pouco de luz), e o contorno escuro segura"""
    o = E.get(k, {}); a = np.asarray(Image.open(arquivo(k)).convert('RGB')).astype(float); H, W = a.shape[:2]; b = round(W * o.get('beira', .13)); anel = np.zeros((H, W), bool); anel[b:-b, b:-b] = True; anel[b + 14:-b - 14, b + 14:-b - 14] = False
    base = np.median(a[anel], 0); f = a.mean(2) / max(1, base.mean()); tom = np.abs(a - base[None, None] * f[..., None]).max(2); liso = (tom < o.get('tom', 26)) & (f > o.get('escuro', .52)) & (f < o.get('claro', 1.6)); liso[:b] = liso[-b:] = True; liso[:, :b] = liso[:, -b:] = True
    lab, n = ndi.label(ndi.binary_opening(liso, iterations=1) | (liso & ~np.pad(np.ones((H - 2 * b, W - 2 * b), bool), b))); m = lab != lab[2, 2]; m = ndi.binary_opening(m, OITO, iterations=1)
    lab, n = ndi.label(m, OITO); t = np.bincount(lab.ravel(), minlength=n + 1); t[0] = 0; m = np.isin(lab, np.nonzero(t >= max(o.get('min', 60), t.max() * .004))[0])
    for x0, y0, x1, y1 in o.get('tira', []): m[round(y0 * H):round(y1 * H), round(x0 * W):round(x1 * W)] = False
    return a, m
def fundo(cor, n):
    """o ladrilho: a cor do galho em cinco tons, clara no meio e em cima à esquerda, com a passagem em xadrez, e a beira escura"""
    y, x = np.mgrid[0:n, 0:n]; u, v = (x + .5) / n - .42, (y + .5) / n - .4; q = 1.18 - (u * u + v * v) * 1.75 + (((x + y) % 2) - .5) * .045; i = np.clip(np.round((q - .45) / .75 * 4), 0, 4).astype(int); c = rgb(cor); tons = np.stack([c * .5 + np.array([6, 4, 16]), c * .66 + np.array([4, 3, 10]), c * .84, c, c * 1.13 + np.array([10, 9, 4])]); return np.clip(tons[i], 0, 255).astype('uint8')
def peca(k, n, cheio=.88):
    """o desenho reduzido a caber em n (alfa duro)"""
    o = E.get(k, {}); a, m = sujeito(k); ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; lado = max(x1 - x0, y1 - y0); kk = lado / (n * o.get('cheio', cheio)); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    dd = ndi.distance_transform_edt(~m, return_indices=True)[1]; c = a[dd[0], dd[1]].astype('uint8'); L = round(n * kk); X, Y = round(cx - L / 2), round(cy - L / 2); q = np.zeros((L, L, 3), 'uint8'); mm = np.zeros((L, L), bool); sx0, sy0, sx1, sy1 = max(0, X), max(0, Y), min(a.shape[1], X + L), min(a.shape[0], Y + L)
    q[sy0 - Y:sy1 - Y, sx0 - X:sx1 - X] = c[sy0:sy1, sx0:sx1]; mm[sy0 - Y:sy1 - Y, sx0 - X:sx1 - X] = m[sy0:sy1, sx0:sx1]
    cor = np.clip(encolhe(Image.fromarray(q), n, n).astype(float) * o.get('luz', 1), 0, 255).astype('uint8'); al = np.asarray(Image.fromarray(mm.astype('uint8') * 255).resize((n, n), Image.BOX)) / 255 > .42; return np.dstack([cor, al.astype('uint8') * 255])
def ladrilho(k, n):
    q = peca(k, n); al = q[..., 3] > 0; bg = fundo(COR[GALHO[k]], n).astype(float); som = np.zeros((n, n), bool); d = max(1, n // 24); som[d:, d:] = al[:-d, :-d]; bg[som] *= .62; out = np.where(al[..., None], q[..., :3], bg.astype('uint8'))
    beira = (np.stack([~al, ~al], 0).all(0)) & (ndi.binary_dilation(al, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))); escuro = out[..., :3].astype(int).sum(2) < 150; out[beira & ~escuro] = (out[beira & ~escuro] * .42).astype('uint8'); return np.dstack([out, np.full((n, n), 255, 'uint8')])
def glifo(k, n=40):
    """o desenho solto, com um contorno escuro e um fio claro por fora: lê em qualquer chão"""
    q = peca(k, n - 4, .98); q = np.pad(q, ((2, 2), (2, 2), (0, 0))); al = q[..., 3] > 0; cruz = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]); um = ndi.binary_dilation(al, cruz); dois = ndi.binary_dilation(um, cruz); q[dois & ~um] = [255, 250, 236, 200]; q[um & ~al] = [26, 18, 34, 255]; return q
if __name__ == '__main__':
    ks = [k for ks in G.values() for k in ks] + ['poder-' + e for e in ('brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha', 'neutro')]
    if '--ver' in sys.argv:  # ver: icones.py --ver SAIDA chaves…
        out = sys.argv[sys.argv.index('--ver') + 1]; alvo = sys.argv[sys.argv.index('--ver') + 2:] or ks; C = 12; S = Image.new('RGB', (C * 116, -(-len(alvo) // C) * 122), '#fffaf0')
        from PIL import ImageDraw; d = ImageDraw.Draw(S)
        for i, k in enumerate(alvo):
            x, y = i % C * 116 + 4, i // C * 122 + 14; d.text((x, y - 13), k[:18], fill='#333')
            for n, dx, dy in ((48, 0, 0), (38, 52, 0), (24, 52, 42)): S.paste(Image.fromarray(ladrilho(k, n)).convert('RGB'), (x + dx, y + dy))
            g = Image.fromarray(glifo(k)); S.paste(Image.new('RGB', (44, 44), '#c8b48a'), (x, y + 52)); S.paste(g, (x + 2, y + 54), g)
        S.save(out); print(S.size); sys.exit()
    C = 16; fila = -(-len(ks) // C); T = Image.new('RGB', (C * LADOS[0], fila * sum(LADOS))); y = 0
    for n in LADOS:
        for i, k in enumerate(ks): T.paste(Image.fromarray(ladrilho(k, n)).convert('RGB'), (i % C * n, y + i // C * n))
        y += fila * n
    T = T.quantize(256, method=Image.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB'); T.save(SAI / 'icones.png', optimize=True)
    gs = ['furia', 'tiro', 'cambalhota', 'leque', 'meteoro', 'avatar', 'investida', 'brado', 'carapaca', 'casca_emprestada', 'abraco', 'compasso', 'chamado_volta'] + [k for k in ks if k.startswith('poder-')]; n = 40; T = Image.new('RGBA', (n * 10, n * -(-len(gs) // 10)))
    for i, k in enumerate(gs): T.paste(Image.fromarray(glifo(k, n)), (i % 10 * n, i // 10 * n))
    T.save(SAI / 'glifos.png', optimize=True)
    f = SAI / 'receita.json'; R = json.loads(f.read_text()); R['icones'] = {'chaves': ks, 'colunas': C, 'lados': list(LADOS)}; R['glifos'] = {'chaves': gs, 'colunas': 10, 'lado': n}; f.write_text(json.dumps(R, ensure_ascii=False, indent=1) + '\n'); print(len(ks), len(gs))
