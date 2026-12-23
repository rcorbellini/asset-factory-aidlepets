"""Filhotes do bosque. Gere com uv run python nursery.py DESTINO --preview folha.png.

Samambaia se esconde entre os fetos, com uma fronde na cauda e as patas entre as folhas.
Luar vigia plantas à noite. Flutua como uma gota, com dois pavios sobre o capuz.
A segunda afinidade cresce na cauda e deixa uma pequena marca junto ao rosto.
"""

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import cardline_spec as spec
from character import anchors, atlas
from round_rig import CONTACTS

CLIPS = spec.CLIPS | CONTACTS
SPECIES = {"samambaia": ("quadrupede", "folha"), "luar": ("fantasma", "sombra")}
# Contorno, sombra, meio-tom, luz e reflexo.
FERN = ("#172d32", "#155952", "#25815a", "#73b83e", "#b6e959")
DUSK = ("#191830", "#393067", "#6750a0", "#a37bdc", "#d6aeff")
LIGHT = "#fff7d2"
PALE = "#fff0b7"
AMBER = "#e8924c"
PINK = "#ff937e"
INK = "#191829"
RAMPS = {
    "folha": FERN,
    "sombra": DUSK,
    "brasa": ("#561e37", "#af2b39", "#e9532a", "#ffa32d", "#ffec81"),
    "mare": ("#152841", "#245291", "#1a9bba", "#58dfde", "#b3ffef"),
    "raio": ("#502441", "#aa5238", "#e78822", "#ffdc35", "#ffffaa"),
    "rocha": ("#362439", "#695268", "#a47963", "#dfa769", "#ffe2aa"),
}


class Pen:
    """Os traços locais compartilham o encaixe da peça, inclusive quando ela se move."""

    def __init__(self, image, x, y):
        self.d = ImageDraw.Draw(image)
        self.x = x
        self.y = y

    def pts(self, points):
        return [(self.x + x, self.y + y) for x, y in points]

    def poly(self, color, *points, edge=None):
        self.d.polygon(self.pts(points), fill=color, outline=edge)

    def line(self, color, *points):
        self.d.line(self.pts(points), fill=color)

    def oval(self, color, x, y, w, h, edge=None):
        self.d.ellipse(
            (self.x + x, self.y + y, self.x + x + w - 1, self.y + y + h - 1),
            fill=color,
            outline=edge,
        )


