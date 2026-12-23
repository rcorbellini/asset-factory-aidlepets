"""Articulação de bolotas e golens com sete peças numa guia quadrada transparente."""

import math

import numpy as np
from PIL import Image, ImageDraw

import cardline_spec as spec
import sprout_rig

# Caixas em milésimos da prancha. As medidas de destino são pixels da grade de 48.
PARTS = {
    "body": ((0, 0, 610, 710), (30, 36)),
    "earL": ((615, 0, 800, 710), (9, 14)),
    "earR": ((800, 0, 1000, 710), (10, 14)),
    "handL": ((0, 710, 260, 1000), (10, 10)),
    "handR": ((260, 710, 520, 1000), (10, 10)),
    "footL": ((520, 710, 770, 1000), (11, 7)),
    "footR": ((770, 710, 1000, 1000), (11, 7)),
}
CONTACTS = {"drink": (8, 125, False), "pick": (8, 125, False)}
LAYERS = ("base", "body", "fists", "light")
INK = "#101425"
ICE = "#8ffafa"


GOLEM = {
    "body": ((0, 0, 610, 690), (32, 30)),
    "hornL": ((615, 0, 800, 690), (7, 10)),
    "hornR": ((800, 0, 1000, 690), (7, 10)),
    "handL": ((0, 690, 252, 1000), (13, 12)),
    "handR": ((252, 690, 500, 1000), (13, 12)),
    "footL": ((500, 690, 746, 1000), (12, 8)),
    "footR": ((746, 690, 1000, 1000), (12, 8)),
}


def split(image, rig=None):
    from character import isolate

    if (
        image.width != image.height
        or image.width < 256
        or image.convert("RGBA").getchannel("A").getextrema()[0] >= 128
    ):
        raise ValueError("Use a prancha quadrada transparente com sete peças.")
    parts = {}
    boxes = {"breu": GOLEM, "brotinho": sprout_rig.PARTS}.get(rig, PARTS)
    for name, (box, size) in boxes.items():
        crop = image.crop(tuple(round(n * image.width / 1000) for n in box))
        if not crop.convert("RGBA").getbbox():
            raise ValueError(f"Falta a peça {name} na prancha.")
        piece = isolate(crop)
        if piece.width < 8 or piece.height < 8:
            raise ValueError(f"Confira a peça {name}.")
        tile = piece.resize(size, Image.Resampling.BOX)
        tile.putalpha(tile.getchannel("A").point(lambda a: 255 if a >= 115 else 0))
        parts[name] = tile
    # Uma rampa para todas as peças evita saltos de cor nas juntas.
    samples = np.vstack(
        [np.asarray(p)[np.asarray(p)[:, :, 3] > 0, :3] for p in parts.values()]
    )
    palette = Image.fromarray(samples[None]).quantize(30, kmeans=4)
    for name, p in parts.items():
        rgb = (
            p.convert("RGB")
            .quantize(palette=palette, dither=Image.Dither.NONE)
            .convert("RGBA")
        )
        rgb.putalpha(p.getchannel("A"))
        parts[name] = rgb
    return parts


def expression(body, clip, i):
    p = body.copy()
    d = ImageDraw.Draw(p)
    happy = clip in ("victory", "happy")
    shut = (
        clip in ("sleep", "defeat", "hurt")
        or (clip == "blink" and i in (1, 2))
        or (clip == "drink" and 3 <= i <= 5)
    )
    if shut or happy:
        for x, y in [(14, 17), (22, 17)]:
            d.rectangle((x, y - 1, x + 3, y + 3), fill="#9daabd")
            d.line(
                [
                    (x, y + int(happy)),
                    (x + 1, y + int(shut)),
                    (x + 2, y + int(shut)),
                    (x + 3, y + int(happy)),
                ],
                fill=INK,
            )
    if clip in ("angry", "guard", "attack", "critical"):
        d.line((13, 14, 18, 16), fill=INK)
        d.line((22, 16, 26, 14), fill=INK)
    if clip == "sad":
        d.line((13, 16, 17, 14), fill=INK)
        d.line((22, 14, 26, 16), fill=INK)
        d.line((15, 21, 15, 22), fill=ICE)
    if happy or (clip in ("drink", "eat") and i % 4 in (1, 2)):
        d.rectangle((19, 21, 21, 22), fill=INK)
        d.line((19, 22, 20, 22), fill="#ed8871")
    elif clip in ("sad", "defeat", "angry", "hurt"):
        d.line((19, 21, 21, 21), fill=INK)
        d.line((19, 22, 21, 22), fill="#8997aa")
    return p


