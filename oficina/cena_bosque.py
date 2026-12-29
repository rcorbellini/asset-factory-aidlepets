"""Monta o pacote do Bosque na névoa a partir da pintura aprovada, sem GPU e sem outro repositório.

A pintura (docs/revisao-cenarios/bosque-nevoa.png, 376 × 600) já traz a luz e as sombras. Aqui ela vira o chão, as
peças que encobrem o bichinho, as folhas que balançam, a água em 16 quadros e a máscara de onde se pode andar.

    uv run python scripts/cena_bosque.py /tmp/bosque
    uv run python scripts/import_scene.py /tmp/bosque --place bosque
"""

import argparse
import hashlib
import heapq
import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ART = __import__("pathlib").Path.home() / "gerador-cenarios/bosque-nevoa.png"
W, H = 376, 600
FRAMES = 16


def poly(*points):
    im = Image.new("1", (W, H))
    ImageDraw.Draw(im).polygon(points, fill=1)
    return np.array(im)


def box(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def grow(mask, n=1):
    for _ in range(n):
        p = np.pad(mask, 1)
        mask = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return mask


def flood(ok, seed):
    out = np.zeros_like(ok)
    queue = deque([seed])
    out[seed] = True
    while queue:
        y, x = queue.popleft()
        for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= v < H and 0 <= u < W and ok[v, u] and not out[v, u]:
                out[v, u] = True
                queue.append((v, u))
    return out


def drop_small(mask, size):
    """Tira do desenho as manchas soltas: a relva pintada no chão não é obstáculo."""
    left, keep = mask.copy(), np.zeros_like(mask)
    for y, x in np.argwhere(mask):
        if left[y, x]:
            part = flood(left, (y, x))
            left &= ~part
            if part.sum() >= size:
                keep |= part
    return keep


def tufts(art, mask, zones):
    """Reparte a folhagem entre os cachos. A divisa cai nas frestas escuras: atravessar um pixel escuro custa caro."""
    light = art.astype(int).sum(2)
    cost = np.where(light < 190, 14, np.where(light < 260, 5, 1))
    owner = np.full(mask.shape, -1)
    queue = []
    for i, zone in enumerate(zones):
        ys, xs = np.nonzero(zone & mask & (cost == 1))
        if len(ys):
            k = np.argmin((ys - ys.mean()) ** 2 + (xs - xs.mean()) ** 2)
            heapq.heappush(queue, (0, int(ys[k]), int(xs[k]), i))
    while queue:
        d, y, x, i = heapq.heappop(queue)
        if owner[y, x] >= 0:
            continue
        owner[y, x] = i
        for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= v < H and 0 <= u < W and mask[v, u] and owner[v, u] < 0:
                heapq.heappush(queue, (d + int(cost[v, u]), v, u, i))
    return [owner == i for i in range(len(zones))]


def crown(art, zone):
    """A copa de perto é verde e tem contorno; a mata da névoa, atrás, puxa para o azul."""
    r, g, b = (art[..., i].astype(int) for i in range(3))
    core = drop_small(zone & (g > b + 6) & (g > r - 4), 40)
    ring = grow(core, 3) & zone & (r + g + b < 210)
    full = core | ring
    return ~drop_small(~full, 40)


def find_ground(art):
    r, g, b = (art[..., i].astype(int) for i in range(3))
    light = (r * 3 + g * 6 + b) // 10
    sage = (abs(r - g) < 16) & (r - b > 9) & (r - b < 74) & (light > 98) & (light < 200)
    # Sob o carvalho a sombra é mais fria. Longe dali, esse cinza é pedra.
    under = box(0, 90, 190, 200) & (abs(r - g) < 16) & (r - b > -8) & (g - b > 0) & (light > 84) & (light < 170)
    sage |= under
    lamps = box(60, 196, 100, 232) | box(272, 438, 312, 474)
    warm = lamps & (r > g) & (r - g < 40) & (light > 110) & (light < 205)
    ground = flood(sage | warm, (350, 188))
    return ~drop_small(~ground, 60)


def find_water(art, ground):
    r, g, b = (art[..., i].astype(int) for i in range(3))
    zone = poly((262, 62), (282, 52), (312, 52), (332, 68), (346, 80), (343, 96), (338, 112), (318, 118), (316, 142),
                (317, 180), (322, 196), (318, 219), (300, 219), (272, 200), (250, 186), (250, 172), (286, 164),
                (286, 142), (272, 132), (268, 116), (254, 100), (274, 92))
    return zone & ~ground & (b > r + 14) & (b >= g - 3)


def water_frames(art, water):
    """A queda desce em fios de luz, cada coluna no seu tempo; o poço oscila um pixel e a espuma da base pulsa.

    Rolar a queda inteira deixava uma faixa escura descendo na emenda. Os fios andam 3 pixels por quadro num passo de 24:
    em 16 quadros o laço fecha em toda coluna."""
    x0, y0, x1, y1 = 246, 50, 350, 222
    fall = box(287, 142, 315, 186) & water
    light = art.astype(int).sum(2)
    foam = water & (light > 330) & ~fall
    calm = water & ~fall & ~foam
    yy, xx = np.mgrid[0:H, 0:W]
    out = []
    for f in range(FRAMES):
        turn = 2 * np.pi * f / FRAMES
        shift = np.rint(1.4 * (np.sin(turn + yy * 0.55) - np.sin(yy * 0.55))).astype(int)
        src = np.clip(xx + shift, 0, W - 1)
        pic = art.copy()
        ok = calm & calm[yy, src]
        pic[ok] = art[yy, src][ok]
        thread = (yy - 3 * f + (xx // 2 * 37) % 24) % 24
        for on, colour, k in ((thread < 6, (198, 224, 236), 5), ((thread >= 6) & (thread < 9), (142, 184, 212), 4),
                              ((thread >= 14) & (thread < 20), (58, 96, 144), 4)):
            hit = fall & on & (yy > 144)
            pic[hit] = (pic[hit].astype(int) * (10 - k) + np.array(colour) * k) // 10
        # A espuma pulsa: cada gota some e volta na vez dela, sobre a água escura vizinha.
        away = foam & (((xx * 7 + yy * 13) % 16 - f) % 16 < 5)
        pic[away] = (pic[away].astype(int) * 2 + np.array([44, 74, 116])) // 3
        for i, (x, y, w) in enumerate(((276, 74, 7), (300, 88, 9), (290, 106, 8), (318, 100, 6), (290, 210, 7), (268, 192, 5))):
            k = (f + i * 5) % 16
            if k < 6:
                row = slice(x + k // 2, x + k // 2 + w - abs(k - 3))
                pic[y, row] = np.where(calm[y, row][:, None], [104, 142, 176], pic[y, row])
        rgba = np.dstack([pic, water * 255]).astype("uint8")
        out.append(Image.fromarray(rgba[y0:y1, x0:x1]))
    return [x0, y0], out


def build(out):
    art = np.array(Image.open(ART).convert("RGB"))
    ground = find_ground(art)
    water = find_water(art, ground)
    solid = ~ground & ~water
    terrain = art.copy()
    images, assets, instances = {}, {}, []

    def cut(name, mask):
        ys, xs = np.nonzero(mask)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        rgba = np.dstack([art, mask * 255]).astype("uint8")
        images[name] = Image.fromarray(rgba[y0:y1, x0:x1])
        return int(x0), int(y0), int(x1 - x0), int(y1 - y0)

    def thing(name, role, foot, radius, mask, leaves=(), sway=1):
        """Um objeto: o corpo firme e os cachos que balançam por cima. Embaixo de cada cacho fica a sombra da copa."""
        mask = mask & solid
        parts, boxes = [], []
        moving = np.zeros_like(mask)
        green = np.logical_or.reduce(leaves) & mask if leaves else moving
        for i, tip in enumerate(tufts(art, green, leaves)):
            if not tip.any():
                continue
            moving |= tip
            boxes.append((f"{name}-leaf-{i}", tip, "leaf", sway, 37 + 5 * i, 7 * i))
        body = mask & ~moving
        if not body.any():
            body = mask
        boxes.insert(0, (f"{name}-base", body, "fixed", 0, 42, 0))
        cuts = [(key, *cut(key, m), role_, a, p, f) for key, m, role_, a, p, f in boxes]
        left, top = min(c[1] for c in cuts), min(c[2] for c in cuts)
        for key, x, y, w, h, kind, amplitude, period, phase in cuts:
            parts.append({"file": key, "at": [x - left, y - top], "pivot": [w // 2, h - 1], "role": kind,
                          "amplitude": amplitude, "period": period, "phase": phase})
        terrain[moving] = (terrain[moving] * 0.62).astype("uint8")
        # O apoio conta do canto da peça. O formato não aceita apoio fora dela.
        assets[name] = {"anchor": [foot[0] - left, foot[1] - top], "radius": list(radius), "role": role, "parts": parts}
        instances.append([name, *foot])

    top = crown(art, box(0, 0, 229, 78)) & ~box(49, 38, 112, 78)
    thing("oak", "tree", (75, 172), (34, 9),
          top | poly((48, 40), (102, 40), (106, 86), (166, 118), (152, 156),
              (136, 176), (100, 190), (60, 198), (22, 190), (0, 162), (0, 128), (20, 98), (48, 90)),
          [top & z for z in (box(0, 0, 36, 54), box(37, 0, 86, 36), box(112, 0, 152, 26), box(136, 14, 168, 62),
                             box(152, 48, 184, 76), box(169, 0, 229, 64))], 1)
    thing("lamp", "lamp", (79, 223), (6, 3), box(70, 199, 88, 226))
    thing("lampsouth", "lamp", (292, 467), (6, 3), box(284, 441, 300, 470))
    thing("log", "fallenlog", (300, 516), (20, 8),
          poly((376, 398), (360, 408), (345, 430), (332, 452), (310, 462), (280, 486), (264, 506), (270, 524), (296, 538),
               (312, 530), (330, 506), (352, 478), (376, 458)))
    thing("stone", "rock", (215, 188), (8, 4), box(205, 175, 224, 192))
    thing("boulder", "boulder", (34, 329), (18, 6), box(13, 294, 55, 333))
    thing("berries", "berrybush", (356, 376), (15, 5), poly((334, 316), (376, 312), (376, 384), (362, 380), (340, 374)),
          [box(334, 312, 376, 346), box(334, 346, 356, 376), box(356, 346, 376, 372)])
    thing("thicket", "bush", (12, 380), (22, 6), box(0, 314, 36, 384), [box(0, 314, 36, 344), box(0, 344, 36, 374)])
    thing("shrub", "bush", (10, 246), (22, 6), box(0, 184, 40, 250), [box(0, 184, 38, 214), box(0, 214, 40, 238)])
    thing("fern", "fern", (14, 446), (18, 5), box(0, 400, 46, 450), [box(0, 400, 46, 424), box(0, 424, 46, 448)])
    thing("hedge", "bush", (22, 566), (40, 8), poly((0, 450), (34, 450), (52, 480), (64, 506), (66, 524), (62, 558), (56, 599), (0, 599)),
          [box(0, 450, 52, 498), box(28, 498, 66, 530), box(0, 499, 66, 552)])
    thing("frond", "fern", (80, 562), (16, 5), box(56, 520, 112, 566) & ~box(104, 540, 112, 566), [box(56, 520, 84, 548), box(84, 520, 112, 548)])
    thing("elder", "tree", (350, 592), (34, 8), poly((304, 520), (330, 498), (376, 494), (376, 599), (330, 599), (322, 576), (304, 560)),
          [box(304, 494, 342, 548), box(342, 494, 376, 540), box(318, 540, 376, 578)])

    # Onde os pés param para usar cada coisa, no ponto livre mais próximo.
    # Os pés não encostam na folhagem: há três pixels de folga em volta do que é firme.
    walk = ground & ~grow(solid | water, 3)
    walk[:140] = False
    free = np.argwhere(walk & ~grow(~walk, 5))
    for name, x, y in (("berries", 318, 380), ("thicket", 52, 386), ("shrub", 60, 250), ("fern", 62, 444), ("hedge", 84, 510),
                       ("frond", 108, 520), ("elder", 282, 556), ("boulder", 46, 340), ("oak", 118, 200), ("stone", 215, 200),
                       ("lamp", 98, 228), ("lampsouth", 272, 470)):
        v, u = free[np.argmin((free[:, 0] - y) ** 2 + (free[:, 1] - x) ** 2)]
        assets[name]["approach"] = [int(u), int(v)]
    assets["boulder"]["climb"] = 13

    # Quatro frutas no arbusto da direita. Cada uma some quando o bichinho a colhe.
    skins = {".": None, "k": (58, 22, 44), "r": (186, 48, 58), "h": (240, 122, 96), "d": (132, 32, 58), "l": (118, 142, 62)}
    dots = ["..kl..", ".krrk.", "krhrrk", "krrrdk", ".kddk.", "..kk.."]
    fruit = Image.new("RGBA", (6, 6))
    for j, row in enumerate(dots):
        for i, key in enumerate(row):
            if skins[key]:
                fruit.putpixel((i, j), (*skins[key], 255))
    bush = assets["berries"]
    fx, fy = 356 - bush["anchor"][0], 376 - bush["anchor"][1]
    for i, (x, y) in enumerate(((342, 334), (358, 326), (364, 344), (346, 356))):
        images[f"berry-{i}"] = fruit
        bush["parts"].append({"file": f"berry-{i}", "at": [x - fx, y - fy], "pivot": [3, 5], "role": "fruit", "amplitude": 1,
                              "period": 33, "phase": i})

    # O clarão dos lampiões, em degraus, para pulsar por cima da luz que já está na pintura.
    glow = Image.new("RGBA", (84, 60))
    d = ImageDraw.Draw(glow)
    for k, a in enumerate((16, 26, 38, 54)):
        d.ellipse((k * 9, k * 7, 83 - k * 9, 59 - k * 7), fill=(255, 186, 92, a))
    images["glow"] = glow
    assets["glow"] = {"anchor": [42, 30], "radius": [1, 1], "role": "glow", "parts": [
        {"file": "glow", "at": [0, 0], "pivot": [42, 59], "role": "fixed", "amplitude": 0, "period": 42, "phase": 0}]}
    instances += [["glow", 79, 216], ["glow", 292, 460]]

    layers = [{"file": "terrain", "at": [0, 0], "pivot": [188, 599], "role": "fixed", "amplitude": 0, "period": 42, "phase": 0}]
    # A folhagem da moldura que ninguém alcança balança junto do chão.
    right = crown(art, box(286, 0, 349, 40))
    row = poly((104, 536), (122, 534), (146, 560), (168, 552), (196, 584), (216, 560), (240, 580), (262, 566), (282, 556), (304, 562),
               (322, 580), (328, 599), (62, 599), (66, 566)) & solid
    sides = box(334, 178, 376, 248) & solid, box(340, 256, 376, 314) & solid
    edges = [right, *sides, *tufts(art, row, [box(66, 566, 100, 599), box(100, 536, 146, 570), box(146, 556, 194, 599),
                                              box(200, 562, 236, 599), box(240, 562, 282, 599), box(283, 556, 326, 599)])]
    for i, zone in enumerate(edges):
        x, y, w, h = cut(f"edge-{i}", zone)
        terrain[zone] = (terrain[zone] * 0.62).astype("uint8")
        layers.append({"file": f"edge-{i}", "at": [x, y], "pivot": [w // 2, h - 1], "role": "grass", "amplitude": 1,
                       "period": 29 + i * 3, "phase": i * 6})

    images["terrain"] = Image.fromarray(terrain)
    images["walkable"] = Image.fromarray((walk * 255).astype("uint8")).convert("RGB")
    at, frames = water_frames(art, water)
    names = [f"stream-{i:02}" for i in range(FRAMES)]
    images.update(zip(names, frames))

    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, im in images.items():
        im.save(out / f"{name}.png")
        files[name] = hashlib.sha256((out / f"{name}.png").read_bytes()).hexdigest()
    doc = {
        "format": 1, "size": [W, H], "shaded": True, "collision": "walkable", "layers": layers, "assets": assets,
        "instances": instances, "contacts": [{"role": "pond", "point": [280, 206], "approach": [254, 226]}],
        "stream": {"at": at, "fps": 8, "frames": names}, "files": files,
    }
    (out / "bundle.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    return ground, water


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out", type=Path)
    build(p.parse_args().out)
