from autor import *
import cena_bosque as cb
# o Bosque aprovado: as mesmas máscaras do primeiro montador, agora na receita comum
l = Lugar.__new__(Lugar); l.place = 'bosque'; l.art = np.array(Image.open(cb.ART).convert('RGB')); l.layer = np.zeros((H, W), 'uint8'); l.n = 1; l.want = []
l.r = {'gap': 3, 'walk_from': 140, 'pieces': {}, 'edges': [], 'moves': [], 'lights': [], 'glows': {}, 'contacts': [], 'marks': {}, 'spawns': {'monsters': [], 'pets': []}}
art = l.art; ground = cb.find_ground(art); water = cb.find_water(art, ground); solid = ~ground & ~water; box, poly = cb.box, cb.poly
l.layer[ground] = 1
def thing(name, role, foot, radius, mask, leaves=(), near=None, **extra):
    mask = mask & solid; green = np.logical_or.reduce(leaves) & mask if leaves else np.zeros_like(mask)
    tips = [t for t in cb.tufts(art, green, leaves) if t.any()] if leaves else []
    body = mask & ~np.logical_or.reduce(tips) if tips else mask
    p = {'role': role, 'foot': list(foot), 'radius': list(radius), 'body': [l.new(body)]}
    if tips: p.update(leaves=[l.new(t) for t in tips], sway=1)
    p.update(extra); l.r['pieces'][name] = p
    if near: l.want.append((p, near))
top = cb.crown(art, box(0, 0, 229, 78)) & ~box(49, 38, 112, 78)
thing('oak', 'tree', (75, 172), (34, 9), top | poly((48, 40), (102, 40), (106, 86), (166, 118), (152, 156), (136, 176), (100, 190), (60, 198), (22, 190), (0, 162), (0, 128), (20, 98), (48, 90)),
      [top & z for z in (box(0, 0, 36, 54), box(37, 0, 86, 36), box(112, 0, 152, 26), box(136, 14, 168, 62), box(152, 48, 184, 76), box(169, 0, 229, 64))], (118, 200))
thing('lamp', 'lamp', (79, 223), (6, 3), box(70, 199, 88, 226), (), (98, 228)); thing('lampsouth', 'lamp', (292, 467), (6, 3), box(284, 441, 300, 470), (), (272, 470))
thing('log', 'fallenlog', (300, 516), (20, 8), poly((376, 398), (360, 408), (345, 430), (332, 452), (310, 462), (280, 486), (264, 506), (270, 524), (296, 538), (312, 530), (330, 506), (352, 478), (376, 458)))
thing('stone', 'rock', (215, 188), (8, 4), box(205, 175, 224, 192), (), (215, 200)); thing('boulder', 'boulder', (34, 329), (18, 6), box(13, 294, 55, 333), (), (46, 340), climb=26)
thing('berries', 'berrybush', (356, 376), (15, 5), poly((334, 316), (376, 312), (376, 384), (362, 380), (340, 374)), [box(334, 312, 376, 346), box(334, 346, 356, 376), box(356, 346, 376, 372)], (318, 380), fruits=[[342, 334], [358, 326], [364, 344], [346, 356]])
thing('thicket', 'bush', (12, 380), (22, 6), box(0, 314, 36, 384), [box(0, 314, 36, 344), box(0, 344, 36, 374)], (52, 386)); thing('shrub', 'bush', (10, 246), (22, 6), box(0, 184, 40, 250), [box(0, 184, 38, 214), box(0, 214, 40, 238)], (60, 250))
thing('fern', 'fern', (14, 446), (18, 5), box(0, 400, 46, 450), [box(0, 400, 46, 424), box(0, 424, 46, 448)], (62, 444))
thing('hedge', 'bush', (22, 566), (40, 8), poly((0, 450), (34, 450), (52, 480), (64, 506), (66, 524), (62, 558), (56, 599), (0, 599)), [box(0, 450, 52, 498), box(28, 498, 66, 530), box(0, 499, 66, 552)], (84, 510))
thing('frond', 'fern', (80, 562), (16, 5), box(56, 520, 112, 566) & ~box(104, 540, 112, 566) & ~(l.layer > 1), [box(56, 520, 84, 548), box(84, 520, 112, 548)], (108, 520))
thing('elder', 'tree', (350, 592), (34, 8), poly((304, 520), (330, 498), (376, 494), (376, 599), (330, 599), (322, 576), (304, 560)) & ~(l.layer > 1), [box(304, 494, 342, 548), box(342, 494, 376, 540), box(318, 540, 376, 578)], (282, 556))
right = cb.crown(art, box(286, 0, 349, 40)) & solid
row = poly((104, 536), (122, 534), (146, 560), (168, 552), (196, 584), (216, 560), (240, 580), (262, 566), (282, 556), (304, 562), (322, 580), (328, 599), (62, 599), (66, 566)) & solid & (l.layer == 0)
for z in (right, box(334, 178, 376, 248) & solid & (l.layer == 0), box(340, 256, 376, 314) & solid & (l.layer == 0), *cb.tufts(art, row, [box(66, 566, 100, 599), box(100, 536, 146, 570), box(146, 556, 194, 599), box(200, 562, 236, 599), box(240, 562, 282, 599), box(283, 556, 326, 599)])):
    if (z & (l.layer == 0)).any(): l.r['edges'].append(l.new(z & (l.layer == 0)))
fall = box(287, 142, 315, 186) & water; foam = water & (art.astype(int).sum(2) > 330) & ~fall; wet = water & (l.layer == 0)
l.move('fall', fall & wet, fps=8); l.move('foam', foam & wet, water=[44, 74, 116], fps=8); l.move('calm', wet & ~fall & ~foam, fps=8)
l.glow('lamp', (84, 60), (255, 186, 92), (79, 216), (292, 460)); l.contact('pond', (280, 206), (254, 226))
l.r['marks'] = {'leaves': [[30, 60], [120, 50], [196, 62], [320, 40], [330, 512], [30, 480]]}
l.ring('mato', fixed={14: (262, 204, 'agua'), 12: (188, 150, 'sombra')})
l.homes((130, 240), (236, 250), (110, 330), (270, 330), (150, 420), (226, 420), (188, 210), (188, 480))
l.save(); mostra = __import__('mostra').mostra; mostra('bosque', TMP / 'zz_bosque.png')
