"""planta_feira_niveis.py: a Feira inteira com as quatro bancas do nível N, sem ninguém, para o pintor refazer tudo com a mesma mão"""
import sys; sys.path.insert(0, '.')
from ver_feira import *
def sem_gente(key, lv, P, W=128, H=128, pe=14):
    cv = Image.new('RGBA', (W, H)); X, Y = W // 2, H - pe
    def poe(im, x, u): cv.alpha_composite(im, (round(X + x - im.width / 2), Y - u - im.height + 1))
    fundo, frente = estrutura(key, lv); L = [r for r in RECEITA[key] if r[3] <= lv <= r[4]]; box = (PX - X, PY - Y, PX - X + W, PY - Y + H)
    if lv < 4:  # sem parede atrás: o vão mostra a praça, mais escura na sombra do toldo
        v = Image.new('RGBA', (W, H)); ImageDraw.Draw(v).rectangle((X - 25, Y - 54, X + 25, Y - 18), fill=(70, 60, 104, 150)); cv.alpha_composite(v)
    cv.alpha_composite(Image.fromarray(fundo).crop(box))
    for r in L:
        if r[5] == 'b': poe(P[r[0]], r[1], r[2])
    cv.alpha_composite(Image.fromarray(frente).crop(box))
    for c in 'fs':
        for r in L:
            if r[5] == c: poe(P[r[0]], r[1], r[2])
    return cv
if __name__ == '__main__':
    P = pecas(); os.makedirs('planta/feira', exist_ok=True)
    for lv in range(1, 11):
        cv = BASE.copy()
        for k, (x, y) in PES.items(): cv = sombra(cv, x, y, 34 if lv < 3 else 42)
        cv = cv.convert('RGBA')
        for k, (x, y) in PES.items(): cv.alpha_composite(tom(sem_gente(k, lv, P)), (x - 64, y - 114))
        cv.convert('RGB').resize((752, 1200), Image.NEAREST).save(f'planta/feira/n{lv}.png')
