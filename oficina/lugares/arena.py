from autor import *
l = Lugar('arena', 'r7/arena_74.png')
A = l.art.astype(int); R, G, B = A[..., 0], A[..., 1], A[..., 2]; Y, X = np.mgrid[0:H, 0:W]
ring = ((X - 188) / 183) ** 2 + ((Y - 283) / 135) ** 2 < 1
def at(p, b): return np.logical_or.reduce([l.s(q) for q in p]) & box(*b)
tent_red = at(((25, 480), (60, 470), (60, 530), (30, 452), (68, 540)), (0, 436, 74, 572)); tent_blue = at(((355, 450), (345, 500), (372, 470)), (330, 412, 376, 530))
spears = at(((75, 475), (100, 470)), (48, 436, 112, 508)) | (l.s(box=(50, 438, 110, 506)) & box(48, 436, 112, 508)); shield = at(((99, 490),), (88, 474, 110, 506))
barrels = at(((66, 515), (82, 518)), (58, 496, 94, 536)); table = (l.s(box=(114, 468, 154, 518)) | l.s((137, 505)) | l.s((140, 484))) & box(112, 466, 156, 518)
dummies = [(l.s((236, 485)) | l.s((236, 512))) & box(224, 470, 250, 522), (l.s((259, 478)) | l.s((260, 505))) & box(247, 462, 272, 516), (l.s((282, 485)) | l.s((282, 512))) & box(270, 468, 294, 522)]
armour = (l.s(box=(286, 440, 332, 506)) | l.s((302, 470)) | l.s((315, 490))) & box(286, 440, 332, 508); keg = at(((279, 465),), (270, 456, 288, 484)); boxes = at(((299, 520), (315, 522)), (288, 506, 326, 540)); case = at(((334, 505),), (322, 490, 344, 518))
bushes = {'shrub_e': (at(((335, 405), (345, 415)), (312, 388, 362, 430)), (337, 426), (20, 6), (318, 436)), 'shrub_m': (at(((250, 445), (240, 455)), (218, 426, 280, 466)), (248, 460), (24, 5), (222, 474)), 'shrub_w': (at(((118, 445),), (100, 436, 136, 468)), (118, 464), (16, 4), (146, 470)),
          'lavender': (at(((235, 540), (222, 545)), (210, 526, 256, 560)), (233, 556), (20, 4), (208, 562)), 'iris': (at(((145, 545),), (132, 534, 162, 554)), (147, 551), (12, 3), (168, 556))}
solid = np.logical_or.reduce([tent_red, tent_blue, spears, shield, barrels, table, armour, keg, boxes, case, *dummies, *[v[0] for v in bushes.values()]])
frame = at(((30, 400), (60, 390)), (0, 376, 74, 445)) | at(((350, 590), (330, 560)), (300, 540, 376, 600)) | at(((120, 565), (110, 590)), (76, 548, 162, 600)) | at(((270, 560),), (224, 544, 320, 600)) | box(0, 552, 70, 600)
rope = ~ring & (((X - 188) / 190) ** 2 + ((Y - 286) / 141) ** 2 < 1) & ~box(184, 400, 206, 440)
gate = box(180, 400, 210, 440)
field = gate | ring | (((X - 188) / 190) ** 2 + ((Y - 286) / 141) ** 2 >= 1) & (Y > 380)
l.ground(field & (Y >= 150), 0, 400, block=solid | frame | (rope & ~gate))
# a corda de baixo, em trechos: cada um encobre quem passa atrás dele
line = (Y > 300) & ~ring & (((X - 188) / 189) ** 2 + ((Y - 284) / 143) ** 2 < 1.02) | False
dark = l.light() < 96
for i, (a, b) in enumerate(((0, 28), (28, 50), (50, 74), (74, 100), (100, 130), (130, 160), (160, 180), (210, 230), (230, 264), (264, 296), (296, 326), (326, 348), (348, 376))):
    yb = 283 + 138 * np.sqrt(max(0, 1 - (((a + b) / 2 - 188) / 187) ** 2)); band = (X >= a) & (X < b) & (abs(Y - (283 + 138 * np.sqrt(np.clip(1 - ((X - 188) / 187.) ** 2, 0, 1)))) < 13)
    m = band & dark & (l.layer != 1) | (band & dark & ring); m = m & ~solid
    m = keep(m, 6)
    if m.sum() > 30: l.layer[m] = 0; ys = np.nonzero(m)[0]; l.piece(f'rope_{i}', 'rope', ((a + b) // 2, int(ys.max())), (1, 1), grow(m) & (l.layer != 1) | m)
def add(n, role, m, f, r, near=None, **k): l.piece(n, role, f, r, m & (l.layer == 0), near=near, **k)
add('tent_red', 'tent', tent_red, (40, 566), (34, 5)); add('tent_blue', 'tent', tent_blue, (352, 524), (18, 5))
add('spears', 'rack', spears | shield, (82, 506), (26, 4), (116, 528)); add('barrels', 'barrel', barrels, (77, 534), (16, 4), (102, 546)); add('table', 'crate', table, (135, 516), (18, 4), (160, 522))
for i, (m, f) in enumerate(zip(dummies, ((237, 520), (260, 513), (283, 520)))): add(f'dummy_{i}', 'dummy', m, f, (8, 3), (f[0] - 24 if i == 0 else f[0], f[1] + 12))
add('keg', 'prop', keg, (279, 482), (8, 3)); add('armour', 'prop', armour, (308, 506), (20, 4)); add('boxes', 'prop', boxes, (307, 538), (17, 4)); add('case', 'prop', case, (333, 516), (10, 3))
for n, (m, f, r, near) in bushes.items(): add(n, 'flower' if n in ('lavender', 'iris') else 'bush', m, f, r, near, crown=m & (Y < f[1] - 3), leaves=3 if n != 'iris' else 1)
free = lambda m: keep(m & (l.layer == 0), 10)
for b in ((149, 14, 167, 24), (78, 36, 86, 46), (113, 30, 136, 42), (212, 6, 236, 18), (264, 29, 288, 40), (311, 38, 330, 46), (356, 60, 374, 76), (30, 438, 54, 448), (30, 53, 44, 62)):
    m = free(((R > G + 40) & (R > 110) | (B > R + 40) & (B > 110)) & box(*b))
    if m.sum() > 12: l.move('flag', m, pole='left')
for b in ((152, 38, 165, 94), (213, 38, 226, 94)): l.move('cloth', free(l.s(box=b) & box(*b)))
for p, n in (((40, 395), 3), ((100, 45), 1), ((240, 30), 2), ((155, 112), 2), ((222, 112), 2), ((15, 12), 2), ((130, 10), 2), ((290, 25), 2), ((365, 380), 1), ((110, 565), 4), ((270, 565), 4), ):
    m = free(l.s(p))
    if 30 < m.sum() < 5200: l.edge(m, n)
    else: print('folha', p, m.sum())
l.homes((130, 240), (246, 240), (110, 320), (266, 320), (188, 380), (188, 190), (188, 470), (330, 300))
l.r['marks'] = {'butterflies': [[84, 426], [304, 420], [128, 566], [286, 546]], 'leaves': [[52, 70], [128, 46], [246, 46], [322, 74]]}
l.save()
mostra = __import__('mostra').mostra; mostra('arena', TMP / 'zz.png')
