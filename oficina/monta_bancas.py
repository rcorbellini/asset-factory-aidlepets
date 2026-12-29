"""monta_bancas.py: a receita dos 40 níveis. Cada peça: (nome, x do meio, y do pé para cima, do nível, até o nível, camada)"""
from bancas import *
S = '/tmp/claude-1000/s/905935378736/scratchpad/'
def C(n, i, k=4, pasta='r17', **o): return coisa(n, i, k, pasta=pasta, **o)
def F(n, i, k=4, **o): return coisa(n, i, k, cheio=True, **o)
def pecas():
    P = {}
    q, b, t1, t3, f3, f2 = 'Cquitanda_73', 'Cboticario_73', 'Catelie_71', 'Catelie_73', 'Cferreiro_73', 'Cferreiro_72'
    P['q-frutas'] = C(q, 0, 4.6); P['q-macas'] = C(q, 1); P['q-laranjas'] = C(q, 2); P['q-folhas'] = C(q, 3); P['q-tomates'] = C(q, 4); P['q-vitrine'] = F(q, 5, 4.4, sombra=False, voltas=1); P['q-bolo'] = F(q, 6, sombra=False, voltas=1); P['q-abobora'] = F(q, 7, 4.6); P['q-corno'] = F(q, 8)
    P['q-vaso'] = C(q, 9, 5); P['q-placa1'] = F(q, 10); P['q-placa2'] = F(q, 11); P['q-placa3'] = F(q, 12); P['q-tapete'] = C(q, 13, 2.7)
    P['b-vidros'] = C(b, 0, 3.2, sombra=False, voltas=1); P['b-cesto'] = C(b, 1); P['b-remedio'] = F(b, 2); P['b-tonico'] = F(b, 3, sombra=False, voltas=1); P['b-acai'] = F(b, 4, 4.8, sombra=False, voltas=1); P['b-alambique'] = F(b, 5, 3.6, sombra=False, voltas=1); P['b-rede'] = C(b, 6, 3); P['b-vaso'] = C('Cboticario_72', 7, 4.4); P['b-placa1'] = F(b, 8); P['b-placa2'] = F(b, 9); P['b-placa3'] = F('Cboticario_72', 10); P['b-tapete'] = C('Cboticario_72', 11, 2.7, sombra=False, voltas=1)
    P['a-rolos'] = F(t3, 0, 4.4, sombra=False, voltas=1); P['a-cartola'] = F(t3, 1); P['a-novelos'] = C(t1, 2); P['a-caixas'] = F(t3, 3); P['a-redoma'] = F(t3, 4, 3.8, sombra=False, voltas=1)
    for n, i in ((80, 5), (100, 6), (120, 7), (140, 8), (141, 9)): P[f'a-bau{n}'] = F(t3, i, sombra=n != 140, voltas=6 if n != 140 else 1)
    P['a-manequim1'] = F(t1, 10, 2.7); P['a-manequim2'] = F(t1, 11, 2.7); P['a-manequim3'] = F(t1, 12, 2.7); P['a-espelho'] = F(t1, 13, 4.6, sombra=False, voltas=1); P['a-vaso'] = C(t3, 14, 4.4); P['a-placa1'] = F(t1, 15); P['a-placa2'] = F(t1, 16); P['a-placa3'] = F(t1, 17); P['a-tapete'] = C('Catelie_72', 18, 2.7)
    P['f-elmo'] = F(f3, 0, 4.6); P['f-espada'] = F(f3, 1, sombra=False, voltas=1); P['f-bigorna'] = F(f3, 2); P['f-escudo'] = F(f3, 3); P['f-fornalha'] = F(f3, 4, 3.2); P['f-roxa'] = F(f3, 5, 4.4, sombra=False, voltas=1); P['f-pedras'] = F(f3, 6); P['f-pedra'] = F(f2, 8, 3.8, sombra=False, voltas=1); P['f-aposta1'] = F(f3, 9); P['f-aposta2'] = F(f3, 10); P['f-mestre'] = F(f2, 11); P['f-placa1'] = F(f2, 12); P['f-placa2'] = F(f3, 13); P['f-placa3'] = F(f3, 14); P['f-tapete'] = C(f2, 15, 2.7)
    v = soltas('r23/X2_71.png', 5); P['b-v1'], P['b-v2'], P['b-v3'], P['b-v4'], P['b-v5'] = v[:5]
    P['f-mestre'] = soltas('r23/X2_74.png', 5)[6]
    s = soltas('r23/X1_73.png', 4); P['f-placa1'], P['f-placa2'], P['f-placa3'] = s[2:5]; P['q-corno'] = soltas('r23/X1_74.png', 4.2)[0]
    P['f-fole'] = soltas('r27/Y_73.png', 6)[0]; P['b-acai'] = crua('r27/Y_73.png', (200, 100, 380, 250), 8); P['b-alambique'] = crua('r27/Y_73.png', (396, 80, 560, 260), 4.6, cheio=False); P['b-rede'] = crua('r27/Y_73.png', (580, 70, 780, 260), 4.8, cheio=False)
    pr = soltas('r24/Pr_71.png', 6); q1, b1, a1, f1, q2, b2, a2, f2_ = pr[:8]; P['q-prat1'], P['b-prat1'], P['a-prat1'], P['f-prat1'], P['q-prat2'], P['b-prat2'], P['a-prat2'], P['f-escudos'] = pr[:8]
    return P