def golem_face(body, clip, i):
    face = body.copy()
    d = ImageDraw.Draw(face)
    shut = (
        clip in ("sleep", "defeat", "hurt")
        or (clip == "blink" and i in (1, 2))
        or (clip == "drink" and 3 <= i <= 5)
    )
    for x, side in ((19, 1), (24, -1)):
        d.rectangle((x, 7, x + 2, 9), fill="#1c0c27")
        if shut:
            d.line((x, 9, x + 2, 9), fill="#633776")
        elif clip in ("happy", "victory", "sad"):
            rise = -1 if clip == "sad" else 1
            d.line([(x, 8), (x + 1, 8 - rise), (x + 2, 8)], fill="#ffe88a")
        else:
            d.rectangle((x, 7, x + 2, 8), fill="#ff9b2c")
            d.point((x + 1, 8), fill="#fff7b4")
            if clip in ("angry", "guard", "attack", "critical"):
                d.line((x + 1, 7, x + 1 + side, 7), fill="#1c0c27")
    return face


def render(parts, clip, i, rig=None):
    from character import MOTION, _effect, anchors

    golem = rig == "breu"
    layers = {k: Image.new("RGBA", (48, 48)) for k in LAYERS}
    dx, dy, bend, fx = MOTION[clip][i] if clip in MOTION else (0, 0, 0, None)
    if isinstance(bend, str):
        bend = {"lie": 7, "lie+": 8, "flat": 11}[bend]
    beat = (0, 1, 2, 4, 5, 4, 2, 0)[i] if clip in CONTACTS else 0
    if clip == "drink":
        bend = beat * 2
    x = 8 + dx + beat // 2
    y = 6 + max(-4, dy) + bend
    if golem:
        bend = min(9, bend)
        x = min(14, x)
        y = 11 + max(-3, dy) + bend
    # A sola fica presa durante a passada de apoio. O pé livre avança em arco.
    stride = (0, 2, 3, 2, 0, -2, -3, -2)[i % 8] if clip in ("walk", "run") else 0
    lift = (0, 2, 3, 2, 0, 0, 0, 0)
    jump = min(0, dy) if clip in ("victory", "happy", "critical", "dodge") else 0

    def place(layer, name, px, py, angle=0):
        tile = parts[name]
        if angle:
            rotated = tile.rotate(angle, resample=Image.Resampling.NEAREST, expand=True)
            px -= (rotated.width - tile.width) // 2
            py -= (rotated.height - tile.height) // 2
            tile = rotated
        px = max(1, min(47 - tile.width, px))
        py = max(1, min(46 - tile.height, py))
        layers[layer].alpha_composite(tile, (px, py))
        return px + tile.width // 2, py + tile.height - 1

    points = {}
    for left, side in [(True, "Left"), (False, "Right")]:
        sign = 1 if left else -1
        high = lift[(i + (0 if left else 4)) % 8] if clip in ("walk", "run") else 0
        travel = stride * sign
        if clip == "run":
            travel = round(travel * 1.5)
            high *= 2
        points["foot" + side] = place(
            "base",
            "foot" + side[0],
            (11 if left else 26) + travel + dx // 2,
            (38 if golem else 39) - high + jump,
        )
        if golem:
            place(
                "base",
                "horn" + side[0],
                x + (13 if left else 21),
                y - 6,
                sign * min(8, bend * 2),
            )
            continue
        tilt = sign * (min(58, bend * 6) + stride * 2 + (-8 if clip == "watch" else 0))
        place(
            "base", "ear" + side[0], x + (3 if left else 19), y - 4 + min(5, bend), tilt
        )
    body = (
        golem_face(parts["body"], clip, i)
        if golem
        else expression(parts["body"], clip, i)
    )
    if bend:
        body = body.resize((body.width, body.height - bend), Image.Resampling.NEAREST)
    layers["body"].alpha_composite(body, (x, y))
    arm = round(stride * 1.3)
    front = [x - 3 - arm, 28 + dy + abs(arm) // 2]
    back = [x + 24 + arm, 26 + dy - abs(arm) // 2]
    swing = (
        (0, -1, -3, -4, -3, 5, 24, 22, 15, 7, 2, 0)[i] if clip in spec.STRIKES else 0
    )
    if clip in ("attack", "critical"):
        front = [x - 2 + swing, 29 + dy - max(0, swing // 8)]
        back = [x + 24 - max(0, swing // 3), 26 + dy]
    if clip == "power":
        front = [x + 3 + max(0, swing // 2), 29 - abs(swing) // 9]
        back = [x + 26, 26 - max(0, swing // 6)]
    if clip == "guard":
        front, back = [x + 9, 24 + bend], [x + 21, 23 + bend]
    if clip in ("victory", "happy"):
        front[1] -= 10 - jump
        back[1] -= 10 - jump
    if clip == "eat":
        front = [x + 10, 26 + (i % 4)]
        back = [x + 22, 26 + (i % 4)]
    if clip == "pick":
        front = [x + beat * 4, 29 + beat]
    if clip in ("sleep", "defeat", "sad", "drink"):
        front[1] = 34
        back[1] = 33
    if golem:
        front[0] -= 2
        front[1] += 3
        back[1] += 4
        if clip == "eat":
            front = [x + 11, y + 11 + i % 3]
            back = [x + 22, y + 12 + i % 3]
        elif clip == "power":
            back[1] -= max(0, swing // 3)
        elif clip in ("attack", "critical"):
            front[1] -= max(0, swing // 4)
    for key, pos in [("Right", back), ("Left", front)]:
        plane = (
            "base"
            if key == "Right" and clip not in ("guard", "eat", "power")
            else "fists"
        )
        u, v = place(plane, "hand" + key[0], *pos)
        points["hand" + key] = (u, v - (5 if golem else 4))
    points["mouth"] = (x + 20, y + round(21 * (36 - bend) / 36))
    points["eyes"] = (x + 20, y + round(18 * (36 - bend) / 36))
    points["crest"] = (x + 16, y)
    points["core"] = (x + 20, y + round(26 * (36 - bend) / 36))
    if golem:
        points.update(
            mouth=(x + 22, y + round(11 * (30 - bend) / 30)),
            eyes=(x + 22, y + round(8 * (30 - bend) / 30)),
            crest=(x + 20, y - 6),
            core=(x + 21, y + round(19 * (30 - bend) / 30)),
        )
    points["contact"] = points["handLeft"] if clip == "pick" else points["mouth"]
    u, v = points["handLeft"] if clip in ("attack", "critical") else points["handRight"]
    points["projectile"] = (u + 4, v)
    if clip == "power" and 1 <= i <= 8:
        d = ImageDraw.Draw(layers["light"])
        for n in range(4):
            a = i * 0.57 + n * math.pi / 2
            px, py = (
                round(24 + math.cos(a) * (18 - i)),
                round(22 + math.sin(a) * (16 - i)),
            )
            d.polygon(
                [(px, py - 2), (px + 1, py), (px, py + 2), (px - 1, py)],
                fill=("#ff962d" if n % 2 else "#b466ff") if golem else ICE,
            )
            d.point((px, py), fill="white")
    if clip == "critical" and i in (6, 7):
        d = ImageDraw.Draw(layers["light"])
        for j in (-1, 1):
            d.line(
                (u + 2, v + j * 4, u + 4, v + j * (8 + i - 6)),
                fill="#ff962d" if golem else ICE,
                width=2,
            )
    if fx:
        for key in ("body", "base", "fists"):
            layers[key] = _effect(layers[key], fx)
    frame = Image.new("RGBA", (48, 48))
    for layer in layers.values():
        frame.alpha_composite(layer)
    marks = anchors(frame)
    marks.update(
        {
            k: [int(px * spec.SCALE), int(py * spec.SCALE + spec.SHIFT)]
            for k, (px, py) in points.items()
        }
    )
    return frame, layers, marks


def compile_rig(parts, folder, kit, rig=None):
    from character import atlas, preview

    planes = sprout_rig.LAYERS if rig == "brotinho" else LAYERS
    assets = folder / "parts"
    assets.mkdir()
    for name, image in parts.items():
        image.save(assets / (name + ".png"))
    clips = {}
    animations = {}
    for clip, (count, ms, loop) in (spec.CLIPS | CONTACTS).items():
        poses = [
            sprout_rig.render(parts, clip, i)
            if rig == "brotinho"
            else render(parts, clip, i, rig)
            for i in range(count)
        ]
        frames = [p[0] for p in poses]
        clips[clip] = frames
        seq = {
            "frames": list(range(count)),
            "frameDurationMs": ms,
            "loop": loop,
            "frameData": [{"anchors": p[2]} for p in poses],
            "overrides": {},
        }
        if clip in spec.STRIKES:
            seq["releaseFrame"] = spec.RELEASE
        if clip in CONTACTS:
            seq["contactFrame"] = 4
        for key in planes:
            file = (
                ("body" if clip == "attack" else "pose-" + clip)
                + ("" if key == "base" else "-" + key)
                + ".png"
            )
            atlas([p[1][key] for p in poses]).save(kit / file)
            seq["overrides"][key] = {"src": file}
        animations[clip] = seq
        preview_path = folder / "clips"
        preview_path.mkdir(exist_ok=True)
        strip = Image.new("RGBA", (48 * count, 48))
        for i, im in enumerate(frames):
            strip.paste(im, (48 * i, 0))
        strip.save(preview_path / (clip + ".png"))
        enlarged = [f.resize((192, 192), Image.Resampling.NEAREST) for f in frames]
        enlarged[0].save(
            preview_path / (clip + ".gif"),
            save_all=True,
            append_images=enlarged[1:],
            duration=ms,
            loop=0,
            disposal=2,
        )
    layers = []
    for i, key in enumerate(planes):
        layer = {
            "id": key,
            "src": animations["attack"]["overrides"][key]["src"],
            "atlas": True,
            "z": 30 + i * 10,
        }
        if key != "light":
            layer.update(op="RECOLOR", region="skin")
        else:
            layer["when"] = {"effects": True}
        layers.append(layer)
    preview(clips, folder, zoom=3)
    gallery(clips, folder, rig)
    return clips, animations, layers


def repaint(reference, output, rig="mino"):
    """Usa as cores do sprite antigo sobre a geometria da guia antes de uma única difusão."""
    import hashlib
    import tempfile
    from pathlib import Path

    import asset_factory as af
    from issue_ops import comfy

    profile = af.ROOT / f"profiles/{rig}.yaml"
    with Image.open(af.ROOT / f"art/{rig}/partes.png") as guide:
        master = guide.convert("RGBA")
    original = reference.convert("RGBA")
    seed = int.from_bytes(hashlib.sha256(original.tobytes()).digest()[:4], "big")
    # A paleta da referência tinge as superfícies, sem tingir contornos e brilhos.
    rgb = np.asarray(original)
    ramp = Image.fromarray(rgb[rgb[:, :, 3] > 0, :3][None]).quantize(32)
    base = master.convert("RGB")
    tint = base.quantize(palette=ramp, dither=Image.Dither.NONE).convert("RGB")
    painted = Image.blend(base, tint, 0.28).convert("RGBA")
    painted.putalpha(master.getchannel("A"))
    with tempfile.TemporaryDirectory() as tmp, comfy():
        source = Path(tmp) / "guide.png"
        painted.save(source)
        batch = af.generate(
            profile,
            "seven separate sprite parts on plain background",
            seed,
            1,
            reference=source,
            output=output,
        )
    with Image.open(batch / str(seed) / "native.png") as result:
        sheet = result.convert("RGBA")
    return sheet, batch, seed


def gallery(clips, folder, rig=None):
    """Mostra as ações lado a lado no relógio de cada clipe."""
    from PIL import ImageFont

    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 16)
    labels = {
        "idle": "Repouso",
        "walk": "Andar",
        "run": "Correr",
        "attack": "Semente" if rig == "brotinho" else "Soco",
        "critical": "Crítico",
        "power": "Poder",
        "guard": "Guarda",
        "hurt": "Dano",
        "eat": "Comer",
        "sleep": "Dormir",
        "drink": "Beber",
        "pick": "Colher",
    }
    tiles = []
    for t in range(0, 3600, 60):
        board = Image.new("RGB", (4 * 170 + 12, 3 * 186 + 12), "#111c29")
        draw = ImageDraw.Draw(board)
        for j, (name, title) in enumerate(labels.items()):
            x, y = 12 + j % 4 * 170, 12 + j // 4 * 186
            draw.rounded_rectangle((x, y, x + 157, y + 173), radius=10, fill="#273b4d")
            draw.ellipse((x + 37, y + 127, x + 121, y + 141), fill="#152533")
            n, ms, loop = (spec.CLIPS | CONTACTS)[name]
            i = min(n - 1, t % (ms * n if loop else ms * n + 300) // ms)
            p = clips[name][i].resize((144, 144), Image.Resampling.NEAREST)
            board.paste(p, (x + 7, y), p)
            draw.text((x + 79, y + 155), title, anchor="mm", font=font, fill="#f2e7cb")
        tiles.append(board)
    tiles[0].save(
        folder / "movimentos.gif",
        save_all=True,
        append_images=tiles[1:],
        duration=60,
        loop=0,
    )
