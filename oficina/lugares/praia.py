from autor import *
l = Lugar('praia', 'r7/praia_74.png')
A = l.art.astype(int); R, G, B = A[..., 0], A[..., 1], A[..., 2]; Y, X = np.mgrid[0:H, 0:W]
sand = (R > B - 12) & (l.light() > 128) & (Y > 90) | l.s((200, 250)) | l.s((200, 480)); shade = l.s((90, 230), (60, 225))
flat = (l.light() > 128) & (R > B - 12)
palm = ~flat & ~shade & box(0, 120, 102, 254) & ~box(28, 222, 102, 256) & ~box(0, 206, 14, 256) & ~box(66, 206, 102, 222)
trunk = (l.s((35, 215)) | l.s((24, 240), (36, 205)) | l.s((30, 225))) & poly((40, 176), (54, 184), (32, 218), (30, 254), (12, 254), (14, 222), (24, 196))
palm = keep(fillholes(palm | trunk | (~flat & box(66, 200, 82, 226) & ~shade), 60), 400, at=(48, 170))
rock = l.s((345, 200)) & box(318, 178, 372, 224); boat = (l.s((330, 390)) | l.s((284, 432)) | l.s((330, 412))) & box(270, 335, 370, 442)
shell = l.s((260, 493)); star = l.s((110, 481)); west = l.s((15, 415)) & box(0, 388, 44, 446)
rocks = l.s((20, 60)) | l.s((35, 75)) | l.s((55, 90)) | l.s((345, 68)) | l.s((366, 60)) | l.s((8, 32)) | l.s((45, 60))
sea = (Y < 136) & (B > R + 2) & ~rocks & ~((X < 74) & (Y > 100)); sea = keep(fillholes(sea, 40), at=(200, 60)) & ~rocks
leaves_w = l.s((55, 490)) | l.s((90, 530)) | l.s((40, 570)) | l.s((140, 570)); leaves_e = l.s((300, 560)) | l.s((250, 565)) | l.s((350, 500))
solid = palm | rock | boat | shell | star | west | rocks | sea | leaves_w | leaves_e | l.s((13, 262)) | l.s((350, 110)) | l.s((320, 138)) | l.s((362, 205)) | l.s((355, 290))
l.ground((sand | shade) & (Y > 96), 120, 300, block=solid | trunk)
l.piece('palm', 'palm', (24, 252), (12, 5), palm, crown=palm & (Y < 226) & ~trunk, leaves=6, near=(52, 266))
l.piece('rock', 'rock', (345, 220), (24, 6), rock, near=(336, 236), climb=32)
l.piece('boat', 'boat', (318, 424), (30, 9), boat, near=(276, 404))
l.piece('shell', 'shell', (261, 502), (10, 3), shell, near=(240, 506)); l.piece('star', 'star', (109, 494), (12, 3), star, near=(134, 494))
l.piece('boulder', 'boulder', (18, 440), (22, 6), west, near=(56, 436), climb=36)
l.move('sea', sea, fps=5)
for p, n in (((300, 560), 11), ((365, 180), 2), ((340, 290), 2), ((10, 245), 2), ((12, 100), 2)):
    m = l.s(p) & (l.layer == 0)
    if 30 < m.sum() < 16000: l.edge(m, n)
    else: print('folha', p, m.sum())
m = (l.s((60, 530)) | l.s((90, 530))) & (l.layer == 0) & (Y > 430); l.edge(m, 11)
def surf(x): return [x, max(y for y in range(60, 134) if l.layer[y, x] > 1) - 5]
for x in (140, 242): l.contact('pond', surf(x), (x, surf(x)[1] + 16))
l.ring(['mato', 'areia', 'mato', 'mato', 'areia', 'mato', 'mato', 'pedra', 'areia', 'mato', 'pedra', 'agua', 'agua', 'agua', 'pedra', 'pedra'], fixed={9: (14, 236, 'mato'), 11: (108, 92, 'agua'), 12: (182, 78, 'agua'), 13: (256, 92, 'agua')})
l.homes((130, 230), (246, 220), (120, 330), (250, 330), (160, 420), (220, 420), (188, 180), (188, 500))
l.r['marks'] = {'birds': [[55, 79], [150, 152], [344, 62], [286, 154]]}
l.save()
mostra = __import__('mostra').mostra; mostra('praia', TMP / 'zz.png')
