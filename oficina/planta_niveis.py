"""planta_niveis.py: os dez níveis de um feirante lado a lado no chão da praça (5 x 2), sem ninguém, para o pintor refazer com uma mão só"""
import sys, json; sys.path.insert(0, '.')
from planta_feira_niveis import *
CW, CH, MX, MY = 132, 128, 2, 8  # a célula, em pixels da arte; o pé fica em (66, 112) da célula
def folha10(key, P):
    W, H = 5 * CW + 2 * MX, 2 * CH + 2 * MY; chao = Image.open('corte/feiraChao_71.png').convert('RGB').crop((110, 180, 270, 420)); a = np.array(chao).astype(int); claro = a[a.sum(2) > 560]; cor = tuple(int(v) for v in np.median(claro, 0)); esc = tuple(int(v * .9) for v in cor)
    cv = Image.new('RGB', (W, H), cor); r = np.random.default_rng(4); d = ImageDraw.Draw(cv)
    for _ in range(9):
        x, y = r.integers(0, W), r.integers(0, H)
        for k in range(14): dx, dy = r.integers(-26, 26), r.integers(-7, 7); w = r.integers(8, 30); d.rectangle((x + dx, y + dy, x + dx + w, y + dy + 3), fill=esc)
    pos = []
    for lv in range(1, 11):
        x = MX + ((lv - 1) % 5) * CW + 62; y = MY + ((lv - 1) // 5) * CH + 112; pos.append((x, y)); cv = sombra(cv, x, y, 33 if lv < 3 else 41)
    cv = cv.convert('RGBA')
    for lv, (x, y) in enumerate(pos, 1): cv.alpha_composite(tom(sem_gente(key, lv, P)).crop((0, 0, 128, 128)), (x - 64, y - 114)) if y >= 114 else cv.alpha_composite(tom(sem_gente(key, lv, P)).crop((0, 114 - y, 128, 128)), (x - 64, 0))
    return cv.convert('RGB')
if __name__ == '__main__':
    P = pecas(); os.makedirs('planta/niveis', exist_ok=True)
    for k in RECEITA: im = folha10(k, P); im = im.resize((im.width * 2, im.height * 2), Image.NEAREST); im.save(f'planta/niveis/{k}.png'); print(k, im.size)
    Image.open('/home/rcorbellini/aidlepets-bosque/docs/cenas/feira/pintura.png').convert('RGB').crop((0, 100, 376, 420)).resize((752, 640), Image.NEAREST).save('planta/niveis/_estilo.png')