def plume(p, e):
    """Seis recortes que se reconhecem mesmo pelo contorno sem cor."""
    k, s, m, l, h = RAMPS[e]
    if e == "folha":
        p.poly(
            m,
            (-1, 4),
            (-6, 0),
            (-7, -5),
            (-5, -4),
            (-6, -8),
            (-2, -7),
            (1, -5),
            (3, -1),
            (6, -2),
            (4, 2),
            (1, 4),
            edge=k,
        )
        p.poly(l, (-5, -7), (-2, -6), (0, -4), (2, 0), (-2, -1), (-4, -3))
        p.line(h, (-5, -7), (-2, -6), (0, -4))
        p.line(s, (-4, -5), (-2, -2), (0, 2), (2, 3))
        p.line(h, (-5, -3), (-4, -2), (-3, -2))
        p.line(l, (-5, 0), (-3, 0), (-1, 2))
    elif e == "brasa":
        p.poly(
            m,
            (0, 4),
            (-5, 2),
            (-7, -2),
            (-6, -6),
            (-4, -3),
            (-2, -5),
            (-3, -10),
            (1, -7),
            (3, -2),
            (5, -4),
            (5, 0),
            (3, 3),
            edge=k,
        )
        p.poly(
            l, (-5, 0), (-4, -2), (-3, -1), (0, -6), (1, -2), (3, 0), (2, 2), (-2, 2)
        )
        p.poly(h, (-3, 1), (0, -2), (1, 1), (0, 2))
        p.line(l, (-2, -8), (0, -7), (1, -5))
    elif e == "mare":
        p.poly(
            m,
            (0, 4),
            (-5, 1),
            (-6, -2),
            (-6, -5),
            (-3, -8),
            (1, -8),
            (4, -6),
            (4, -4),
            (1, -5),
            (0, -3),
            (2, -1),
            (6, -2),
            (4, 2),
            edge=k,
        )
        p.line(h, (-5, -4), (-5, -5), (-3, -7), (1, -7), (3, -5))
        p.poly(
            l,
            (-5, -4),
            (-3, -6),
            (-1, -6),
            (-3, -4),
            (-2, -1),
            (1, 1),
            (4, 0),
            (2, 2),
            (-2, 1),
        )
        p.oval(h, -2, -4, 2, 2)
        p.oval(l, 5, -7, 3, 3, k)
    elif e == "raio":
        p.poly(
            l,
            (2, 4),
            (-4, 0),
            (-1, -1),
            (-7, -5),
            (-4, -5),
            (-5, -10),
            (3, -4),
            (0, -3),
            (6, -1),
            (3, 0),
            edge=k,
        )
        p.line(h, (-4, -8), (1, -4), (-2, -4), (2, -1))
        p.line(m, (-3, -3), (1, 0), (1, 2))
    elif e == "rocha":
        p.poly(
            s,
            (-1, 4),
            (-6, 0),
            (-6, -5),
            (-4, -7),
            (-1, -5),
            (0, -9),
            (3, -8),
            (4, -4),
            (6, -4),
            (5, 1),
            (2, 3),
            edge=k,
        )
        p.poly(l, (-5, -5), (-4, -6), (-2, -4), (-1, 1), (-4, -1))
        p.poly(m, (0, -5), (1, -8), (3, -6), (2, -1), (1, 1))
        p.line(h, (-5, -5), (-4, -6), (-2, -4))
        p.line(h, (1, -7), (1, -4))
        p.line(l, (3, 0), (4, -3), (5, -3))
    else:
        p.poly(
            s,
            (3, 3),
            (-2, 3),
            (-6, 0),
            (-6, -5),
            (-4, -8),
            (0, -9),
            (-2, -5),
            (-1, -3),
            (2, -2),
            (6, -5),
            (5, 0),
            edge=k,
        )
        p.poly(
            m,
            (-5, -5),
            (-3, -7),
            (-4, -3),
            (-1, 0),
            (3, 0),
            (5, -3),
            (4, 1),
            (0, 2),
            (-4, 0),
        )
        p.line(l, (-5, -4), (-4, -6), (-2, -7))
        p.line(h, (-4, -3), (-3, -1), (-1, 0), (2, 0))
        p.line("#ff8bd0", (2, -7), (2, -5))
        p.line(LIGHT, (1, -6), (3, -6))


def eyes(p, clip, i, ghost=False):
    shut = (
        clip in ("sleep", "defeat", "hurt")
        or (clip == "blink" and i in (1, 2))
        or (clip == "drink" and 3 <= i <= 5)
    )
    for x, width in ((-3, 3), (4, 2)):
        if shut or clip in ("happy", "victory"):
            dip = 1 if shut else -1
            p.line(
                "#cda6fa" if ghost else INK,
                (x - 1, 0),
                (x, dip),
                (x + width - 2, dip),
                (x + width - 1, 0),
            )
        else:
            p.oval("#7becff" if ghost else INK, x, -2, width, 4)
            p.line(LIGHT, (x, -1), (x + width - 2, -1))
            if not ghost:
                p.line("#174a44", (x, 1), (x, 1))
        if clip in ("angry", "critical", "attack", "guard", "sad"):
            tilt = (1 if x < 0 else -1) * (-1 if clip == "sad" else 1)
            p.line(
                "#fae7fe" if ghost else INK,
                (x - 1, -3 - tilt),
                (x + width - 1, -3 + tilt),
            )
        p.line("#fd85b6" if ghost else PINK, (x - 1, 2), (x, 2))


