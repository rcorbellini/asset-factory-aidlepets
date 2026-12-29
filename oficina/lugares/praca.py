from autor import *
l = Lugar('praca', 'r13/praca_42.png')
Y, X = np.mgrid[0:H, 0:W]; A = l.art.astype(int); R, G, B = A[..., 0], A[..., 1], A[..., 2]; L = l.light()
def cut(b, *pts, neg=(), hole=40, size=60):
    m = np.logical_or.reduce([l.s(q, neg=neg) for q in pts]) & box(*b); return keep(fillholes(m, hole), size)
water = (B > 150) & (B > R + 45) & (G > R + 20)
pool = keep(water & box(56, 156, 146, 188), 12); bowl = keep(water & box(82, 130, 124, 146), 8); jets = water & box(80, 142, 124, 170) & ~bowl
fountain = cut((58, 118, 148, 214), (102, 125), (102, 150), (102, 200), (70, 195), (135, 195), (102, 185), (65, 172)) | pool | bowl | jets
fountain = keep(fillholes(fountain, 400), 200)
hort = cut((138, 152, 186, 214), (155, 165), (165, 190), (150, 170), (172, 168), (178, 200), size=40) & ~fountain
bed = cut((38, 196, 104, 240), (62, 222), (85, 205), (50, 230), (92, 228), (78, 218), size=40) & ~fountain
# o vão entre os galhos é gramado, muro ou céu: não anda com a árvore
gap = ((G >= R - 8) & (B > 92) & (L > 104) & (np.abs(R - G) < 28)) | ((L > 172) & (B > 120)) | ((B >= G - 2) & (L > 96) & (np.abs(R - B) < 34))
def tree(b, pts, neg=(), more=(), size=80):
    m = l.s(*pts, neg=neg)
    for q, bb in more: m = m | (l.s(*q) & box(*bb))
    return keep(fillholes(m & box(*b) & ~keep(gap, 5), 5), size)
