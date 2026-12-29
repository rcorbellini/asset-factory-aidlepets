"""salas_final.py: das pinturas escolhidas para as salas do jogo: conserta, reduz para 480 x 216, acerta o tom e recorta as camadas"""
from salas6 import *
from reduz import reduz
import json
D = '/home/rcorbellini/aidlepets-bosque/docs/cenas/expedicao/'; S = '/tmp/claude-1000/s/905935378736/scratchpad/'
TIPO = {k: d for d, ks in {'trilha': 'placa tronco riacho grota amoreira toca clareira oco', 'ruinas': 'escada ponte colunas caida portal cripta figueira guardiao', 'ilha': 'pier mar ondas rochedo noite chegada coqueiral caranguejos gruta fogueira conchas cristal ninho'}.items() for k in ks.split()}
lum = lambda a: a @ np.array([.3, .59, .11])
def caixa(x0, y0, x1, y1): return (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
def maior(m, ponto=None):
    lab, n = ndi.label(m, np.ones((3, 3))); c = np.bincount(lab.ravel(), minlength=n + 1); c[0] = 0; return lab == (lab[ponto[1], ponto[0]] if ponto else c.argmax())
def suja(a, m, n=1):  # leva a borda da camada até o contorno escuro da pintura
    return m | (ndi.binary_dilation(m, iterations=n * 2) & (lum(a) < 62))
def canto_ruinas(a, x0, x1, y0=236):  # a samambaia do canto, pela cor
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; l = lum(a); z = caixa(x0, y0, x1, H)
    m = z & (((b > r + 6) & (l < 118)) | (l < 40) | ((g > r + 10) & (b > r - 14) & (l < 112))); m = ndi.binary_closing(m, iterations=2); o = ndi.binary_opening(m, np.ones((5, 5))); return ndi.binary_fill_holes(maior(ndi.binary_dilation(o, iterations=4, mask=m)))
def canto_ilha(a, x0, x1, y0, lim=138):  # as folhas do canto por cima da areia
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; l = lum(a); z = caixa(x0, y0, x1, H); m = z & ((l < lim) | (g > r + 8)); m = ndi.binary_closing(m, iterations=1); return ndi.binary_fill_holes(maior(m))
def luzinhas(a, fora=()):  # os pontos de luz da pintura: o miolo quente e claro
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = (r > 232) & (g > 150) & (b < 150) & (r - b > 90); lab, n = ndi.label(m, np.ones((3, 3))); out = []
    for i, bx in enumerate(ndi.find_objects(lab), 1):
        y, x = bx; w, h = x.stop - x.start, y.stop - y.start
        if (lab[bx] == i).sum() >= 12 and w < 26 and h < 26:
            c = [round((x.start + x.stop) / 4), round((y.start + y.stop) / 4)]
            if not any(x0 <= c[0] * 2 < x1 and y0 <= c[1] * 2 < y1 for x0, y0, x1, y1 in fora) and all(abs(c[0] - q[0]) + abs(c[1] - q[1]) > 8 for q in out): out.append(c)
    return out
_tom = None
def tom_bosque(p, k=.5, fora=None):  # puxa a média e o contraste de cada cor para os do Bosque
    global _tom
    if _tom is None: b = np.array(Image.open('/home/rcorbellini/aidlepets-bosque/docs/cenas/bosque/pintura.png').convert('RGB')).astype(float).reshape(-1, 3); _tom = b.mean(0), b.std(0)
    q = p[~fora] if fora is not None else p.reshape(-1, 3); m, s = q.mean(0), q.std(0); t = (p - m) * (_tom[1] / s) + _tom[0]; return np.clip(p * (1 - k) + t * k, 0, 255)
def grava(nome, a, frente=(), agua=None, mexe=(), luzes=None, coisas=(), tom=None, fora_luz=(), retoque=None):
    """frente: (máscara, pé em px, como, solta); mexe: (máscara, movimento, a cada quantos quadros, extras)"""
    small = reduz(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), 480, 216, 170, 70)
    if tom: small = reduz(Image.fromarray(tom(np.array(small).astype(float)).astype('uint8')), 480, 216, 200, 40)
    if retoque: q = np.array(small).astype(float); retoque(q); small = Image.fromarray(np.clip(q, 0, 255).astype('uint8'))
    lay = np.zeros((216, 480), 'uint8'); rec = {}; n = 1; ficha = lambda m: m[1::2, 1::2]
    def poe(m):
        nonlocal n; lay[ficha(m)] = n; n += 1; return [n - 1]
    if agua is not None: rec['water'] = [{'layers': poe(agua)}]
    if mexe: rec['moves'] = [{'layers': poe(m), 'move': k, 'every': e, **x} for m, k, e, x in mexe]
    if frente: rec['front'] = [{'layers': poe(m), 'foot': pe, **({'as': como} if como else {}), **({'loose': True} if solta else {})} for m, pe, como, solta in frente]
    rec['lights'] = luzinhas(a, fora_luz) if luzes is None else luzes; rec['things'] = [list(c) for c in coisas if 114 <= c[2] <= 164]
    os.makedirs(D + nome, exist_ok=True); small.save(D + nome + '/pintura.png', optimize=True); Image.fromarray(lay).save(D + nome + '/camadas.png', optimize=True)
    linhas = [f' {json.dumps(k)}: ' + ('[' + ', '.join(json.dumps(v, ensure_ascii=False) for v in rec[k]) + ']') for k in rec]; open(D + nome + '/receita.json', 'w').write('{\n' + ',\n'.join(linhas) + '\n}\n')
    prova = np.array(small).astype(float); cores = [(255, 60, 60), (60, 160, 255), (255, 220, 40), (190, 60, 255), (60, 255, 120), (255, 140, 40)]
    for i in range(1, n): m = lay == i; e = m & ~ndi.binary_erosion(m); prova[m] = prova[m] * .72 + np.array(cores[i % 6]) * .28; prova[e] = cores[i % 6]
    for x, y in rec['lights']: prova[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = (255, 0, 255)
    os.makedirs('prova', exist_ok=True); Image.fromarray(prova.astype('uint8')).resize((960, 432), 0).save(f'prova/{nome}.png'); print(nome, small.getcolors(99999).__len__(), 'cores', rec['lights'], flush=True)
SALAS = {}
def sala(f): SALAS[f.__name__] = f; return f
if __name__ == '__main__':
    import salas_trilha, salas_ruinas, salas_ilha
