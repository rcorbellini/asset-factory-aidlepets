"""Brotinho lança a semente pelo broto. A folha livre acompanha o passo com atraso."""

import math

from PIL import Image, ImageDraw

import cardline_spec as spec

PARTS = {
    "body": ((0, 0, 570, 730), (28, 29)),
    "leafL": ((526, 0, 747, 548), (9, 14)),
    "leafR": ((747, 0, 1000, 548), (10, 16)),
    "armL": ((0, 740, 250, 1000), (8, 10)),
    "armR": ((250, 740, 510, 1000), (8, 10)),
    "footL": ((510, 740, 730, 1000), (9, 6)),
    "footR": ((730, 740, 1000, 1000), (9, 6)),
}
LAYERS = ("base", "body", "leaves", "light")


def face(tile, clip, i):
    tile = tile.copy()
    d = ImageDraw.Draw(tile)
    shut = (
        clip in ("sleep", "defeat", "hurt")
        or (clip == "blink" and i in (1, 2))
        or (clip == "drink" and 3 <= i <= 5)
    )
    for x in (11, 20):
        d.ellipse((x, 10, x + 3, 14), fill="#18222a")
        d.point((x + 2, 11), fill="#ffffff")
        d.point((x + 1, 13), fill="#668487")
        if shut or clip in ("happy", "victory"):
            d.rectangle((x, 10, x + 3, 14), fill="#b4d953")
            h = 1 if shut else -1
            d.line(
                [(x, 12), (x + 1, 12 + h), (x + 2, 12 + h), (x + 3, 12)], fill="#193424"
            )
        elif clip in ("angry", "guard", "critical", "attack", "sad"):
            tilt = (1 if x == 11 else -1) * (-1 if clip == "sad" else 1)
            d.line((x - 1, 10 - tilt, x + 3, 10 + tilt), fill="#163c29")
    if shut or clip in ("sad", "angry", "guard", "attack") or (clip == "eat" and i % 2):
        d.rectangle((15, 13, 19, 16), fill="#c3df65")
        d.line((16, 15, 18, 15), fill="#422338")
    return tile


def render(parts, clip, i):
    from character import MOTION, _effect, anchors

    layers = {k: Image.new("RGBA", (48, 48)) for k in LAYERS}
    dx, dy, bend, fx = MOTION[clip][i] if clip in MOTION else (0, 0, 0, None)
    walking = clip in ("walk", "run")
    strike = clip in spec.STRIKES
    beat = (0, 1, 2, 4, 5, 4, 2, 0)[i] if clip in ("pick", "drink") else 0
    if isinstance(bend, str):
        bend = {"lie": 7, "lie+": 8, "flat": 10}[bend]
    if clip == "drink":
        bend = beat * 2
    if strike and i in (2, 3, 4):
        bend += 2
    stride = (0, 2, 3, 2, 0, -2, -3, -2)[i % 8] if walking else 0
    jump = (
        max(-4, min(0, dy)) if clip in ("happy", "victory", "critical", "dodge") else 0
    )
    x = 10 + min(2, dx) + beat // 2
    y = 14 + max(-4, dy) + bend
    height = 29 - bend
    marks = {}

    # Pivô na base do pecíolo. As pontas balançam sem descolar do corpo.
    def pivot(name, layer, ax, ay, px, py, angle):
        tile = parts[name]
        pad = Image.new("RGBA", (39, 39))
        pad.alpha_composite(tile, (19 - px, 19 - py))
        pad = pad.rotate(angle, Image.Resampling.NEAREST)
        layers[layer].alpha_composite(pad, (ax - 19, ay - 19))

    stem = x + 14, y + 4
    sway = (
        (0, 4, 9, 5, 0, -4, -9, -5)[(i - 1) % 8]
        if walking
        else round(5 * math.sin(i * 0.85))
    )
    if strike:
        sway = (0, 8, 16, 30, 34, 8, -38, -32, -19, -8, 3, 0)[i]
    for side, sign in (("L", -1), ("R", 1)):
        key = "Left" if sign < 0 else "Right"
        lift = (
            (0, 2, 3, 2, 0, 0, 0, 0)[(i + (0 if sign < 0 else 4)) % 8] if walking else 0
        )
        if clip == "run":
            lift *= 2
        foot = (19 if sign < 0 else 30) - sign * stride + dx // 2
        base = 40 - lift + jump
        layers["base"].alpha_composite(parts["foot" + side], (foot - 4, base))
        marks["foot" + key] = (foot, base + 5)
        spread = 28 + (9 if clip == "run" else 0) + bend * 4
        if clip in ("victory", "happy", "critical") and dy < 0:
            spread += 20
        pivot(
            "leaf" + side,
            "base",
            stem[0] + sign,
            stem[1],
            4,
            parts["leaf" + side].height - 1,
            sway - sign * spread,
        )
        ax = x + (3 if sign < 0 else 25)
        ay = y + round(height * 0.63)
        angle = sign * (stride * 6 + 5)
        if clip in ("happy", "victory", "power"):
            angle = sign * (96 + round(15 * math.sin(i)))
        if clip in ("guard", "eat"):
            ax = x + (13 if sign < 0 else 22)
            ay = y + (16 if clip == "eat" else 19)
            angle = -sign * 120
        if clip == "pick" and sign > 0:
            ax = x + 21 + beat
            ay = y + 17 + beat
            angle = beat * 5
        if strike and clip != "power":
            ax -= 2 * sign
            angle = sign * (20 + abs(sway))
        pivot("arm" + side, "leaves", ax, ay, 4 - sign * 2, 1, angle)
        rad = math.radians(angle)
        marks["hand" + key] = (
            ax + round(3 * sign * math.cos(rad) + 6 * math.sin(rad)),
            ay + round(6 * math.cos(rad) - 3 * sign * math.sin(rad)),
        )
    body = face(parts["body"], clip, i).resize((28, height), Image.Resampling.NEAREST)
    layers["body"].alpha_composite(body, (x, y))
    marks.update(
        eyes=(x + 17, y + round(height * 0.43)),
        mouth=(x + 17, y + round(height * 0.51)),
        crest=stem,
        core=(x + 16, y + round(height * 0.78)),
    )
    marks["contact"] = marks["handRight"] if clip == "pick" else marks["mouth"]
    u, v = stem[0] - round(12 * math.sin(math.radians(sway))), stem[1] - 10
    marks["projectile"] = (u, v)
    if strike and 2 <= i <= 8:
        d = ImageDraw.Draw(layers["light"])
        if i <= spec.RELEASE:
            d.ellipse((u - 2, v - 2, u + 2, v + 2), fill="#efa837", outline="#905127")
            d.point((u, v - 1), fill="#fff8af")
        for n in range(8 if clip == "power" else 4):
            a = n * 2.4 + i * 0.55
            r = 3 + abs(i - 5) * 2
            d.point(
                (round(u + r * math.cos(a)), max(1, round(v + r * 0.65 * math.sin(a)))),
                fill=("#ffe570", "#ffffcd")[n % 2],
            )
    frame = Image.new("RGBA", (48, 48))
    for k, plane in layers.items():
        if fx and k != "light":
            layers[k] = plane = _effect(plane, fx)
        frame.alpha_composite(plane)
    points = anchors(frame)
    points.update(
        {
            k: [a * spec.SCALE, b * spec.SCALE + spec.SHIFT]
            for k, (a, b) in marks.items()
        }
    )
    return frame, layers, points
