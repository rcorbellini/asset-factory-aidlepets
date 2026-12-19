"""Etapa 1 da pipeline de cenários: a estrutura em 3D e os mapas de controle.

Uma receita de layout (layouts/*.yaml) diz onde fica a clareira, o que forma as bordas, por onde corre a água e
quais objetos ficam no meio. Este módulo expande a receita num plano determinístico, chama o Blender sem tela
(blender_scene.py, no Python de runtime/blender) e transforma os passes renderizados em profundidade, contornos,
uma máscara por objeto, a guia de 376 × 600 e a receita do cenário no formato de scenes/*.yaml.
"""

import argparse
import json
import math
import os
import random
import subprocess
import time
from pathlib import Path
from uuid import uuid4

import cv2
import numpy as np
import yaml
from PIL import Image, ImageDraw

GRID = (376, 600)
RENDER = (752, 1200)
ROOT = Path(__file__).resolve().parent
BLENDER = ROOT / "runtime/blender/bin/python"
GROUNDS = ("snow", "grass", "sand", "stone")
KINDS = ("pine", "rock", "bush", "crystal", "cliff")
SIDES = ("none", "left", "right", "top", "bottom")
# Cores de base por chão. Só servem para o bloco de cor e o init da pintura; o estilo vem na etapa 3.
PALETTES = {
    "snow": {
        "ground": "#e6edf4",
        "pine": "#24504f",
        "rock": "#7b7f88",
        "bush": "#5d7a6e",
        "crystal": "#9fd8ee",
        "cliff": "#8a8f99",
        "water": "#3f9fae",
        "trunk": "#5a3a2a",
        "cap": "#f4f8fb",
    },
    "grass": {
        "ground": "#6f8f3a",
        "pine": "#1f4a40",
        "rock": "#9a8a6a",
        "bush": "#3f6b2a",
        "crystal": "#b9e3ef",
        "cliff": "#8c7d5f",
        "water": "#3c8ea0",
        "trunk": "#5a3a22",
        "cap": "#2e6a4c",
    },
    "sand": {
        "ground": "#e2c38c",
        "pine": "#3a6b3a",
        "rock": "#9b8f80",
        "bush": "#4f7a3a",
        "crystal": "#f0e2c0",
        "cliff": "#a8916b",
        "water": "#2fa5b5",
        "trunk": "#6b4a2a",
        "cap": "#4f8a3f",
    },
    "stone": {
        "ground": "#8d8a84",
        "pine": "#2c4a3c",
        "rock": "#6a6864",
        "bush": "#4c5f3f",
        "crystal": "#c0a0e0",
        "cliff": "#5e5b57",
        "water": "#3a7f90",
        "trunk": "#4a3326",
        "cap": "#3c5c4a",
    },
}
TILT = 35.0  # graus da câmera a partir da vertical: vista de cima e um pouco de frente.


def load(path):
    data = yaml.safe_load(Path(path).read_text())
    return expand(data)


