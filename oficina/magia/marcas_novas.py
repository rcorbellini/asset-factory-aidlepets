"""os sinais novos do que fica em quem levou (29/12/2026): a cruz da cura partida, que não fecha (`sinal-corte`, em dois quadros), e o talho da ferida que soma (`sinal-talho`). Entram numa
prateleira nova no fim de habilidades.png, e as peças de antes não mudam um pixel. uso: marcas_novas.py PASTA_DE_docs/cenas/magias [--ver SAIDA]"""
import sys, json
from pathlib import Path
exec(open('magia/habilidades.py').read().split("E = json.load(open('magia/habilidades.json'))")[0])
N = {
 'sinal-corte': {'arq': 'r252/feridas_1.png', 'n': 5, 'quadros': [1], 'px': 16, 'alto': 1, 'abre': 1},
 'sinal-talho': {'arq': 'r252/feridas_3.png', 'n': 5, 'quadros': [3], 'px': 11, 'alto': 1, 'corte': 1},
}
V = {  # as outras ideias, só para comparar
 'mordida': {'arq': 'r252/feridas_1.png', 'n': 5, 'quadros': [2], 'px': 17, 'alto': 1}, 'mordida-2': {'arq': 'r252/feridas_2.png', 'n': 5, 'quadros': [2], 'px': 17, 'alto': 1},
 'mordida-3': {'arq': 'r252/feridas_3.png', 'n': 5, 'quadros': [2], 'px': 17, 'alto': 1}, 'olho': {'arq': 'r252/feridas-b_2.png', 'n': 4, 'quadros': [0], 'px': 15, 'alto': 1},
 'olho-1': {'arq': 'r252/feridas_1.png', 'n': 5, 'quadros': [0], 'px': 17, 'alto': 1}, 'partido': {'arq': 'r252/feridas-b_2.png', 'n': 4, 'quadros': [2], 'px': 17, 'alto': 1},
}
def tira(nome, e):
    a, ms = ache({k: v for k, v in e.items() if k != 'corte'}); m = ms[e['quadros'][0]]; ys, xs = np.nonzero(m); k = (np.ptp(ys) + 1) / e['px']; q, at = quadro(a, m, k, k, 'meio'); paleta([q], 32, 6)
    if e.get('corte'): q = talho(q); at = [-round(q.shape[1] / 2), -round(q.shape[0] / 2)]
    if e.get('abre'): return [(q, at), (abre(q), [at[0] - 1, at[1]])]
    return [(q, at)]
def talho(q):
    """o talho com a beira escura em volta e o fio claro no meio: lê em qualquer pelo, até no vermelho"""
    al = np.pad(q[..., 3] > 0, 1); cruz = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]); fora = ndi.binary_dilation(al, cruz) & ~al; o = np.zeros((*al.shape, 4), 'uint8'); o[fora] = [58, 4, 16, 255]; o[al] = [208, 42, 56, 255]
    for y in range(2, al.shape[0] - 3): xs = np.nonzero(al[y])[0]; o[y, xs[len(xs) // 2]] = [255, 190, 180, 255]
    return o
def abre(q):
    """as duas metades um pixel mais longe uma da outra, com o roxo no vão"""
    al = q[..., 3] > 0; r, g, b = (q[..., i].astype(int) for i in range(3)); roxo = al & (r > g + 24) & (b > g + 24); h, w = al.shape; o = np.zeros((h, w + 2, 4), 'uint8')
    for y in range(h):
        xs = np.nonzero(roxo[y])[0]; meio = int(round(xs.mean())) if len(xs) else w // 2
        o[y, :meio + 1] = q[y, :meio + 1]; o[y, meio + 2:] = q[y, meio:]; o[y, meio + 1] = q[y, meio] if al[y, meio] else [0, 0, 0, 0]
        dir_ = q[y, meio:].copy(); o[y, meio + 2:meio + 2 + len(dir_)] = dir_
    return o
if '--ver' in sys.argv:
    z = 8; todos = {**N, **V}; T = Image.new('RGB', (len(todos) * 170, 190), '#c8b48a')
    for i, (nome, e) in enumerate(todos.items()):
        for j, (q, at) in enumerate(tira(nome, e)): im = Image.fromarray(q); zz = z - 4 * bool(e.get('abre')); g = im.resize((im.width * zz, im.height * zz), 0); T.paste(g, (i * 170 + 4 + j * 84, 4), g); T.paste(im.resize((im.width * 2, im.height * 2), 0), (i * 170 + 70 + j * 44, 150), im.resize((im.width * 2, im.height * 2), 0)); print(nome, im.size)
    T.save(sys.argv[sys.argv.index('--ver') + 1]); sys.exit()
SAI = Path(sys.argv[1]); f = SAI / 'receita.json'; J = json.loads(f.read_text()); im = Image.open(SAI / 'habilidades.png').convert('RGBA'); H = J['habilidades']
for k in N: H.pop(k, None)
alto = max(y + h for qs in H.values() for _, y, _, h, *_ in qs); velho = im.crop((0, 0, im.width, alto)); ps = [(k, q, at) for k, e in N.items() for q, at in tira(k, e)]
novo = Image.new('RGBA', (im.width, alto + 1 + max(q.shape[0] for _, q, _ in ps))); novo.paste(velho, (0, 0)); x = 0
for k, q, at in ps: novo.paste(Image.fromarray(q), (x, alto + 1)); H.setdefault(k, []).append([x, alto + 1, q.shape[1], q.shape[0], *at]); x += q.shape[1] + 1
novo.save(SAI / 'habilidades.png', optimize=True); J['habilidades'] = dict(sorted(H.items())); f.write_text(json.dumps(J, ensure_ascii=False, indent=1) + '\n'); print(novo.size, {k: H[k] for k in N})