B = 20  # o tampo do balcão
RECEITA = {
 'quitanda': [('q-prat1', -17, 43, 4, 6, 'b'), ('q-prat2', 17, 43, 4, 6, 'b'), ('q-prat2', -17, 37, 7, 10, 'b'), ('q-prat1', 17, 37, 7, 10, 'b'), ('q-prat1', -17, 47, 7, 10, 'b'), ('q-prat2', 17, 47, 7, 10, 'b'), ('q-frutas', -13, B, 1, 4, 'f'), ('q-frutas', 13, B, 1, 7, 'f'), ('q-macas', -42, 0, 2, 10, 'f'), ('q-laranjas', 42, 0, 3, 10, 'f'), ('q-folhas', -42, 12, 4, 10, 'f'), ('q-vitrine', -12, B, 5, 10, 'f'), ('q-tomates', 42, 12, 6, 10, 'f'), ('q-tapete', 0, -7, 8, 10, 'f'), ('q-vaso', -25, -5, 8, 10, 'f'), ('q-vaso', 25, -5, 8, 10, 'f'), ('q-bolo', 14, B, 8, 10, 'f'), ('q-abobora', 42, 24, 9, 10, 'f'), ('q-corno', -42, 25, 10, 10, 'f'),
              ('q-placa1', 0, 68, 1, 2, 's'), ('q-placa1', 0, 77, 3, 4, 's'), ('q-placa2', 0, 66, 5, 8, 's'), ('q-placa2', 0, 64, 9, 9, 's'), ('q-placa3', 0, 62, 10, 10, 's')],
 'boticario': [('b-prat1', -17, 43, 4, 6, 'b'), ('b-prat2', 17, 43, 4, 6, 'b'), ('b-prat2', -17, 37, 7, 10, 'b'), ('b-prat1', 17, 37, 7, 10, 'b'), ('b-prat1', -17, 47, 7, 10, 'b'), ('b-prat2', 17, 47, 7, 10, 'b'), ('b-v1', -20, B, 1, 2, 'f'), ('b-v2', -10, B, 1, 2, 'f'), ('b-v3', 12, B, 1, 4, 'f'), ('b-v4', 21, B, 1, 4, 'f'), ('b-cesto', -42, 0, 2, 10, 'f'), ('b-remedio', -17, B, 3, 10, 'f'), ('b-tonico', 17, B, 5, 10, 'f'), ('b-acai', 0, B - 4, 6, 10, 'f'), ('b-alambique', 43, 0, 7, 10, 'f'), ('b-tapete', 0, -7, 8, 10, 'f'), ('b-vaso', -25, -5, 8, 10, 'f'), ('b-vaso', 25, -5, 8, 10, 'f'), ('b-rede', -43, 18, 10, 10, 'f'),
               ('b-placa1', 0, 68, 1, 2, 's'), ('b-placa1', 0, 77, 3, 4, 's'), ('b-placa2', 0, 67, 5, 8, 's'), ('b-placa2', 0, 65, 9, 9, 's'), ('b-placa3', 0, 62, 10, 10, 's')],
 'atelie': [('a-prat1', -17, 43, 4, 6, 'b'), ('a-prat2', 17, 43, 4, 6, 'b'), ('a-prat2', -17, 37, 7, 10, 'b'), ('a-prat1', 17, 37, 7, 10, 'b'), ('a-prat1', -17, 47, 7, 10, 'b'), ('a-prat2', 17, 47, 7, 10, 'b'), ('a-rolos', -14, B, 1, 10, 'f'), ('a-cartola', 13, B, 1, 4, 'f'), ('a-manequim1', -52, 2, 6, 7, 'f'), ('a-manequim2', -52, 2, 8, 9, 'f'), ('a-manequim3', -52, 2, 10, 10, 'f'), ('a-novelos', -39, 0, 2, 10, 'f'), ('a-caixas', -40, 14, 4, 10, 'f'), ('a-bau80', 42, 0, 3, 4, 'f'), ('a-bau100', 42, 0, 5, 6, 'f'), ('a-bau120', 42, 0, 7, 8, 'f'), ('a-bau140', 42, 0, 9, 9, 'f'), ('a-redoma', 13, B, 5, 10, 'f'),
            ('a-espelho', 43, 13, 7, 9, 'f'), ('a-tapete', 0, -7, 8, 10, 'f'), ('a-vaso', -25, -5, 8, 10, 'f'), ('a-vaso', 25, -5, 8, 10, 'f'), ('a-bau141', 47, 0, 10, 10, 'f'), ('a-espelho', 47, 14, 10, 10, 'f'), ('a-bau141', 33, -4, 10, 10, 'f'),
            ('a-placa1', 0, 68, 1, 2, 's'), ('a-placa1', 0, 77, 3, 4, 's'), ('a-placa2', 0, 66, 5, 8, 's'), ('a-placa2', 0, 64, 9, 9, 's'), ('a-placa3', 0, 62, 10, 10, 's')],
 'ferreiro': [('f-elmo', -14, B, 1, 7, 'f'), ('f-espada', 15, B, 1, 6, 'f'), ('f-bigorna', 42, 0, 1, 2, 'f'), ('f-escudo', -40, 0, 2, 10, 'f'), ('f-fornalha', 45, 0, 3, 10, 'f'), ('f-fole', -44, 9, 6, 10, 'f'), ('f-prat1', -17, 44, 4, 9, 'b'), ('f-roxa', 14, 48, 4, 10, 'b'), ('f-pedras', 0, B - 4, 5, 10, 'f'), ('f-roxa', 14, 41, 6, 10, 'b'), ('f-pedra', 16, B, 7, 10, 'f'), ('f-tapete', 0, -7, 8, 10, 'f'), ('f-aposta1', -15, B, 8, 8, 'f'), ('f-aposta2', -15, B, 9, 10, 'f'), ('f-mestre', -14, 41, 10, 10, 'b'),
              ('f-placa1', 0, 68, 1, 2, 's'), ('f-placa1', 0, 76, 3, 4, 's'), ('f-placa2', 0, 67, 5, 8, 's'), ('f-placa2', 0, 65, 9, 9, 's'), ('f-placa3', 0, 62, 10, 10, 's')]}
