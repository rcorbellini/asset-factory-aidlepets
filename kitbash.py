"""Cenário montado com as peças da família: o traço do Bosque, sem GPU.

O Bosque ficou bom porque a guia veio de um gerador de imagem forte e o SD 1.5 só retocou. Sozinho, o SD 1.5 do PC
não chega a esse nível a partir de uma estrutura do Blender. Este módulo monta o cenário com os próprios pixels das
peças do Bosque (examples/bosque): os pinheiros, as pedras, o arbusto, a textura do chão e o riacho. Para a neve, cada
peça é recolorida numa paleta fria com neve nas bordas de cima, e o chão vira neve com a mesma textura.

A composição vem de um layout (layouts/*.yaml ou o formulário Cenário 3D). A saída tem o mesmo desenho de arquivos
de examples/bosque e passa pelo bundle.export, então o pacote é o mesmo que o jogo já lê.
"""

import argparse
import json
import math
import random
import shutil
import time
from pathlib import Path
from uuid import uuid4

import cv2
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
FAMILY = ROOT / "examples/bosque"
W, H = 376, 600
GROUNDS = ("snow", "grass")
TREES = ("fir", "spruce", "pine")
# Os tipos do layout viram peças da família. O cristal e o penhasco ainda não têm peça própria.
PIECES = {
    "pine": TREES,
    "rock": ("boulder",),
    "cliff": ("stone",),
    "crystal": ("stone",),
    "bush": ("berries",),
}
# O riacho, a queda e o lago do Bosque, do lado direito. À esquerda, tudo espelhado.
FALLS = [335, 80, 349, 110]
POND = [278, 470]


def _hex(*codes):
    return np.array(
        [[int(c[i : i + 2], 16) for i in (1, 3, 5)] for c in codes], np.float32
    )


SNOW = _hex("#bccddd", "#c8d7e5", "#d3e0ec", "#dde8f1", "#e7eff6", "#f1f6fa")
TEAL = _hex("#0f1f28", "#173239", "#1f4547", "#295a56", "#357064", "#468474")
# Acentos de cor, como os carvalhos dourados do Bosque: lariços dourados na neve e copas de outono na grama.
GOLD = _hex("#3a2410", "#6b3f12", "#9c5f17", "#c98a23", "#e3b043", "#f2d27a")
# A árvore de destaque na neve: o carvalho do Bosque com a copa coberta de gelo.
FROST = _hex("#2b3b52", "#3f5774", "#5d7a96", "#86a2bd", "#b5cadc", "#e6eef6")
BARK = _hex("#211c1e", "#3a302f", "#56463f", "#76604f", "#94806b")


def frost_oak(a, crown):
    """O carvalho no inverno: a copa coberta de gelo e o tronco em casca escura, com neve por cima das raízes."""
    out = snow_tree(a, cover=0.25, palette=FROST)
    opaque = a[..., 3] > 127
    trunk = opaque.copy()
    trunk[:crown] = False
    hsv = _hsv(a)
    # No meio da copa, o tronco aparece entre as folhas: os tons escuros e pouco saturados.
    trunk[:crown] |= opaque[:crown] & (hsv[:crown, ..., 2] < 90)
    out[..., :3][trunk] = ramp(lum(a), BARK, trunk)[trunk]
    above = np.zeros_like(opaque)
    above[1:] = opaque[:-1]
    out[..., :3][trunk & ~above] = WHITE
    return out


STONE = _hex("#262e3a", "#414c5a", "#5f6b79", "#8592a0")
ICE = _hex("#174a5c", "#1f6474", "#2a7f88", "#3d9c9f", "#69c1bd", "#bde8e4")
BANK = _hex("#4a5563", "#67737f", "#8b97a3", "#dce7f1")
WHITE, SNOW_SHADE, CAP = _hex("#f4f8fc")[0], _hex("#bfd2e2")[0], _hex("#eef4fa")[0]
FOREST_DARK = {"snow": _hex("#22364a")[0], "grass": _hex("#1d2a1c")[0]}
TOP_DARK = {"snow": _hex("#2a3550")[0], "grass": _hex("#2a2440")[0]}
SHADOW = {"snow": (40, 60, 90, 90), "grass": (20, 30, 10, 90)}


