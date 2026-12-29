from autor import *
l = Lugar('cidadela', 'r7/cidadela_72.png')
Y, X = np.mgrid[0:H, 0:W]
# os pontinhos de luz do piso saem da pintura: eles voltam vivos, na camada que anda
for x, y, r in ((95, 236, 7), (58, 263, 13), (101, 283, 9), (71, 315, 15), (302, 336, 8), (254, 372, 11)):
    yy, xx = np.mgrid[y - r:y + r + 1, x - r:x + r + 1]; on = (yy - y) ** 2 + (xx - x) ** 2 <= r * r; glow = (l.art[yy, xx].astype(int)[..., 0] - l.art[yy, xx].astype(int)[..., 2]); hot = on & (glow > np.median(glow[~on]) + 5)
    ring = (~on) & ~(glow > np.median(glow[~on]) + 5); pool = l.art[yy, xx][ring]; rnd = np.random.default_rng(x)
    near = np.sort(pool.astype(int).sum(1)); lo, hi = near[len(near) // 3], near[-len(near) // 6]; flat = pool[(pool.astype(int).sum(1) >= lo) & (pool.astype(int).sum(1) <= hi)]
    l.art[yy[hot], xx[hot]] = np.median(flat, 0)
# o sol da manhã no mármore: a luz puxa para o creme, e a sombra continua lilás
k = np.clip((l.light().astype(float) - 138) / 60, 0, 1)[..., None]; l.art = np.clip(l.art + k * np.array([13, 7, -9]), 0, 255).astype('uint8')
A = l.art.astype(int); R, G, B = A[..., 0], A[..., 1], A[..., 2]; L = l.light()
hall = poly((130, 118), (252, 118), (284, 146), (318, 176), (342, 200), (342, 326), (326, 346), (296, 376), (262, 412), (252, 424), (236, 432), (232, 458), (236, 500), (240, 540), (246, 599), (134, 599), (140, 540), (146, 500), (150, 458), (146, 432), (126, 424), (112, 412), (84, 382), (52, 350), (32, 330), (30, 200), (56, 178), (94, 146))
l.ground(hall, 60, 400)
l.contact('pillar', (84, 126), (106, 152)); l.contact('statue', (188, 112), (188, 132))
free = lambda m: keep(m & (l.layer == 0), 16)
for n, x, near in (('vase_w', 108, (132, 412)), ('vase_e', 267, (246, 414))):  # os dois vasos de glicínia, na frente de quem chega à beira
    b = box(x - 21, 404, x + 23, 476); crown = keep(fillholes(l.s((x, 418)) & box(x - 21, 404, x + 23, 440), 40), 60)
    m = keep(fillholes((crown | l.s((x, 444)) | l.s((x, 462)) | l.s(box=(x - 16, 408, x + 16, 475))) & b, 60), 100); print(n, crown.sum(), m.sum())
    l.layer[m & (l.layer == 1)] = 0; l.piece(n, 'flower', (x, 474), (17, 5), m & (l.layer == 0), crown=crown, leaves=4, near=near)
blue = (B > R + 22) & (B > 130) & (G > R + 4)
for b in ((92, 104, 134, 132), (246, 104, 290, 134)):
    m = free(l.s(((b[0] + b[2]) // 2, 120)) & box(*b))
    print('laguinho', m.sum()); l.move('calm', m, fps=4)
for b in ((42, 440, 68, 500), (310, 440, 334, 494), (84, 512, 116, 552), (16, 482, 27, 505), (349, 480, 360, 506), (302, 14, 312, 42), (352, 48, 366, 74)):
    m = free(fillholes(blue & box(*b), 12))
    print('queda', b, m.sum())
    if m.sum() > 20: l.move('fall', m, fps=10)
for p, n, b in (((30, 85), 4, (0, 58, 56, 122)), ((15, 20), 3, (0, 0, 36, 44)), ((95, 30), 3, (82, 0, 110, 62)), ((108, 60), 2, (96, 40, 118, 92)), ((132, 40), 2, (120, 0, 150, 66)), ((283, 62), 4, (268, 44, 312, 94)), ((355, 148), 4, (334, 130, 376, 172)), ((20, 170), 2, (4, 156, 38, 186)), ((354, 170), 2, (338, 156, 372, 186)), ((30, 345), 3, (0, 330, 50, 374)), ((10, 385), 3, (0, 360, 22, 452)), ((22, 425), 2, (8, 404, 34, 452)), ((62, 388), 3, (38, 376, 84, 406)), ((125, 485), 4, (104, 466, 144, 516)), ((262, 482), 3, (246, 464, 282, 512)), ((340, 355), 5, (320, 338, 376, 392)), ((360, 405), 3, (348, 382, 374, 446)), ((300, 405), 3, (284, 394, 340, 420)), ((85, 470), 3, (60, 452, 104, 498)), ((114, 545), 2, (98, 528, 128, 566)), ((232, 40), 2, (222, 24, 242, 60)), ((190, 58), 2, (172, 50, 204, 72)), ((330, 66), 2, (308, 56, 362, 82)), ((160, 100), 1, (136, 96, 154, 112)), ((295, 505), 3, (278, 496, 318, 530))):
    m = free(l.s(p) & box(*b))
    if 30 < m.sum() < 5000: l.edge(m, n)
    else: print('folha', p, m.sum())
l.r['marks'] = {'doves': [[188, 68], [124, 112], [252, 112]], 'petals': [[48, 116], [28, 40], [96, 62], [284, 90], [352, 164], [108, 434], [266, 434], [342, 388], [26, 370]], 'motes': [[95, 236], [58, 263], [101, 283], [71, 315], [302, 336], [254, 372], [270, 210], [150, 180]]}
l.ring('nuvem', fixed={12: (188, 104, 'portao'), 4: (188, 590, 'nuvem')})
l.homes((130, 220), (246, 220), (90, 300), (286, 300), (150, 380), (226, 380), (188, 170), (188, 420))
l.save(); mostra = __import__('mostra').mostra; mostra('cidadela', TMP / 'zz_cidadela.png')