GENTE = {'quitanda': 74, 'boticario': 74, 'atelie': 74, 'ferreiro': 71}
def desenha(key, lv, P, pose=0, W=128, H=128, pe=14):
    """a banca montada, com quem atende, numa tela com o pé em (W/2, H-14)"""
    cv = Image.new('RGBA', (W, H)); X, Y = W // 2, H - pe
    def poe(im, x, u): cv.alpha_composite(im, (round(X + x - im.width / 2), Y - u - im.height + 1))
    fundo, frente = estrutura(key, lv); L = [r for r in RECEITA[key] if r[3] <= lv <= r[4]]; box = (PX - X, PY - Y, PX - X + W, PY - Y + H)
    cv.alpha_composite(Image.fromarray(fundo).crop(box))
    for r in L:
        if r[5] == 'b': poe(P[r[0]], r[1], r[2])
    q, cx, by = pessoa(key, GENTE[key])[pose]; g = Image.new('RGBA', cv.size); g.alpha_composite(q, (max(0, round(X - cx)), Y - 14 - by)); cv.alpha_composite(g)
    cv.alpha_composite(Image.fromarray(frente).crop(box))
    for r in L:
        if r[5] == 'f': poe(P[r[0]], r[1], r[2])
    for r in L:
        if r[5] == 's': poe(P[r[0]], r[1], r[2])
    return cv
if __name__ == '__main__':
    P = pecas(); W, H = 128, 128; cv = Image.new('RGBA', (10 * W, 4 * H), (176, 172, 190, 255))
    for j, k in enumerate(RECEITA):
        for lv in range(1, 11): cv.alpha_composite(desenha(k, lv, P), ((lv - 1) * W, j * H))
    cv.save(S + 'bancas40.png'); cv.resize((cv.width * 2, cv.height * 2), Image.NEAREST).save(S + 'bancas40-2x.png')
