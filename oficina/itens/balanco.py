"""o balanço em duas peças, da mesma casa da folha: a armação (com a perna de trás inteira atrás do assento) e o assento com as cordas, que vai e vem"""
import sys; sys.path.insert(0, 'itens')
import numpy as np
from PIL import Image
def separa(q):
    move = np.zeros((64, 64), bool); move[14:31, 21:23] = move[14:31, 41:44] = True; move[31:47, 20:47] = move[30, 21:47] = move[47:49, 24:47] = True; move[43:46, 16:20] = True; move[46, 18:23] = False; move &= q[..., 3] > 0
    move[31:46, 45:47] &= q[31:46, 45:47, 3] > 0
    assento = q.copy(); assento[~move] = 0; arma = q.copy(); arma[move] = 0
    escuro, borda = np.array([46, 22, 26, 255], 'uint8'), np.array([30, 7, 7, 255], 'uint8')
    for r in range(31, 47):  # a perna de trás continua atrás do assento
        d = round(19 + (r - 30) * 4 / 18); e = 16 + round((r - 30) * 2 / 18)
        for x in range(e, d + 1):
            if arma[r, x, 3] and x < 20: continue
            arma[r, x] = borda if x == d or x == e else np.array([101, 52, 30, 255], 'uint8') if x == e + 1 else np.array([90, 43, 26, 255], 'uint8') if x == e + 2 else escuro
    return arma, assento
if __name__ == '__main__':
    from grade import casa
    a, s = separa(np.array(casa('rancho', 'rancho-balanco'))); z = 8; t = Image.new('RGB', (64 * z * 3, 64 * z), '#8fa08c')
    for i, im in enumerate((a, s)): q = Image.fromarray(im).resize((64 * z, 64 * z), 0); t.paste(q, (i * 64 * z, 0), q)
    c = Image.fromarray(a); m = np.zeros_like(s)
    for y in range(64): dx = round(5 * (y - 12) / 35) if y > 12 else 0; m[y] = np.roll(s[y], dx, 0)
    c.alpha_composite(Image.fromarray(m)); q = c.resize((64 * z, 64 * z), 0); t.paste(q, (2 * 64 * z, 0), q); t.save(sys.argv[1])
