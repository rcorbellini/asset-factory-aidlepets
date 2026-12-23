"""Apêndices articulados e paletas de afinidade dos três primeiros personagens."""

import copy
import json
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw

PRIMARY = {"mino": "rocha", "breu": "sombra", "brotinho": "folha"}
# Cada linha usa o tom do contorno, sombra, meio-tom, luz e brilho.
RAMPS = {
    "brasa": "531932 ae2b29 f05a23 ffaf30 fff498",
    "mare": "102a59 135599 159ecc 49e3ed cffff7",
    "folha": "113b30 247547 64ad30 b7e644 f7ffa3",
    "raio": "4b2740 a55324 f49e19 ffe441 fffff1",
    "rocha": "28243d 514964 877992 c6adb4 f8e5cc",
    "sombra": "241337 49206a 863ab6 d978ff f5ceff",
}
# As raízes ficam no canto inferior direito. Cada ponta tem uma nervura própria.
OUTLINES = {
    "brasa": [
        (1, 1),
        (7, 5),
        (8, 9),
        (10, 5),
        (14, 11),
        (14, 16),
        (10, 18),
        (4, 16),
        (1, 11),
        (4, 12),
        (2, 8),
    ],
    "mare": [
        (0, 4),
        (7, 5),
        (11, 9),
        (15, 17),
        (10, 18),
        (8, 15),
        (3, 15),
        (5, 12),
        (0, 10),
        (3, 9),
    ],
    "folha": [
        (0, 2),
        (7, 3),
        (11, 6),
        (13, 10),
        (12, 14),
        (15, 18),
        (9, 16),
        (5, 15),
        (2, 12),
        (3, 10),
        (1, 9),
    ],
    "raio": [
        (1, 1),
        (9, 5),
        (8, 8),
        (13, 7),
        (12, 11),
        (16, 17),
        (9, 17),
        (5, 12),
        (7, 11),
        (1, 9),
        (5, 8),
    ],
    "rocha": [
        (0, 6),
        (4, 5),
        (8, 9),
        (9, 3),
        (13, 6),
        (14, 13),
        (16, 17),
        (9, 18),
        (3, 15),
    ],
    "sombra": [
        (2, 0),
        (10, 4),
        (14, 10),
        (14, 17),
        (10, 18),
        (8, 13),
        (5, 15),
        (5, 11),
        (0, 13),
        (3, 8),
        (6, 8),
    ],
}
VEINS = {
    "brasa": [(6, 8), (10, 13), (10, 16), (6, 14), (5, 11), (7, 12)],
    "mare": [(3, 6), (9, 9), (12, 15), (6, 10), (3, 10), (6, 9)],
    "folha": [(2, 4), (8, 7), (10, 12), (6, 9), (4, 10), (5, 7)],
    "raio": [
        (4, 4),
        (8, 6),
        (6, 9),
        (11, 9),
        (10, 12),
        (13, 15),
        (7, 12),
        (9, 10),
        (4, 9),
        (6, 8),
    ],
    "rocha": [(2, 7), (4, 7), (10, 14), (11, 6), (12, 10), (12, 16), (8, 15)],
    "sombra": [(5, 3), (10, 6), (12, 12), (9, 9), (6, 10), (8, 7)],
}


def appendage(kind, element):
    ink, shade, mid, light, shine = ["#" + s for s in RAMPS[element].split()]
    tile = Image.new("RGBA", (18, 20))
    d = ImageDraw.Draw(tile)
    d.polygon(OUTLINES[element], fill=shade, outline=ink)
    d.polygon(VEINS[element], fill=light)
    d.line([(9, 11), (11, 14), (14, 16)], mid, 2)
    d.point(VEINS[element][0], shine)
    if kind == "brotinho":
        # A corola cresce a partir da haste. Os botões de Maré pendem como gotas.
        d.rectangle((0, 0, 17, 19), fill=(0, 0, 0, 0))
        d.line([(14, 17), (9, 15), (7, 11), (7, 7)], "#143f2c", 3)
        d.line([(14, 16), (10, 15), (8, 11), (8, 7)], "#82c438")
        d.polygon(
            [(10, 15), (12, 10), (16, 9), (14, 13)], fill="#9ed641", outline="#285930"
        )
        petals = {
            "mare": [(3, 9), (7, 11), (11, 9)],
            "brasa": [(3, 5), (7, 2), (11, 5), (7, 9)],
            "sombra": [(3, 4), (10, 4), (11, 9), (4, 10)],
            "rocha": [(3, 7), (7, 4), (11, 7), (7, 10)],
            "raio": [(2, 6), (6, 2), (11, 4), (11, 9), (5, 11)],
        }[element]
        for x, y in petals:
            if element in ("mare", "sombra"):
                d.ellipse((x - 2, y - 3, x + 2, y + 2), fill=mid, outline=ink)
            else:
                d.polygon(
                    [
                        (x, y - 2),
                        (x + 3, y),
                        (x + 1, y + 3),
                        (x - 2, y + 2),
                        (x - 2, y),
                    ],
                    fill=mid,
                    outline=ink,
                )
            d.line((x - 1, y, x, y - 1), light)
            d.point((x, y - 1), shine)
        d.ellipse((5, 5, 9, 9), fill="#ffc537", outline=shade)
        d.point((7, 6), "#fffada")
    elif kind == "mino":
        d.rectangle((0, 0, 17, 19), fill=(0, 0, 0, 0))
        for x, y, w in {
            "brasa": [(3, 6, 3), (9, 1, 4), (14, 8, 2)],
            "mare": [(3, 8, 3), (10, 4, 4)],
            "sombra": [(4, 2, 3), (11, 7, 4)],
            "folha": [(2, 10, 2), (6, 5, 3), (12, 2, 3)],
            "raio": [(4, 5, 2), (9, 0, 3), (14, 6, 2)],
        }[element]:
            d.polygon(
                [(x, y), (x + w, y + 4), (14, 16), (10, 17), (x - w, y + 5)],
                fill=shade,
                outline=ink,
            )
            d.polygon([(x, y + 1), (x + w - 1, y + 4), (12, 15), (x, y + 6)], fill=mid)
            d.line((x, y + 2, x - w + 1, y + 5), shine)
            d.line((x - w + 1, y + 5, 11, 15), light)
        d.line([(7, 14), (11, 17), (16, 14)], ink, 2)
        d.line([(8, 14), (11, 16), (15, 14)], light)
    else:
        d.line([(6, 14), (10, 16), (14, 15)], ink, 2)
        d.line([(7, 13), (10, 15), (13, 14)], light)
    return tile


