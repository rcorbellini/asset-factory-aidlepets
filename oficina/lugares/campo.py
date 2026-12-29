from autor import *
l = Lugar('campo', 'r7/campo_71.png')
A = l.art.astype(int); R, G, B = A[..., 0], A[..., 1], A[..., 2]; Y = np.arange(H)[:, None]; X = np.arange(W)[None]
pads = box(20, 261, 69, 312)
path = poly((166, 500), (212, 500), (214, 556), (160, 556), (164, 530))
g = l.s((188, 300)) | l.s((60, 460)) | l.s((20, 330)) | l.s((100, 440)) | pads | poly((36, 332), (104, 340), (72, 500), (34, 470), (2, 456), (2, 440)) | path | l.s((150, 160))
g &= ~box(0, 0, 376, 88)
hurdles = {'hurdle_up': ((28, 374, 84, 406), (55, 403)), 'hurdle_low': ((14, 424, 74, 456), (43, 454))}
masks = {k: l.s(box=b) for k, (b, f) in hurdles.items()}
post = l.s((52, 90), (50, 125)); stump = l.s((48, 228), (56, 208)); chips = l.s((50, 238))
targets = [l.s((343, 190), (345, 210)), l.s((350, 235), (352, 262)), l.s((350, 285), (352, 315))]
tree = l.s((330, 60), (335, 130)) | l.s((300, 80)) | l.s((336, 135))
solid = post | stump | tree | np.logical_or.reduce(targets) | np.logical_or.reduce(list(masks.values()))
fall1 = l.s((341, 400)) & box(328, 382, 356, 436); pool = (l.s((290, 480)) | l.s((325, 440))) & ~fall1
l.ground(g, 700, 300, block=solid | pool | fall1)
l.piece('dummy', 'dummy', (52, 128), (17, 6), post & box(28, 74, 76, 134), near=(78, 134))
l.piece('smash', 'smash', (50, 236), (13, 4), stump & box(34, 198, 70, 238), near=(74, 238))
for (k, (b, f)), side in zip(hurdles.items(), (100, 92)): l.piece(k, 'hurdle', f, (27, 3), masks[k] & box(*b), near=(side, f[1]))
for i, (m, f) in enumerate(zip(targets, ((344, 216), (350, 264), (350, 316)))): l.piece(f'target_{i}', 'shieldwall', f, (12, 4), m & box(326, 168, 376, 322), near=(f[0] - 28, f[1]))
crown = tree & (Y < 118) & ((G > R - 4) | (R > G + 30) | (l.light() < 60)) & ~poly((318, 86), (352, 92), (376, 90), (376, 160), (300, 160), (312, 120))
l.piece('tree', 'fruittree', (338, 146), (24, 7), tree & box(258, 0, 376, 152), crown=crown, leaves=6, near=(296, 156))
fall2 = l.s((313, 565), (318, 545)) & box(296, 532, 330, 600)
l.move('fall', keep((fall1 | ((B > R + 14) & box(332, 384, 352, 428))) & (l.layer == 0), 30))
l.move('calm', keep(pool & box(250, 408, 370, 524) & (l.layer == 0), 60))
l.move('fall', keep(fall2 & (B > R + 8) & (l.layer == 0), 20))
red = lambda b: keep(l.s(box=b) & box(*b), 20)
for b in ((143, 33, 160, 72), (221, 33, 236, 72), (116, 494, 131, 534), (245, 494, 261, 536)): l.move('cloth', red(b) & (l.layer == 0))
for pts, n in ((((20, 20), (12, 60)), 4), (((60, 12),), 2), (((20, 140),), 2), (((45, 162),), 1), (((125, 78),), 2), (((290, 385),), 2), (((248, 470),), 2), (((365, 435),), 2), (((362, 480),), 2), (((350, 330), (340, 345)), 3), (((350, 540), (362, 545)), 3), (((90, 565), (75, 560)), 3), (((120, 560),), 1), (((10, 345),), 1), (((20, 470),), 2), (((250, 30),), 1), (((130, 25),), 1)):
    m = np.logical_or.reduce([l.s(p) for p in pts]) & (l.layer == 0)
    if 30 < m.sum() < 5200: l.edge(m, n)
    else: print('folha', pts, m.sum())
l.glow('lamp', (84, 60), (255, 186, 92), (89, 42), (286, 42))
l.contact('tiles', (45, 286), (74, 290)); l.contact('pond', (268, 462), (208, 462))
l.homes((130, 220), (246, 220), (110, 330), (266, 330), (150, 420), (210, 420), (188, 170), (188, 500))
l.r['marks'] = {'butterflies': [[112, 562], [364, 484], [362, 556], [46, 158]], 'leaves': [[318, 60], [346, 50], [18, 26], [26, 92]], 'birds': [[147, 513], [104, 442], [223, 516], [214, 402]]}
l.save()
mostra = __import__('mostra').mostra; mostra('campo', TMP / 'zz.png')
