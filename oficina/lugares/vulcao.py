from autor import *
l = Lugar('vulcao', 'r7/vulcao_72.png')
A = l.art.astype(int); R, G, B = A[..., 0], A[..., 1], A[..., 2]; Y = np.arange(H)[:, None]
# o chão: o pátio, a escada da mina e a calçada até a ponte
stairs = poly((62, 96), (88, 88), (112, 90), (106, 100), (118, 112), (134, 118), (138, 130), (124, 142), (112, 148), (106, 158), (110, 172), (104, 190), (84, 206), (74, 200), (80, 176), (82, 160), (92, 146), (104, 134), (100, 124), (78, 114), (72, 104))
south = poly((92, 412), (118, 420), (150, 424), (170, 440), (188, 476), (84, 476), (80, 452))
g = l.s((188, 300)) | l.s((100, 435)) | (l.s((262, 440)) & box(240, 420, 300, 476)) | stairs | south
g &= ~box(0, 476, 376, 600)
l.ground(g, 200, 200)
flames = {'mine': (56, 72), 'gate': (129, 55), 'rail': (206, 50), 'west': (98, 466), 'east': (277, 466)}
fire = {k: (R > 200) & (G > 105) & (R - B > 60) & box(x - 11, y - 20, x + 11, y + 9) for k, (x, y) in flames.items()}
allfire = np.logical_or.reduce(list(fire.values()))
base = l.s((95, 265)) | l.s((62, 291))
l.piece('basalt', 'boulder', (76, 294), (26, 7), base, near=(96, 306), climb=46)
l.piece('spires', 'obsidian', (280, 212), (16, 5), l.s((285, 190)) | l.s((275, 206)), near=(262, 224))
bush = l.s((285, 350)) | l.s((285, 330))
l.piece('firebush', 'bush', (285, 361), (20, 6), bush, crown=bush & (Y < 356), leaves=5, near=(258, 372))
for k, x in (('west', 98), ('east', 277)):
    post = (l.s((x, 490)) | l.s((x, 476)) | l.s((x, 468)) | box(x - 9, 480, x + 9, 505)) & box(x - 13, 446, x + 13, 506) & ~allfire
    l.piece('brazier_' + k, 'torch', (x, 506), (10, 4), post, near=(x + (20 if x < 188 else -20), 466))
    l.move('flame', keep(fire[k], 12), piece='brazier_' + k)
for k in ('mine', 'gate', 'rail'): l.move('flame', keep(fire[k], 12))
lava = (R > 196) & (R - G > 58) & (R - B > 84) & ~allfire & ~box(44, 40, 70, 96) & ~box(116, 30, 142, 76) & ~box(194, 30, 220, 74)
lava = grow(lava, 2); lava = shrink(lava, 2) | (lava & (R > 196) & (R - B > 84))
pools = (l.s((262, 30)) & box(214, 4, 350, 50))
lava = keep((lava | pools) & (l.layer == 0) & ~box(60, 440, 320, 512), 30)
for c, m in comps(lava): l.move('lava', m, fps=4)
for pts, n in ((((40, 125),), 3), (((42, 182),), 3), (((60, 150),), 2), (((128, 12), (142, 22)), 2), (((195, 98),), 1), (((312, 145),), 3), (((362, 65),), 2), (((365, 210),), 2),
               (((82, 430),), 1), (((338, 435),), 3), (((318, 450),), 1), (((78, 520), (84, 505)), 3), (((345, 340),), 1), (((285, 535),), 1), (((345, 575),), 2), (((15, 15),), 2), (((60, 450), (50, 478)), 2), (((62, 400),), 1), (((250, 450),), 1), (((300, 402),), 1), (((22, 115),), 1)):
    m = np.logical_or.reduce([l.s(p) for p in pts])
    if m.sum() < 5000: l.edge(m, n)
    else: print('folha grande', pts, m.sum())
l.glow('fire', (76, 56), (255, 176, 84), (56, 70), (129, 53), (206, 48), (98, 464), (277, 464))
l.glow('lava', (150, 84), (255, 118, 58), (284, 34), (188, 572))
l.contact('minecart', (163, 64), (100, 94))
l.contact('lava', (346, 352), (318, 340))
l.ring('pedra', fixed={11: (92, 82, 'portao'), 10: (40, 212, 'lava'), 4: (188, 494, 'portao'), 0: (346, 288, 'lava'), 9: (30, 246, 'lava'), 1: (340, 352, 'lava')})
l.homes((130, 236), (246, 232), (100, 330), (250, 320), (150, 404), (226, 404), (188, 190), (188, 440))
l.r['marks'] = {'moth': [[283, 322], [252, 440]], 'embers': [[56, 66], [129, 49], [206, 44], [98, 458], [277, 458], [284, 30], [188, 560], [352, 170], [14, 330]]}
l.save()
mostra = __import__('mostra').mostra; mostra('vulcao', TMP / 'zz.png')