def fox(image, x, y, head, dip, feet, swish, e, clip, i):
    k, s, m, l, h = FERN
    # A ponta ondula antes de o corpo terminar o passo.
    p = Pen(image, x, y)
    p.poly(
        s,
        (-4, 1),
        (-10, 1),
        (-14, -3 + swish),
        (-13, -8 + swish),
        (-9, -6 + swish),
        (-8, -3),
        (-4, -3),
        edge=k,
    )
    p.line(l, (-11, -5 + swish), (-9, -2), (-6, -1))
    plume(Pen(image, x - 11, y - 7 + swish), e)
    # As duas patas de longe ficam atrás da barriga.
    for j, (px, py) in enumerate(feet):
        leg = Pen(image, px, py)
        leg.poly(
            s if j < 2 else m,
            (-2, -6),
            (1, -6),
            (1, -2),
            (2, -1),
            (2, 0),
            (-2, 0),
            edge=k,
        )
        leg.line("#d6b478" if j < 2 else PALE, (-1, -1), (1, -1))
    p.oval(m, -9, -6, 18, 11, k)
    p.poly(l, (-8, -2), (-5, -5), (3, -5), (4, -1), (-3, 0), (-6, 2))
    p.line(h, (-7, -3), (-4, -5), (-2, -5))
    p.poly(PALE, (-3, 2), (2, 0), (6, 2), (3, 4), (0, 3))
    p.line(s, (-7, -1), (-5, 0), (-4, -2))
    for j in (2, 3):
        px, py = feet[j]
        Pen(image, px, py).line(m, (-1, -4), (-1, -2))
    p = Pen(image, *head)
    # Orelhas assimétricas em três quartos, longe da fronde.
    for a, sign in ((-5, -1), (4, 1)):
        tip = a + sign * (3 + dip)
        up = -11 + dip
        p.poly(l, (a - 3, -2), (tip, up), (a + 3, -5), (a + 2, -1), edge=k)
        p.poly("#ce7257", (a - 1, -4), (tip - sign, up + 3), (a + 1, -4))
        p.line(h, (tip - sign, up + 2), (a - 2 * sign, -5))
    p.poly(
        m,
        (-7, -4),
        (-4, -6),
        (3, -6),
        (6, -4),
        (7, 0),
        (9, 2),
        (6, 4),
        (3, 6),
        (-3, 6),
        (-8, 3),
        (-10, 1),
        (-8, 0),
        edge=k,
    )
    p.poly(l, (-7, -3), (-4, -5), (3, -5), (5, -3), (5, 0), (-2, 3), (-6, 1), (-8, 2))
    p.poly(
        PALE,
        (-8, 2),
        (-5, 2),
        (-3, 1),
        (0, 2),
        (2, 1),
        (6, 1),
        (7, 2),
        (4, 4),
        (2, 5),
        (-2, 5),
    )
    p.line(LIGHT, (-6, 3), (-4, 3), (-2, 4))
    p.line(h, (-6, -3), (-4, -4), (-2, -4))
    p.line(s, (-6, -1), (-5, 0))
    # A marca da testa repete o veio da cauda.
    q = RAMPS[e]
    p.poly(q[2], (-1, -5), (1, -8), (4, -8), (2, -5), (0, -3), edge=q[0])
    p.line(q[4], (0, -5), (2, -7))
    eyes(p, clip, i)
    p.line(INK, (1, 2), (3, 2))
    p.line(INK, (2, 2), (2, 3))
    if clip in ("happy", "victory") or (clip == "eat" and i % 2):
        p.line("#ab4048", (1, 4), (3, 4))
        p.line(PINK, (2, 5), (2, 5))


