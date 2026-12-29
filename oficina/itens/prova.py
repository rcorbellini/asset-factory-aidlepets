"""a folha de prova: a pintura e o ícone de cada semente. uso: prova.py SAIDA pasta sementes chaves... """
import sys; sys.path.insert(0, 'itens')
from icone import *
from PIL import ImageFont
def prova(saida, pasta, sementes, chaves, col=6, S=150, lado=48, buraco=70):
    n = len(chaves); L = -(-n // col); w = S + lado * 2 + 6; t = Image.new('RGB', (col * w, L * (S * len(sementes) + 14)), '#12131f'); d = ImageDraw.Draw(t)
    for i, k in enumerate(chaves):
        x, y = i % col * w, i // col * (S * len(sementes) + 14); d.text((x + 2, y + S * len(sementes) + 1), k, fill='#e8eaff')
        for j, s in enumerate(sementes):
            f = f'{pasta}/{k}_{s}.png'
            if not os.path.exists(f): continue
            t.paste(Image.open(f).convert('RGB').resize((S, S), Image.LANCZOS), (x, y + j * S))
            try: im = Image.fromarray(encaixa(icone(f, lado, buraco=buraco), 'brasa'))
            except Exception as e: print(k, s, 'erro', e); continue
            d.rectangle((x + S + 2, y + j * S + 2, x + S + 2 + lado * 2 - 1, y + j * S + 2 + lado * 2 - 1), fill='#3a3f6b'); q = im.resize((lado * 2, lado * 2), Image.NEAREST); t.paste(q, (x + S + 2, y + j * S + 2), q); t.paste(im, (x + S + 2, y + j * S + lado * 2 + 4), im)
    t.save(saida); print(t.size)
if __name__ == '__main__': prova(sys.argv[1], sys.argv[2], sys.argv[3].split(','), sys.argv[4:])