def load(name):
    return np.asarray(Image.open(FAMILY / f"{name}.png").convert("RGBA")).astype(
        np.float32
    )


def image(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def lum(a):
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def ramp(values, palette, where):
    """Troca cada tom pela cor da paleta na mesma posição entre os tons da peça. Guarda o desenho e o pontilhado."""
    cuts = np.percentile(values[where], np.linspace(0, 100, len(palette) + 1)[1:-1])
    return palette[np.digitize(values, cuts)]


def _hsv(a):
    return np.asarray(
        Image.fromarray(a[..., :3].astype(np.uint8)).convert("HSV")
    ).astype(np.float32)


def snow_tree(a, cover=0.18, palette=TEAL):
    """Folhagem em verde-azulado frio e neve na borda de cima de cada camada, mais forte do lado da luz."""
    opaque = a[..., 3] > 127
    shade = lum(a)
    h, w = shade.shape
    rows, cols = np.indices((h, w))
    trunk = opaque & (rows > h * 0.86) & (_hsv(a)[..., 0] < 30)
    leaf = opaque & ~trunk
    rgb = a[..., :3].copy()
    rgb[leaf] = ramp(shade, palette, leaf)[leaf]
    above = np.zeros_like(opaque)
    above[1:] = opaque[:-1]
    top = leaf & ~above
    bright = leaf & (shade > np.percentile(shade[leaf], 100 * (1 - cover)))
    snow = top | (bright & (cols < w * 0.62))
    under = np.zeros_like(snow)
    under[1:] = snow[:-1] & leaf[1:]
    under &= (rows + cols) % 2 == 0
    rgb[snow] = WHITE
    rgb[under & ~snow] = SNOW_SHADE
    out = a.copy()
    out[..., :3] = rgb
    return out


def snow_rock(a):
    opaque = a[..., 3] > 127
    h = a.shape[0]
    rgb = a[..., :3].copy()
    rgb[opaque] = ramp(lum(a), STONE, opaque)[opaque]
    rows = np.indices(opaque.shape)[0]
    cap = np.zeros_like(opaque)
    for k in (1, 2, 3):
        above = np.zeros_like(opaque)
        above[k:] = opaque[:-k]
        cap |= opaque & ~above & ((k < 3) | (rows < h * 0.5))
    rgb[cap] = CAP
    edge = np.zeros_like(opaque)
    edge[1:] = opaque[:-1]
    rgb[opaque & ~edge] = 255
    out = a.copy()
    out[..., :3] = rgb
    return out


def snow_bush(a):
    """O arbusto de bagas vira azevinho: as folhas ganham neve e as bagas continuam vermelhas."""
    hsv = _hsv(a)
    red = ((hsv[..., 0] < 20) | (hsv[..., 0] > 235)) & (hsv[..., 1] > 120)
    out = snow_tree(a, cover=0.2)
    out[red] = a[red]
    return out


def ice_water(a):
    opaque = a[..., 3] > 10
    hsv = _hsv(a)
    shade = lum(a)
    blue = opaque & (hsv[..., 0] > 110) & (hsv[..., 0] < 190) & (hsv[..., 1] > 40)
    bank = opaque & ~blue
    rgb = a[..., :3].copy()
    for mask, palette in ((blue, ICE), (bank, BANK)):
        if mask.any():
            rgb[mask] = ramp(shade, palette, mask)[mask]
    rgb[opaque & (shade > 235)] = 255
    out = a.copy()
    out[..., :3] = rgb
    return out


def frost(a):
    opaque = a[..., 3] > 10
    out = a.copy()
    out[..., :3][opaque] = np.where(
        (lum(a)[opaque] > 150)[:, None], _hex("#ffffff")[0], _hex("#9fc3dd")[0]
    )
    return out


THEMES = {
    "snow": {
        "tree": snow_tree,
        "rock": snow_rock,
        "bush": snow_bush,
        "water": ice_water,
        "flowers": frost,
    },
    "grass": {},
}


def recolor(theme, kind, a):
    fn = THEMES[theme].get(kind)
    return fn(a) if fn else a


def kind_of(piece):
    if piece in TREES or piece == "oak" or piece.startswith("gold-"):
        return "tree"
    return {"boulder": "rock", "stone": "rock", "berries": "bush"}[piece]


def validate(data):
    name = str(data.get("name", ""))
    if not name or not name.replace("-", "").isalnum() or name != name.lower():
        raise ValueError("Confira o nome: letras minúsculas, números e hífen.")
    ground = data.get("ground", "grass")
    if ground not in GROUNDS:
        raise ValueError(
            "Use chão de neve ou de grama na montagem com as peças do Bosque."
        )
    side = (data.get("water") or {}).get("side", "none")
    if side not in ("none", "left", "right"):
        raise ValueError(
            "Use a água à direita, à esquerda ou sem água na montagem com as peças do Bosque."
        )
    clearing = data.get("clearing") or {}
    cx, cy = clearing.get("center", [W // 2, H // 2 + 20])
    rx, ry = clearing.get("radius", [130, 195])
    if not (
        40 < cx < W - 40 and 60 < cy < H - 60 and 60 <= rx <= 170 and 80 <= ry <= 260
    ):
        raise ValueError(
            "Confira a clareira: o centro longe das bordas e os raios entre 60 × 80 e 170 × 260."
        )
    kinds = (data.get("border") or {}).get("kinds") or ["pine", "rock"]
    if set(kinds) - set(PIECES):
        raise ValueError(f"Use nas bordas tipos entre {', '.join(PIECES)}.")
    density = float((data.get("border") or {}).get("density", 1.0))
    if not 0.2 <= density <= 3:
        raise ValueError("Use a densidade das bordas entre 0.2 e 3.")
    objects = []
    for item in data.get("objects") or []:
        kind, at = item.get("kind"), item.get("at") or [None, None]
        if kind not in PIECES or not (0 <= at[0] < W and 0 <= at[1] < H):
            raise ValueError(
                "Confira os objetos: tipo conhecido e posição dentro da guia."
            )
        objects.append((kind, float(at[0]), float(at[1])))
    return {
        "name": name,
        "ground": ground,
        "side": side,
        "clearing": (float(cx), float(cy), float(rx), float(ry)),
        "kinds": kinds,
        "density": density,
        "objects": objects,
        "seed": int(data.get("seed", 7)),
        "feature": bool(data.get("feature", True)),
    }


def wobble(angle, seed):
    rng = random.Random(seed * 13 + 1)
    phases = [rng.uniform(0, math.tau) for _ in range(3)]
    return (
        1
        + 0.09 * np.sin(3 * angle + phases[0])
        + 0.06 * np.sin(5 * angle + phases[1])
        + 0.04 * np.sin(9 * angle + phases[2])
    )


def distance(plan, x, y):
    """Distância relativa ao contorno da clareira: menos de 1 é dentro."""
    cx, cy, rx, ry = plan["clearing"]
    angle = np.arctan2(y - cy, x - cx)
    return np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) / wobble(
        angle, plan["seed"]
    )


def mirror(a, side):
    return a[:, ::-1] if side == "left" else a


def accent(theme, a):
    """A mesma árvore em cor de destaque: dourada com neve no inverno, de outono na grama."""
    if theme == "snow":
        return snow_tree(a, cover=0.14, palette=GOLD)
    out = a.copy()
    opaque = a[..., 3] > 127
    trunk = opaque & (np.indices(opaque.shape)[0] > a.shape[0] * 0.86)
    leaf = opaque & ~trunk
    out[..., :3][leaf] = ramp(lum(a), GOLD, leaf)[leaf]
    return out


def sprites(theme):
    """As peças da família já recoloridas: inteira, copa e base (para o jogo esconder o bichinho atrás)."""
    spec = json.loads((FAMILY / "scene.json").read_text())["assets"]
    out = {}
    for piece in (*TREES, "boulder", "stone", "berries", "oak"):
        full = recolor(theme, kind_of(piece), load(piece))
        if piece == "oak" and theme == "snow":
            full = frost_oak(load(piece), spec[piece]["crown"])
        entry = {"full": full, "spec": spec[piece]}
        if piece == "berries":
            entry["empty"] = recolor(theme, "bush", load("berries-empty"))
        out[piece] = entry
    for piece in TREES:
        out["gold-" + piece] = {"full": accent(theme, load(piece)), "spec": spec[piece]}
    return out


def shadow(canvas, x, y, width, color):
    width = int(min(max(width, 6), 18))
    blob = Image.new("RGBA", (width * 2, width), (0, 0, 0, 0))
    ImageDraw.Draw(blob).ellipse((0, 0, width * 2 - 1, width - 1), fill=color)
    canvas.alpha_composite(blob, (int(x - width), int(y - width // 2)))


def build_kit(data, output="runs"):
    """Monta o cenário e o pacote. Devolve a pasta com o mesmo desenho de examples/bosque, mais bundle/."""
    plan = validate(data)
    theme, side, seed = plan["ground"], plan["side"], plan["seed"]
    rng = random.Random(seed)
    name = plan["name"]
    folder = Path(output) / (
        f"kit-{name}-" + time.strftime("%Y%m%d-%H%M%S-") + uuid4().hex[:8]
    )
    folder.mkdir(parents=True)
    rows, cols = np.indices((H, W)).astype(np.float32)
    inside = distance(plan, cols, rows)

    # Chão: a textura do Bosque, na neve com os mesmos desenhos; sombra fria na borda, luz do alto à esquerda.
    ground = load("terrain")
    if theme == "snow":
        ground[..., :3] = ramp(lum(ground), SNOW, np.ones((H, W), bool))
    rim_shade = np.clip((inside - 0.80) / 0.25, 0, 1)
    rim_shade = (
        np.asarray(
            Image.fromarray((rim_shade * 255).astype(np.uint8)).filter(
                ImageFilter.GaussianBlur(6)
            )
        )
        / 255.0
    )
    tone = FOREST_DARK[theme] * 0.5 + ground[..., :3].mean((0, 1)) * 0.5
    ground[..., :3] = ground[..., :3] * (1 - 0.38 * rim_shade[..., None]) + tone * (
        0.38 * rim_shade[..., None]
    )
    ground[..., :3] *= (1.04 - 0.10 * cols / W - 0.06 * rows / H)[..., None]
    top = np.clip(1 - rows / 140, 0, 1)[..., None]
    ground[..., :3] = ground[..., :3] * (1 - 0.35 * top) + TOP_DARK[theme] * 0.35 * top
    ground[..., 3] = 255

    # Água: o riacho e o lago do Bosque, no lado pedido.
    water = np.zeros((H, W, 4), np.float32)
    frames = []
    stream = None
    if side != "none":
        water = mirror(recolor(theme, "water", load("water")), side)
        origin = json.loads((FAMILY / "scene.json").read_text())["stream"]["origin"]
        for i in range(16):
            frame = mirror(recolor(theme, "water", load(f"stream-{i:02}")), side)
            frames.append(frame)
        fw = frames[0].shape[1]
        stream = {
            "origin": [W - origin[0] - fw if side == "left" else origin[0], origin[1]],
            "frames": 16,
            "fps": 8,
        }
    wet = water[..., 3] > 10
    near_water = cv2.dilate(wet.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0

    # Borda: mata fechada longe da clareira, tufos soltos perto dela, sombra azul escura entre as árvores.
    pieces = sprites(theme)
    back = np.clip((inside - 1.25) / 0.45, 0, 1)
    back = (
        np.asarray(
            Image.fromarray((back * 255).astype(np.uint8)).filter(
                ImageFilter.GaussianBlur(4)
            )
        )
        / 255.0
    )
    rim = np.zeros((H, W, 4), np.float32)
    rim[..., :3] = FOREST_DARK[theme]
    rim[..., 3] = 0.75 * back * 255
    rim_img = image(rim)
    trees = [k for k in plan["kinds"] if k == "pine"]
    rocks = [k for k in plan["kinds"] if k != "pine"]
    # As pedras são detalhe: no máximo uma peça em cinco da borda.
    share = min(0.2, len(rocks) / max(1, len(plan["kinds"])))
    step = 23 / math.sqrt(plan["density"])
    # A árvore de destaque, como o carvalho do Bosque: na borda da clareira, no alto, do lado sem água.
    feature = None
    if plan["feature"]:
        cx, cy, rx, ry = plan["clearing"]
        sign = 1 if side == "left" else -1
        fx, fy = cx + sign * 0.62 * rx, cy - 0.70 * ry
        fx = min(max(fx, 70), W - 70)
        # Sobe a árvore até sair da frente dos objetos soltos do layout.
        while fy > 60 and any(
            abs(x - fx) < 70 and -20 < y - fy < 110 for _, x, y in plan["objects"]
        ):
            fy -= 10
        if not near_water[int(fy), int(fx)]:
            feature = ("oak", int(fx), int(fy))
    border = []
    y = -30.0
    while y < H + 60:
        x = -20.0
        while x < W + 20:
            px, py = x + rng.uniform(-7, 7), y + rng.uniform(-7, 7)
            d = float(distance(plan, px, py))
            xi, yi = int(min(max(px, 0), W - 1)), int(min(max(py, 0), H - 1))
            clump = 0.5 + 0.5 * math.sin(px / 37 + seed) * math.sin(py / 29 + 0.3)
            if feature and abs(px - feature[1]) < 70 and -150 < py - feature[2] < 25:
                x += step - 3
                continue
            if (
                d >= 1.08
                and not near_water[yi, xi]
                and rng.random()
                <= min(1.0, 0.4 + 0.9 * (d - 1.08)) * (0.45 + 0.8 * clump)
            ):
                roll = rng.random()
                if trees and roll < 0.1:
                    piece = "gold-" + rng.choice(TREES)
                elif roll < 0.17:
                    piece = "berries"
                elif trees and rng.random() >= share:
                    piece = rng.choice(TREES)
                else:
                    piece = rng.choice(
                        [p for k in rocks or ["rock"] for p in PIECES[k]]
                    )
                border.append((piece, px, py, d))
            x += step - 3
        y += step
    for piece, px, py, d in sorted(border, key=lambda b: b[2]):
        sprite = pieces[piece]["full"].copy()
        w = sprite.shape[1]
        ax, ay = pieces[piece]["spec"]["anchor"]
        if rng.random() < 0.5:
            sprite, ax = sprite[:, ::-1].copy(), w - 1 - ax
        sprite[..., :3] *= max(0.55, 1.12 - 0.28 * d) * rng.uniform(0.93, 1.05)
        shadow(rim_img, px + 3, py, w // 3, SHADOW[theme])
        rim_img.alpha_composite(image(sprite), (int(px - ax), int(py - ay)))

    # Peças soltas na clareira: separadas, com copa e base, como no Bosque.
    scene_assets, instances, used = {}, [], {}
    ground_img = image(ground)
    if feature:
        used["oak"] = pieces["oak"]
        instances.append(list(feature))
        shadow(ground_img, feature[1] + 6, feature[2], 18, SHADOW[theme])
    for i, (kind, x, y) in enumerate(plan["objects"]):
        piece = PIECES[kind][i % len(PIECES[kind])]
        if wet[int(y), int(x)]:
            raise ValueError("Confira os objetos: um deles está na água.")
        used[piece] = pieces[piece]
        instances.append([piece, int(x), int(y)])
        shadow(ground_img, x + 3, y, pieces[piece]["full"].shape[1] // 3, SHADOW[theme])
    for piece, entry in used.items():
        full = image(entry["full"])
        full.save(folder / f"{piece}.png")
        spec = dict(entry["spec"])
        if "crown" in spec:
            c = spec["crown"]
            full.crop((0, 0, full.width, c)).save(folder / f"{piece}-crown.png")
            full.crop((0, c, full.width, full.height)).save(
                folder / f"{piece}-base.png"
            )
        if "empty" in entry:
            image(entry["empty"]).save(folder / f"{piece}-empty.png")
        scene_assets[piece] = spec

    flowers = recolor(theme, "flowers", load("flowers"))
    ground_img.convert("RGB").save(folder / "terrain.png")
    rim_img.save(folder / "rim.png")
    image(flowers).save(folder / "flowers.png")
    image(water).save(folder / "water.png")
    for i, frame in enumerate(frames):
        image(frame).save(folder / f"stream-{i:02}.png")
    for i in range(4):
        shutil.copy(FAMILY / f"walk-{i}.png", folder / f"walk-{i}.png")
    walk = ((inside < 0.97) & ~near_water).astype(np.uint8)
    for piece, x, y in instances:
        cv2.ellipse(
            walk, (x, y), tuple(scene_assets[piece]["radius"]), 0, 0, 360, 0, -1
        )
    walkable = walk.astype(bool)
    Image.fromarray(walk * 255, "L").save(folder / "walkable.png")

    cx, cy, rx, ry = plan["clearing"]
    spawn = [int(cx), int(cy)]
    route = [spawn]
    for k in range(7):
        a = k / 7 * math.tau
        px, py = int(cx + 0.55 * rx * math.cos(a)), int(cy + 0.55 * ry * math.sin(a))
        if walkable[py, px]:
            route.append([px, py])
    route.append(spawn)
    scene = {
        "instances": instances,
        "spawn": spawn,
        "route": route,
        "size": [W, H],
        "assets": scene_assets,
        "layers": ["terrain", "rim", "flowers"],
        "collision": "walkable",
        "actor": {"frames": 4, "anchor": [21, 43]},
    }
    contacts = []
    if stream:
        scene["stream"] = stream
        scene["falls"] = (
            [W - FALLS[2], FALLS[1], W - FALLS[0], FALLS[3]]
            if side == "left"
            else FALLS
        )
        contacts = [
            {
                "role": "pond",
                "point": [W - POND[0] if side == "left" else POND[0], POND[1]],
            }
        ]
    (folder / "scene.json").write_text(json.dumps(scene, indent=1))
    family = yaml.safe_load((ROOT / "scenes/bosque.yaml").read_text())
    recipe = {
        "name": name,
        "family": "bosque",
        "animation": {
            k: v for k, v in family["animation"].items() if k in scene_assets
        },
        "contacts": contacts,
    }
    (folder / "sources").mkdir()
    (folder / "sources/recipe.yaml").write_text(yaml.safe_dump(recipe, sort_keys=False))
    (folder / "sources/layout.yaml").write_text(
        yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
    )
    preview = render_preview(folder, scene)
    preview.save(folder / "preview.png")
    compare(preview, folder / f"{name}-comparacao.png")
    from bundle import export

    export(folder, recipe)
    return folder


def render_preview(folder, scene):
    """A cena como o jogo desenha: chão, água, borda, flores, peças por altura e o bichinho de teste na partida."""
    canvas = Image.open(folder / "terrain.png").convert("RGBA")
    canvas.alpha_composite(Image.open(folder / "water.png").convert("RGBA"))
    if scene.get("stream"):
        sx, sy = scene["stream"]["origin"]
        canvas.alpha_composite(
            Image.open(folder / "stream-00.png").convert("RGBA"), (sx, sy)
        )
    for layer in ("rim", "flowers"):
        canvas.alpha_composite(Image.open(folder / f"{layer}.png").convert("RGBA"))
    actor = Image.open(folder / "walk-0.png").convert("RGBA")
    drawn = [(p, x, y) for p, x, y in scene["instances"]]
    drawn.append(("__actor", *scene["spawn"]))
    for piece, x, y in sorted(drawn, key=lambda d: d[2]):
        if piece == "__actor":
            ax, ay = scene["actor"]["anchor"]
            canvas.alpha_composite(actor, (x - ax, y - ay))
            continue
        ax, ay = scene["assets"][piece]["anchor"]
        canvas.alpha_composite(
            Image.open(folder / f"{piece}.png").convert("RGBA"), (x - ax, y - ay)
        )
    return canvas.convert("RGB")


def compare(preview, out):
    """A prévia ao lado do Bosque, na mesma escala, para conferir o traço."""
    family = Image.open(FAMILY / "preview.png").convert("RGB")
    board = Image.new("RGB", (W * 2 + 10, H), "white")
    board.paste(family, (0, 0))
    board.paste(preview, (W + 10, 0))
    board.resize((board.width * 2, board.height * 2), Image.Resampling.NEAREST).save(
        out
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layout", type=Path, help="um layout de layouts/*.yaml")
    parser.add_argument("--output", type=Path, default=Path("runs"))
    args = parser.parse_args()
    print(build_kit(yaml.safe_load(args.layout.read_text()), args.output))


if __name__ == "__main__":
    main()