def ghost(image, x, y, head, dip, feet, swish, e, clip, i):
    k, s, m, l, h = DUSK
    p = Pen(image, x, y)
    p.poly(
        s,
        (-7, -4),
        (5, -3),
        (7, 3),
        (3, 7),
        (-1, 8),
        (-5, 8),
        (-10, 6),
        (-12, 3 + swish),
        (-8, 1 + swish),
        (-5, 3),
        edge=k,
    )
    p.poly(
        m, (-9, 3 + swish), (-6, 4), (-2, 4), (2, 1), (5, 2), (2, 5), (-3, 7), (-7, 6)
    )
    p.line(l, (-8, 5), (-4, 6), (-2, 6))
    plume(Pen(image, x - 11, y + swish), e)
    q = RAMPS[e]
    for j, (a, b) in enumerate(feet[2:]):
        arm = Pen(image, a, b)
        arm.oval(m if j else s, -2, -4, 5, 6, k)
        arm.line(l, (-1, -3), (0, -3))
    p = Pen(image, *head)
    for a, sign in ((-4, -1), (4, 1)):
        tip = a + sign * (2 + dip)
        p.line(k, (a, -4), (tip, -10 + dip))
        p.oval(q[2], tip - 1, -13 + dip, 4, 5, q[0])
        p.line("#ff92de" if e == "sombra" else q[4], (tip, -12 + dip), (tip, -11 + dip))
    p.poly(
        s,
        (-10, 3),
        (-9, -3),
        (-6, -7),
        (-2, -8),
        (4, -7),
        (8, -4),
        (9, 2),
        (7, 5),
        (5, 4),
        (2, 7),
        (-2, 5),
        (-5, 7),
        (-6, 5),
        (-10, 6),
        edge=k,
    )
    p.poly(
        m,
        (-9, 4),
        (-8, -3),
        (-5, -6),
        (-2, -7),
        (4, -6),
        (6, -4),
        (1, 1),
        (-3, 4),
        (-5, 5),
        (-6, 3),
    )
    p.poly(l, (-8, -1), (-7, -4), (-4, -6), (0, -6), (-3, -4), (-5, -1), (-6, 2))
    p.line(h, (-6, -4), (-4, -5), (-2, -5))
    p.oval(k, -5, -4, 14, 10)
    p.oval("#282048", -4, -3, 12, 8)
    p.line(l, (-4, -4), (-2, -5), (4, -5), (6, -4))
    p.line(q[4], (0, -5), (1, -4), (2, -5))
    eyes(p, clip, i, True)
    p.line("#e9cbff", (0, 2), (1, 3), (2, 3), (3, 2))
    if clip == "eat" and i % 2:
        p.oval(PINK, 1, 2, 2, 2)


