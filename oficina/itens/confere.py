"""uma família inteira nos dois tamanhos, em três fundos de carta, para ver se cada coisa se lê. uso: confere.py SAIDA.png familia [zoom] [colunas]"""
import sys; sys.path.insert(0, 'itens')
from icone import *
D = os.path.expanduser('~/aidlepets-bichinhos/docs/cenas/itens'); R = json.load(open(f'{D}/receita.json'))['folhas']
def casas(fam):
    f = R[fam]; out = []
    for i, k in enumerate(f['chaves']):
        q = []
        for l, s in zip(f['lados'], ('', '-p')): a = np.asarray(Image.open(f'{D}/{fam}{s}.png').convert('RGBA')); c = f['colunas']; q.append(a[i // c * l:i // c * l + l, i % c * l:i % c * l + l])
        out.append((k, q))
    return out
if __name__ == '__main__':
    fam = sys.argv[2]; z = int((sys.argv[3:] or [3])[0]); cols = int((sys.argv[4:] or [5])[0]); L = casas(fam); g, p = R[fam]['lados']; w = (g + p + 4) * z + 8; h = g * z + 14; t = Image.new('RGB', (cols * w, -(-len(L) // cols) * h), '#12131f'); d = ImageDraw.Draw(t); fundos = ('#f7edd6', '#23344a', '#8b9a86')
    for i, (k, (a, b)) in enumerate(L):
        x, y = i % cols * w, i // cols * h; d.rectangle((x, y, x + w - 6, y + g * z), fill=fundos[(i // cols + i) % 3])
        for im, dx, dy in ((a, 0, 0), (b, g + 2, 0)): q = Image.fromarray(encaixa(im, 'mare')); q = q.resize((q.width * z, q.height * z), 0); t.paste(q, (x + dx * z, y + dy * z), q)
        d.text((x + 2, y + g * z + 1), k, fill='#e8eaff')
    t.save(sys.argv[1]); print(t.size, len(L))
