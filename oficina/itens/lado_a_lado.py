"""todos os únicos de um tipo lado a lado, em 48 (x4) e em 24 (x6 e no tamanho de verdade), com os candidatos juntos. uso: lado_a_lado.py SAIDA tipo:arq,rNNN/arq… (arq#{"cheia":true})"""
import sys; sys.path.insert(0, 'itens')
from itens_compara_base import *
def main():
    linhas = [a.partition(':')[::2] for a in sys.argv[2:]]; listas = []
    for t, fs in linhas: fs = [('' if i == 0 else 'r') + f for i, f in enumerate(fs.split(',r'))]; listas.append([(c, True) for c in fs] + [(c, False) for c in VIZ[t]])
    w, h = 200, 48 * 4 + 24 * 6 + 24 + 20; T = Image.new('RGB', (w * max(map(len, listas)), h * len(listas)), '#12131f'); d = ImageDraw.Draw(T)
    for j, l in enumerate(listas):
        for i, (c, n) in enumerate(l):
            x, y = i * w, j * h; a, b = (novo(c, 48), novo(c, 24)) if n else (velho(c, 48), velho(c, 24)); d.rectangle((x, y, x + w - 6, y + h - 16), fill='#d99a28')
            for im, z, yy in ((a, 4, 0), (b, 6, 194), (b, 1, 194 + 146)): q = im.resize((im.width * z, im.height * z), 0); T.paste(q, (x + (194 - q.width) // 2, y + yy), q)
            d.text((x + 2, y + h - 14), c[:32], fill='#fff')
    T.save(sys.argv[1]); print(T.size)
main()
