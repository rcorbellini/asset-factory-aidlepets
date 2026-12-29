"""a folha de escolha: três sementes de cada peça, já no ícone de 48, ampliadas. uso: escolha.py SAIDA pasta zoom chaves..."""
import sys; sys.path.insert(0, 'itens')
from icone import *
def folhas(saida, pasta, zoom, chaves, sementes=(1, 2, 3), pares=4, pedra=True, lado=48):
    c = lado * zoom; w = c * len(sementes) + 10; L = -(-len(chaves) // pares); t = Image.new('RGB', (pares * w, L * (c + 14)), '#12131f'); d = ImageDraw.Draw(t); els = ['brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha', '']
    for i, k in enumerate(chaves):
        x, y = i % pares * w, i // pares * (c + 14); d.text((x + 2, y + c + 1), k, fill='#e8eaff')
        for j, s in enumerate(sementes):
            f = f'{pasta}/{k}_{s}.png'
            if not os.path.exists(f): continue
            try: im = icone(f, lado, pedra=pedra); im = encaixa(im, els[(i + j) % 7]) if pedra else im
            except Exception as e: print(k, s, e); continue
            d.rectangle((x + j * c, y, x + j * c + c - 2, y + c - 1), fill='#3a3f6b'); q = Image.fromarray(im).resize((c, c), Image.NEAREST); t.paste(q, (x + j * c, y), q)
    t.save(saida); print(t.size)
if __name__ == '__main__': folhas(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:])