def color_map(folder, kind):
    with Image.open(folder / "pose-idle-body.png") as img:
        colors = {
            rgb[:3]
            for _, rgb in img.convert("RGBA").getcolors(img.width * img.height)
            if rgb[3]
        }
    maps = {}
    for key, ramp in RAMPS.items():
        palette = [ImageColor.getrgb("#" + c) for c in ramp.split()]
        lut = {}
        for rgb in sorted(colors):
            r, g, b = rgb
            if (
                max(rgb) < 48
                or min(rgb) > 202
                or max(rgb) - min(rgb) < 10
                and kind != "mino"
            ):
                continue
            glow = kind == "breu" and r > b * 1.45 and r > 115
            if key == PRIMARY[kind] and not glow or kind == "breu" and key == "brasa":
                continue
            mix = 0.88 if glow else (0.40 if kind == "mino" else 0.30)
            tone = palette[min(4, round((r + g * 2 + b) / 240))]
            lut["#{:02x}{:02x}{:02x}".format(*rgb)] = "#{:02x}{:02x}{:02x}".format(
                *tuple(round(c * (1 - mix) + t * mix) for c, t in zip(rgb, tone))
            )
        maps[key] = lut
    return maps


def install(folder, model, kind):
    if kind not in PRIMARY:
        return
    primary = PRIMARY[kind]
    model["affinityColors"] = color_map(folder, kind)
    model["primary"] = primary
    model["factory"].pop("element2", None)
    model["layers"] = [l for l in model["layers"] if not l["id"].startswith("growth-")]
    for element in RAMPS:
        if element == primary:
            continue
        name = "growth-" + element
        im = appendage(kind, element)
        im.resize((144, 160), Image.Resampling.NEAREST).save(folder / (name + ".png"))
        model["layers"].append(
            {
                "id": name,
                "src": name + ".png",
                "anchor": "growth",
                "x": -104,
                "y": -128,
                "z": 45,
                "when": {"element2": element},
            }
        )
    for pose, seq in model["animations"].items():
        for i, frame in enumerate(seq["frameData"]):
            a = frame["anchors"]
            x, y = a["eyes"]
            ox, oy = {"mino": (-14, 1), "brotinho": (-12, 0), "breu": (-16, 2)}[kind]
            # O ápice acompanha a respiração sem atravessar os olhos ou a margem.
            sway = (
                (0, -1, -2, -1, 0, 1, 2, 1)[i % 8]
                if pose in ("walk", "run", "power")
                else (0, 0, -1, -1)[i % 4]
            )
            a["growth"] = [max(104, x + 8 * ox), max(128, y + 8 * (oy + sway))]
    model["frames"] = model["animations"]["attack"]["frameData"]


def ages(folder, model):
    """Mantém os atlas em um só lugar. Cada fase usa sua escala e seu emblema."""
    for age, scale in (("child", 0.68), ("young", 0.84)):
        sub = folder / age
        sub.mkdir(exist_ok=True)
        m = copy.deepcopy(model)
        m.update(stage=age, sceneScale=scale)
        m["factory"]["stage"] = {"child": "filhote", "young": "jovem"}[age]
        for layer in m["layers"]:
            if layer.get("when", {}).get("card"):
                layer["src"] = f"../../emblemas/{m['primary']}-{age}.png"
            else:
                layer["src"] = "../" + layer["src"]
        for seq in m["animations"].values():
            for layer in seq["overrides"].values():
                layer["src"] = "../" + layer["src"]
        save(sub, m)


def save(folder, model):
    (folder / "manifest.json").write_text(
        json.dumps(model, indent=1, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pets", type=Path)
    args = parser.parse_args()
    for kind in PRIMARY:
        folder = args.pets / kind
        model = json.loads((folder / "manifest.json").read_text())
        install(folder, model, kind)
        ages(folder, model)
        save(folder, model)