def expand(data):
    """Valida a receita e devolve o plano com cada objeto no lugar, sempre igual para a mesma seed."""
    name = str(data.get("name", ""))
    if not name or not name.replace("-", "").isalnum() or name != name.lower():
        raise ValueError("Confira o nome: letras minúsculas, números e hífen.")
    ground = data.get("ground", "grass")
    if ground not in GROUNDS:
        raise ValueError(f"Use um chão entre {', '.join(GROUNDS)}.")
    w, h = GRID
    clearing = data.get("clearing", {})
    cx, cy = clearing.get("center", [w // 2, h // 2 + 20])
    rx, ry = clearing.get("radius", [w * 0.36, h * 0.33])
    if not (0 < cx < w and 0 < cy < h and 20 <= rx <= w and 20 <= ry <= h):
        raise ValueError(
            "Confira a clareira: o centro dentro da guia e os raios de pelo menos 20 px."
        )
    water = data.get("water", {}) or {}
    side = water.get("side", "none")
    if side not in SIDES:
        raise ValueError(f"Use a água em um destes lados: {', '.join(SIDES)}.")
    border = data.get("border", {}) or {}
    kinds = border.get("kinds", ["pine", "rock"])
    if not kinds or set(kinds) - set(KINDS):
        raise ValueError(f"Use nas bordas tipos entre {', '.join(KINDS)}.")
    rng = random.Random(int(data.get("seed", 7)))
    stream = river(side, int(water.get("width", 24)), rng) if side != "none" else []
    objects = []

    def add(kind, x, y, size, edge):
        objects.append(
            {
                "name": f"{kind}{sum(o['kind'] == kind for o in objects) + 1}",
                "kind": kind,
                "at": [round(x, 1), round(y, 1)],
                "size": round(size, 2),
                "border": edge,
                "turn": round(rng.uniform(0, 360), 1),
            }
        )

    density = float(border.get("density", 1.0))
    if not 0.2 <= density <= 3:
        raise ValueError("Use a densidade das bordas entre 0.2 e 3.")
    step = 26 / math.sqrt(density)
    y = -10.0
    while y < h + 30:
        x = -10.0
        while x < w + 10:
            px, py = x + rng.uniform(-9, 9), y + rng.uniform(-9, 9)
            inside = ((px - cx) / (rx + 18)) ** 2 + ((py - cy) / (ry + 18)) ** 2 < 1
            if not inside and not near(stream, px, py, 22):
                kind = rng.choice(kinds)
                add(
                    kind,
                    px,
                    py,
                    rng.uniform(0.8, 1.35) * (1.25 if py > h * 0.8 else 1.0),
                    True,
                )
            x += step
        y += step
    for item in data.get("objects", []) or []:
        kind, (x, y) = item.get("kind"), item.get("at", [None, None])
        if kind not in KINDS or not (0 <= x < w and 0 <= y < h):
            raise ValueError(
                "Confira os objetos: tipo conhecido e posição dentro da guia."
            )
        add(kind, x, y, float(item.get("size", 1.0)), False)
    if not any(not o["border"] for o in objects):
        raise ValueError("Ponha pelo menos um objeto na clareira, em objects.")
    return {
        "name": name,
        "ground": ground,
        "palette": PALETTES[ground],
        "clearing": [cx, cy, rx, ry],
        "stream": stream,
        "stream_width": int(water.get("width", 24)),
        "objects": objects,
        "tilt": TILT,
        "grid": list(GRID),
        "render": list(RENDER),
        "seed": int(data.get("seed", 7)),
        "brief": data.get("brief", ""),
    }


def river(side, width, rng):
    """Um riacho que serpenteia junto do lado pedido, de ponta a ponta da guia."""
    w, h = GRID
    points = []
    if side in ("left", "right"):
        base = width * 1.3 if side == "left" else w - width * 1.3
        phase = rng.uniform(0, math.tau)
        for y in range(-20, h + 21, 20):
            points.append([round(base + 12 * math.sin(y / 70 + phase), 1), y])
    else:
        base = width * 1.3 if side == "top" else h - width * 1.3
        phase = rng.uniform(0, math.tau)
        for x in range(-20, w + 21, 20):
            points.append([x, round(base + 12 * math.sin(x / 60 + phase), 1)])
    return points


def near(stream, x, y, reach):
    return any((x - a) ** 2 + (y - b) ** 2 < reach**2 for a, b in stream)


def blender_python():
    path = Path(os.environ.get("ASSET_BLENDER_PYTHON", BLENDER))
    if not path.exists():
        raise RuntimeError(
            "Instale o Blender com bash scripts/setup.sh (runtime/blender)."
        )
    return path


def render(plan, folder):
    """Roda o Blender sem tela e devolve a pasta com color.png, depth.png, index.png e objects.json."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "plan.json").write_text(json.dumps(plan, indent=1))
    subprocess.run(
        [
            str(blender_python()),
            str(ROOT / "blender_scene.py"),
            str(folder / "plan.json"),
            str(folder),
        ],
        check=True,
        timeout=1800,
    )
    decode(folder)
    return folder


def decode(folder):
    """Converte os passes de 16 bits do Blender: profundidade em 8 bits e o índice de volta em inteiros."""
    folder = Path(folder)
    info = json.loads((folder / "objects.json").read_text())
    raw = np.asarray(Image.open(folder / "index_raw.png")).astype(np.float64)
    index = np.rint(raw / 65535 * info["index_scale"]).astype(np.uint16)
    Image.fromarray(index).save(folder / "index.png")
    depth = np.asarray(Image.open(folder / "depth_raw.png")).astype(np.float64) / 65535
    Image.fromarray((depth.clip(0, 1) * 255).astype(np.uint8)).save(
        folder / "depth.png"
    )


def maps(folder):
    """Os mapas de controle a partir dos passes: profundidade, contornos e uma máscara por objeto."""
    folder = Path(folder)
    info = json.loads((folder / "objects.json").read_text())
    index = np.asarray(Image.open(folder / "index.png")).astype(np.int64)
    depth = np.asarray(Image.open(folder / "depth.png").convert("L")).astype(np.float32)
    # Contorno: onde o objeto muda ou a profundidade salta. Linha branca em fundo preto, como o ControlNet lê.
    edges = np.zeros(index.shape, bool)
    edges[:, 1:] |= index[:, 1:] != index[:, :-1]
    edges[1:, :] |= index[1:, :] != index[:-1, :]
    gy, gx = np.gradient(cv2.GaussianBlur(depth, (0, 0), 1.0))
    edges |= np.hypot(gx, gy) > 6
    Image.fromarray((edges * 255).astype(np.uint8)).save(folder / "lineart.png")
    masks = folder / "masks"
    masks.mkdir(exist_ok=True)
    for obj in info["objects"]:
        Image.fromarray(((index == obj["index"]) * 255).astype(np.uint8)).save(
            masks / f"{obj['name']}.png"
        )
    return info


def recipe(folder, plan, info):
    """A receita do cenário no formato de scenes/*.yaml, tirada das máscaras e não da cor."""
    from scene_draft import path as route_of
    from scene_draft import points, rim_polygon, terrain_crop

    folder = Path(folder)
    small = np.asarray(
        Image.open(folder / "index.png").resize(GRID, Image.Resampling.NEAREST)
    ).astype(np.int64)
    by_index = {o["index"]: o for o in info["objects"]}
    border = np.isin(small, [i for i, o in by_index.items() if o["border"]])
    water = (
        small == info["water_index"]
        if info.get("water_index")
        else np.zeros_like(border)
    )
    ground = small == info["ground_index"]
    # A área andável é a maior mancha de chão sem borda e sem água, com os objetos do meio por cima.
    loose = np.isin(small, [i for i, o in by_index.items() if not o["border"]])
    # A clareira do layout limita o chão andável: o vão de neve entre as árvores da borda continua borda.
    cx, cy, rx, ry = plan["clearing"]
    yy, xx = np.indices(small.shape)
    inside = ((xx - cx) / (rx + 12)) ** 2 + ((yy - cy) / (ry + 12)) ** 2 <= 1
    free = ((ground | loose) & inside & ~border & ~water).astype(np.uint8)
    count, ids, stats, _ = cv2.connectedComponentsWithStats(free, connectivity=4)
    if count < 2:
        raise RuntimeError(
            "A clareira saiu fechada. Aumente o raio da clareira ou reduza a densidade das bordas."
        )
    walk = (ids == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    contours, _ = cv2.findContours(walk, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    contour = max(contours, key=cv2.contourArea)
    assets, instances, animation, blocked = {}, [], {}, np.zeros(walk.shape, np.uint8)
    for obj in info["objects"]:
        if obj["border"]:
            continue
        mask = (small == obj["index"]).astype(np.uint8)
        found, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        if not found:
            continue
        outline = max(found, key=cv2.contourArea)
        _, y, w, h = cv2.boundingRect(outline)
        fx, fy = (round(v / 2) for v in obj["foot"])
        fy = min(fy, y + h - 1)
        spec = {
            "prompt": f"single {obj['kind']}",
            "foot": [fx, fy],
            "radius": [max(3, round(w / 2.5)), max(2, round(h / 6))],
            "outline": points(outline),
        }
        if obj["kind"] == "pine" and h > 24:
            spec["crown"] = int(y + h - max(4, h // 8))
        assets[obj["name"]] = spec
        instances.append([obj["name"], fx, fy])
        animation[obj["name"]] = {"role": "fixed"}
        cv2.drawContours(blocked, [outline], -1, 1, thickness=cv2.FILLED)
    spawn, route = route_of(walk.astype(bool), blocked.astype(bool))
    out = {
        "profile": f"../profiles/{plan['name']}.yaml",
        "guide": f"../art/{plan['name']}/guia.png",
        "terrain": {
            "crop": terrain_crop(ground, (0, 0, *RENDER), RENDER[0] / GRID[0]),
            "style": "top down pixel art ground texture, even lighting",
            "negative": "objects, plants, trees, rocks, water, footprints, horizon, text",
            "denoise": 0.3,
            "prompt": f"flat {plan['ground']} ground texture seen from above",
        },
        "assets": assets,
        "rim": rim_polygon(contour),
        "instances": instances,
        "spawn": spawn,
        "route": route,
        "animation": animation,
        "layout": {"from": "blender", "seed": plan["seed"], "tilt": plan["tilt"]},
    }
    if water.any():
        found, _ = cv2.findContours(
            water.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE
        )
        out["water"] = points(max(found, key=cv2.contourArea), 2.0)
        edge = cv2.dilate(water.astype(np.uint8), np.ones((5, 5), np.uint8)) & walk
        ys, xs = np.nonzero(edge)
        if len(xs):
            order = np.argsort(np.hypot(xs - spawn[0], ys - spawn[1]))[:1]
            out["contacts"] = [
                {"role": "pond", "point": [int(xs[i]), int(ys[i])]} for i in order
            ]
    return out


def build_layout(path, output="runs", render_fn=render):
    """Do layout aos mapas e à receita. Devolve a pasta com o mesmo desenho de pastas do repositório."""
    plan = load(path)
    folder = Path(output) / (
        "layout-" + time.strftime("%Y%m%d-%H%M%S-") + uuid4().hex[:8]
    )
    control = folder / "controle"
    control.mkdir(parents=True)
    (control / "plan.json").write_text(json.dumps(plan, indent=1))
    render_fn(plan, control)
    info = maps(control)
    name = plan["name"]
    for sub in (f"art/{name}", "profiles", "scenes"):
        (folder / sub).mkdir(parents=True, exist_ok=True)
    color = Image.open(control / "color.png").convert("RGB")
    color.save(folder / "art" / name / "estrutura.png")
    color.resize(GRID, Image.Resampling.BOX).save(folder / "art" / name / "guia.png")
    profile = {
        "reference": f"../art/{name}/estrutura.png",
        "crop": [0, 0, *RENDER],
        "workflow": "../workflows/img2img-v1.json",
        "checkpoint": "v1-5-pruned-emaonly-fp16.safetensors",
        "lora": "sedatal-kohya.safetensors",
        "strength": 0.55,
        "style": "naturalistic pixel art, overhead view, top down RPG map",
        "negative": "horizon, sky, text",
        "steps": 20,
        "cfg": 5.0,
        "denoise": 0.2,
        "grid": list(GRID),
        "cell": 2,
        "scale": 1,
        "mask": False,
        "palette": "reference",
    }
    (folder / "profiles" / f"{name}.yaml").write_text(
        yaml.safe_dump(profile, sort_keys=False)
    )
    scene = recipe(control, plan, info)
    (folder / "scenes" / f"{name}.yaml").write_text(
        yaml.safe_dump(scene, sort_keys=False)
    )
    marked(folder / "art" / name / "guia.png", scene, folder / f"{name}-marcado.png")
    sheet(control, folder / f"{name}-mapas.png")
    return folder


def marked(guide, scene, out):
    from scene_draft import marked as draw_marked

    base = Image.open(guide).convert("RGB")
    draw_marked(base, scene, out)
    if scene.get("water"):
        from modular import mask

        image = Image.open(out).convert("RGBA")
        water = mask(GRID, scene["water"]).resize(image.size)
        tint = Image.new("RGBA", image.size, (40, 120, 255, 90))
        image.paste(tint, mask=water)
        image.save(out)


def sheet(control, out):
    """Os quatro mapas lado a lado: cor, profundidade, contornos e índice dos objetos."""
    names = ("color.png", "depth.png", "lineart.png", "index.png")
    tiles = []
    for n in names:
        im = Image.open(control / n)
        if n == "index.png":
            idx = np.asarray(im).astype(np.int64)
            rng = np.random.default_rng(3)
            lut = rng.integers(40, 255, (int(idx.max()) + 1, 3)).astype(np.uint8)
            im = Image.fromarray(lut[idx])
        tiles.append(im.convert("RGB").resize((GRID[0], GRID[1])))
    board = Image.new("RGB", (GRID[0] * 4 + 30, GRID[1]), "black")
    for i, t in enumerate(tiles):
        board.paste(t, (i * (GRID[0] + 10), 0))
    ImageDraw.Draw(board)
    board.save(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layout", type=Path)
    parser.add_argument("--output", type=Path, default=Path("runs"))
    args = parser.parse_args()
    print(build_layout(args.layout, args.output))