big = tree((0, 46, 140, 184), ((35, 150), (30, 170), (60, 90), (100, 90), (20, 80), (120, 105)), ((100, 130), (140, 90), (60, 40), (70, 150), (10, 150)), (((( 40, 75), (100, 88)), (0, 48, 138, 122)),))
big_trunk = big & (Y > 86) & (R >= G - 4) & (R > B - 14) & (L < 100); big_trunk = keep(fillholes(big_trunk | (big & (Y > 124)), 30), 60); big_crown = big & ~big_trunk
mid = tree((196, 82, 304, 152), ((260, 100), (268, 140), (285, 118), (235, 118)), ((300, 145), (240, 145), (225, 95)), ((((215, 122),), (204, 110, 236, 138)),)); mid_crown = mid & ~keep(mid & (R > G - 4) & (L < 84) & (Y > 112) & box(252, 110, 284, 152), 20)
pink = (R > 165) & (R > G + 40) & (B > 90) & box(262, 90, 376, 184)
cherry_crown = keep(fillholes(cut((262, 90, 376, 186), (320, 130), (290, 150), (350, 110), (360, 160), size=80) | keep(pink, 30), 60), 80)
cherry = cherry_crown | cut((330, 150, 376, 222), (362, 195), (355, 180), (372, 210))
grove = tree((0, 392, 142, 600), ((15, 540), (50, 495), (60, 525)), ((60, 508), (80, 545), (30, 470), (110, 510), (45, 560)), (((( 120, 480), (128, 490), (118, 470)), (100, 452, 142, 502)), (((100, 525), (112, 520)), (84, 496, 126, 548)), (((40, 415), (20, 425)), (0, 392, 74, 450))))
orange_trunk = keep(fillholes(grove & (((R > G - 2) & (R > B - 18) & (L < 96) & (Y > 440)) | ((Y > 505) & (X < 36))), 40), 90); orange_crown = grove & ~orange_trunk
fruits = [keep(fillholes((R > 185) & (G > 70) & (G < 175) & (B < 90) & disc(x, y, r), 8) | disc(x, y, r - 1.2) & (R > 150) & (B < 110), 6) for x, y, r in ((133, 473, 4.6), (126, 470, 4), (113, 465, 4.8), (103, 467, 4.8), (94, 476, 6.4), (76, 465, 6.6))]
print('laranjas', [int(f.sum()) for f in fruits])
stone = cut((306, 214, 352, 282), (335, 235), (335, 272), (334, 250)); shrine = stone | (cut((290, 240, 330, 282), (318, 262), (305, 255), (312, 270), size=20))
bench = cut((308, 314, 360, 366), (330, 335), (320, 345), (348, 345), (325, 325))
lampw = cut((32, 276, 58, 360), (44, 290), (44, 320), (44, 350)); lampe = cut((350, 278, 376, 376), (363, 295), (363, 330), (363, 368))
gate_w = cut((168, 38, 190, 88), (179, 48), (179, 70)); gate_e = cut((216, 38, 236, 88), (226, 48), (226, 70))
pil_w = cut((136, 486, 166, 566), (151, 495), (151, 530), (151, 508)); banner = cut((232, 512, 264, 558), (246, 530), (246, 545), (246, 520)) | (box(230, 514, 262, 522) & (L < 150) & (R > B))
pil_e = cut((224, 488, 256, 566), (239, 496), (236, 530), (239, 508)) | banner
rock = cut((212, 470, 246, 500), (228, 488)); yellow = cut((204, 458, 232, 484), (215, 470), (222, 472), size=20) & ~rock
flowers = cut((246, 470, 346, 514), (262, 495), (310, 485), (330, 500), (285, 500), (300, 505), size=40)
solid = np.logical_or.reduce([fountain, hort, bed, big, mid, cherry, grove, shrine, bench, lampw, lampe, gate_w, gate_e, pil_w, pil_e, rock, yellow, flowers])
field = poly((188, 40), (217, 40), (219, 84), (300, 84), (322, 96), (376, 96), (376, 420), (344, 440), (330, 470), (262, 470), (236, 472), (212, 462), (206, 480), (228, 512), (224, 556), (236, 599), (130, 599), (160, 566), (164, 500), (140, 486), (140, 516), (60, 516), (60, 380), (48, 372), (34, 356), (52, 340), (44, 260), (40, 240), (100, 240), (150, 214), (148, 170), (120, 118), (140, 84), (186, 84))
grass = np.logical_or.reduce([l.s(p) for p in ((110, 235), (110, 420), (290, 220), (290, 420), (330, 300), (60, 260), (240, 200), (255, 165), (130, 120), (250, 440), (290, 380), (60, 372), (170, 110), (230, 170), (195, 230), (120, 330), (240, 350), (188, 340), (175, 440), (180, 540), (200, 70), (180, 200), (100, 300), (280, 300), (150, 265))])
l.ground((grass | poly((112, 246), (258, 246), (304, 276), (304, 360), (262, 392), (112, 392), (70, 360), (70, 276)) | poly((168, 84), (222, 84), (262, 150), (214, 214), (214, 250), (160, 250), (164, 214), (188, 176), (134, 130)) | poly((160, 390), (214, 390), (200, 450), (228, 512), (226, 560), (236, 599), (130, 599), (162, 556), (164, 510), (140, 470)) | poly((262, 168), (304, 188), (352, 190), (352, 212), (308, 238), (292, 262), (262, 246), (212, 246), (214, 216), (252, 196))) & field, 200, 300, block=solid)
def put(n, role, foot, rad, m, **k): return l.piece(n, role, foot, rad, m & (l.layer == 0), **k)
put('fountain', 'fountain', (102, 212), (44, 10), fountain & ~(pool | bowl | jets), near=(152, 224))
l.move('calm', pool & (l.layer == 0), piece='fountain', fps=5); l.move('calm', bowl & (l.layer == 0), piece='fountain', fps=5); l.move('fall', jets & (l.layer == 0), piece='fountain')
put('hydrangea', 'flower', (163, 211), (20, 5), hort, crown=hort, leaves=5, near=(180, 226)); put('bed_w', 'flower', (72, 238), (28, 6), bed, crown=bed, leaves=5, near=(84, 252))
put('bed_e', 'flower', (300, 512), (44, 6), flowers, crown=flowers, leaves=7, near=(290, 458)); put('daisies', 'flower', (217, 480), (11, 4), yellow, crown=yellow, leaves=2, near=(244, 460))
put('oldtree', 'tree', (36, 181), (16, 6), big, crown=big_crown, leaves=9, near=(110, 240)); put('roundtree', 'tree', (270, 149), (9, 4), mid, crown=mid_crown & (Y < 138), leaves=6, near=(262, 168))
put('cherry', 'tree', (370, 220), (12, 5), cherry, crown=cherry_crown, leaves=9, near=(340, 208))
put('orangetree', 'fruittree', (14, 584), (24, 8), grove & ~np.logical_or.reduce(fruits), crown=orange_crown & ~np.logical_or.reduce(fruits), leaves=12, near=(140, 452), picks=[f & (l.layer == 0) for f in fruits])
put('shrine', 'statue', (336, 279), (18, 5), shrine, near=(324, 296)); put('bench', 'bench', (334, 362), (22, 5), bench, near=(320, 380)); put('rock', 'rock', (228, 498), (13, 4), rock, near=(250, 458))
put('lamp_w', 'lamp', (44, 357), (7, 4), lampw, near=(66, 372)); put('lamp_e', 'lamp', (363, 373), (8, 4), lampe, near=(346, 384))
put('gate_nw', 'prop', (179, 85), (9, 4), gate_w); put('gate_ne', 'prop', (226, 85), (9, 4), gate_e); put('gate_sw', 'prop', (151, 563), (11, 4), pil_w); put('gate_se', 'prop', (239, 563), (12, 4), pil_e & ~banner)
l.move('cloth', banner & (l.layer == 0), piece='gate_se')
stream = keep(water & box(0, 178, 56, 392) & (l.layer == 0), 20); print('riacho', stream.sum()); l.move('fall', stream, flow=[-.25, 1], fps=7)
l.contact('kiosk', (345, 94), (330, 208)); l.contact('pond', (36, 262), (60, 262))
free = lambda m: keep(m & (l.layer == 0), 16)
for p, n, b in (((25, 105), 0, (0, 0, 1, 1)), ((362, 245), 4, (348, 222, 376, 266)), ((8, 180), 3, (0, 160, 22, 200)), ((50, 150), 4, (38, 136, 66, 180)), ((16, 150), 3, (0, 132, 28, 172)), ((30, 340), 4, (14, 324, 68, 356)), ((60, 580), 7, (18, 548, 124, 600)), ((330, 570), 8, (262, 526, 376, 600)), ((358, 415), 5, (338, 396, 376, 452)), ((364, 480), 4, (346, 462, 376, 512)), ((310, 60), 4, (296, 44, 326, 88)), ((132, 50), 2, (120, 40, 148, 62)), ((320, 22), 5, (284, 6, 354, 48)), ((24, 44), 1, (12, 38, 36, 50)), ((49, 44), 1, (38, 38, 60, 50)), ((212, 40), 3, (190, 6, 220, 60)), ((60, 100), 2, (0, 118, 24, 136))):
    if not n: continue
    m = free(l.s(p) & box(*b))
    if 30 < m.sum() < 8000: l.edge(m, n)
    else: print('folha', p, m.sum())
W1 = (255, 196, 110)
l.glow('lamp', (18, 18), W1, (44, 292), (363, 296), (273, 31)); l.glow('water', (30, 14), (120, 220, 240), (102, 172), light=('#9fe6f2', 10))
l.r['marks'] = {'basin': [[131, 173]], 'crowns': [[48, 84], [292, 128], [15, 432], [248, 104]], 'butterflies': [[74, 236], [318, 246], [328, 420]],
                'perches': [[80, 215], [55, 214], [318, 257], [304, 250], [350, 414], [346, 430]]}
l.ring('mato', fixed={12: (203, 62, 'portao'), 4: (188, 590, 'portao'), 8: (36, 300, 'agua'), 9: (34, 246, 'agua')})
l.r['loot'] = {'crate': [96, 432], 'pile': [282, 446]}
l.homes((188, 250), (120, 300), (256, 300), (150, 360), (226, 360), (188, 420), (290, 240), (290, 410))
l.save(); mostra = __import__('mostra').mostra; mostra('praca', TMP / 'zz_praca.png')