def render(species, element, clip, i):
    """A passada alterna os pares em diagonal. Só o Luar não precisa de apoio."""
    from character import MOTION, _effect

    flying = species == "luar"
    dx, dy, bend, fx = MOTION[clip][i] if clip in MOTION else (0, 0, 0, None)
    wave = math.sin(i * 2 * math.pi / CLIPS[clip][0])
    if isinstance(bend, str):
        bend = 4
    beat = (0, 1, 2, 4, 5, 4, 2, 0)[i] if clip in CONTACTS else 0
    moving = clip in ("walk", "run")
    hop = (
        max(-4, min(dy, 0)) if clip in ("dodge", "critical", "happy", "victory") else 0
    )
    stride = (0, 1, 2, 1, 0, -1, -2, -1)[i % 8] if moving else 0
    if clip == "run":
        stride = round(stride * 1.5)
    x = 24 + max(-2, min(3, dx))
    y = 37 + min(0, dy) + min(2, bend)
    if flying:
        y -= round(1 - wave if i else 0) if clip not in ("sleep", "defeat") else 0
    y = min(37 if flying else 39, y)
    tilt = (
        2
        if clip in ("sleep", "hurt", "sad", "defeat")
        else int(clip == "watch" and i in (1, 2))
    )
    swish = round(wave * (2 if moving or flying else 1))
    if clip in ("sleep", "defeat"):
        swish = 2
    head = (
        x + (3 if flying else 5) + (beat // 2 if clip == "drink" else 0),
        y
        - (3 if flying else 5)
        + min(3, bend)
        + (beat if clip == "drink" else 0)
        + (i % 2 if clip == "eat" else 0),
    )
    feet = []
    for j, offset in enumerate((-3, 6, -6, 3)):
        sign = 1 if j in (0, 3) else -1
        lift = (
            (0, 1, 2, 1, 0, 0, 0, 0)[(i + (0 if sign == 1 else 4)) % 8] if moving else 0
        )
        foot = (x + offset + stride * sign, 45 + hop - lift - (j < 2))
        if flying:
            foot = (x + (-6 if j % 2 == 0 else 8), y + 1 + round(wave * sign))
        if j == 3 and clip == "pick":
            foot = (x + offset + beat * 2, foot[1] - beat)
        if j == 3 and clip in spec.STRIKES and i in (5, 6, 7):
            foot = (x + offset + (4, 7, 5)[i - 5], foot[1] - 4)
        feet.append(foot)
    img = Image.new("RGBA", (48, 48))
    (ghost if flying else fox)(img, x, y, head, tilt, feet, swish, element, clip, i)
    mouth = (head[0] + 2, head[1] + 3)
    release = (head[0] + 8, head[1] + 1)
    if clip in spec.STRIKES and i in (4, 5, 6, 7):
        d = Pen(img, *release)
        r = (1, 2, 3, 1)[i - 4]
        d.line(RAMPS[element][4], (0, -r), (0, r))
        d.line(LIGHT, (-r, 0), (r, 0))
    if fx:
        img = _effect(img, fx)
    joints = anchors(img)
    points = {
        "head": head,
        "eyes": head,
        "mouth": mouth,
        "card": (x - 10, y - 14),
        "crest": (head[0], head[1] - 7),
        "handRight": feet[3],
        "handLeft": feet[2],
        "footLeft": feet[2],
        "footRight": feet[3],
        "projectile": release,
        "contact": feet[3] if clip == "pick" else mouth,
        "tail": (x - 11, y + swish - (0 if flying else 7)),
    }
    joints.update(
        {
            k: [a * spec.SCALE, b * spec.SCALE + spec.SHIFT]
            for k, (a, b) in points.items()
        }
    )
    return img, joints


def build(destination, species):
    """A pasta de destino contém as espécies e, no jogo, os emblemas do lendário."""
    body, primary = SPECIES[species]
    folder = destination / species / "child"
    folder.mkdir(parents=True, exist_ok=True)
    clips = {}
    for pose, (count, ms, loop) in CLIPS.items():
        sources = {}
        for e in spec.ELEMENTS:
            frames, joints = zip(*(render(species, e, pose, i) for i in range(count)))
            filename = f"{pose}-{e}.png"
            atlas(frames).save(folder / filename, compress_level=3)
            if e == primary:
                data = [{"anchors": j} for j in joints]
            else:
                sources[e] = filename
        base = {"src": f"{pose}-{primary}.png", "elementSources": sources}
        seq = {
            "frames": list(range(count)),
            "frameDurationMs": ms,
            "loop": loop,
            "frameData": data,
            "overrides": {"base": base},
        }
        if pose in spec.STRIKES:
            seq["releaseFrame"] = spec.RELEASE
        if pose in CONTACTS:
            seq["contactFrame"] = 4
        clips[pose] = seq
    main = clips["attack"]
    base = dict(
        id="base",
        atlas=True,
        z=30,
        op="RECOLOR",
        region="skin",
        **main["overrides"]["base"],
    )
    card = {
        "id": "card",
        "src": f"../../emblemas/{primary}-child.png",
        "anchor": "card",
        "x": -39,
        "y": -39,
        "z": 66,
        "op": "ADD",
        "when": {"card": True},
    }
    model = {
        "version": 1,
        "species": species,
        "stage": "child",
        "frameSize": spec.FRAME,
        "atlasColumns": spec.COLUMNS,
        "frameCount": len(main["frames"]),
        "frameDurationMs": main["frameDurationMs"],
        "showEquipment": False,
        "portraitPad": 32,
        "origin": list(spec.ORIGIN),
        "animations": clips,
        "layers": [base, card],
        "skinColors": [[c] for c in RAMPS[primary]],
        "frames": main["frameData"],
        "sceneScale": 1,
        "factory": {"body": body, "element": primary, "stage": "filhote"},
    }
    (folder / "manifest.json").write_text(json.dumps(model, indent=1) + "\n")
    if issues := spec.check_kit(folder):
        raise ValueError(issues)
    return folder


def preview(path):
    out = Image.new("RGB", (6 * 144, 2 * 144 + 36), "#263343")
    d = ImageDraw.Draw(out)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 15)
    for j, (species, (_, primary)) in enumerate(SPECIES.items()):
        for i, e in enumerate(spec.ELEMENTS):
            tile = render(species, e, "idle", 0)[0].resize(
                (144, 144), Image.Resampling.NEAREST
            )
            out.paste(tile, (i * 144, j * 144 + 26), tile)
            if j == 0:
                d.text(
                    (i * 144 + 72, 13),
                    ("Brasa", "Maré", "Folha", "Raio", "Sombra", "Rocha")[i],
                    font=font,
                    anchor="mm",
                )
            if e == primary:
                d.line(
                    (i * 144 + 28, j * 144 + 168, i * 144 + 116, j * 144 + 168),
                    fill="#ffd37b",
                    width=2,
                )
    out.save(path)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destination", type=Path)
    p.add_argument("--preview", type=Path)
    args = p.parse_args()
    for species in SPECIES:
        build(args.destination, species)
    if args.preview:
        preview(args.preview)
