"""Exporta camadas sem dependências do motor que vai consumi-las."""

import argparse
import json
import re
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image

import asset_factory as af


def split(image, centers):
    """Divide pela semente mais próxima, com um pixel de sangria para o vento."""
    w, h = image.size
    y, x = np.indices((h, w))
    labels = np.argmin(
        [(x / w - u) ** 2 + (y / h - v) ** 2 for u, v in centers], axis=0
    )
    fill = np.asarray(image)
    for i in range(len(centers)):
        area = cv2.dilate((labels == i).astype(np.uint8), np.ones((3, 3), np.uint8))
        tile = Image.fromarray(np.where(area[:, :, None], fill, 0).astype(np.uint8))
        if tile.getbbox():
            yield tile


def export(folder, recipe=None):
    folder = Path(folder)
    scene = json.loads((folder / "scene.json").read_text())
    recipe = recipe or yaml.safe_load((folder / "sources/recipe.yaml").read_text())
    out = folder / "bundle"
    out.mkdir(exist_ok=True)
    plan = {
        "format": 1,
        "size": scene["size"],
        "instances": scene["instances"],
        "assets": {},
        "layers": [],
        "contacts": recipe.get("contacts", []),
        "files": {},
    }

    def read(key):
        if not re.fullmatch("[a-z][a-z0-9_-]*", key):
            raise ValueError(f"Nome de peça inválido: {key}")
        return Image.open(folder / (key + ".png")).convert("RGBA")

    def save(key, im):
        if key in plan["files"]:
            raise ValueError(f"Peça repetida: {key}")
        path = out / (key + ".png")
        im.save(path)
        plan["files"][key] = af.digest(path)
        return key

    def part(items, key, im, offset=(0, 0), motion=0, period=42, phase=0, role="fixed"):
        box = im.getbbox()
        if box is None:
            return
        cut = im.crop(box)
        items.append(
            {
                "file": save(key, cut),
                "at": [offset[0] + box[0], offset[1] + box[1]],
                "pivot": [cut.width // 2, cut.height - 1],
                "amplitude": motion,
                "period": period,
                "phase": phase,
                "role": role,
            }
        )

    for key in scene["layers"]:
        image = read(key)
        if key == "flowers":
            count, labels, stats, _ = cv2.connectedComponentsWithStats(
                cv2.dilate(np.asarray(image)[:, :, 3], np.ones((7, 7), np.uint8))
            )
            for i in range(1, count):
                x, y, w, h = map(int, stats[i, :4])
                tile = image.crop((x, y, x + w, y + h))
                tile.putalpha(
                    Image.fromarray(
                        np.where(
                            labels[y : y + h, x : x + w] == i,
                            np.asarray(tile)[:, :, 3],
                            0,
                        ).astype(np.uint8)
                    )
                )
                part(
                    plan["layers"],
                    f"flowers-{i}",
                    tile,
                    (x, y),
                    1,
                    29 + i % 8,
                    i * 4,
                    "grass",
                )
        else:
            part(plan["layers"], key, image)
    plan["collision"] = save("walkable", read(scene["collision"]))
    if scene.get("stream"):
        stream = scene["stream"]
        plan["stream"] = {
            "at": stream["origin"],
            "fps": stream["fps"],
            "frames": [
                save(f"stream-{i:02}", read(f"stream-{i:02}"))
                for i in range(stream["frames"])
            ],
        }
    for name, spec in scene["assets"].items():
        image = read(name)
        rig = recipe.get("animation", {}).get(name, {})
        parts = []
        plan["assets"][name] = {
            "anchor": spec["anchor"],
            "radius": spec["radius"],
            "role": rig.get("role", name),
            "parts": parts,
        }
        if "crown" in spec:
            part(parts, name + "-base", read(name + "-base"), (0, spec["crown"]))
            image = read(name + "-crown")
        if spec.get("interact") == "harvest":
            plain = read(name + "-empty")
            fruit = np.array(image)
            fruit[np.all(fruit == np.asarray(plain), axis=2)] = 0
            for i, tile in enumerate(
                split(
                    Image.fromarray(fruit),
                    [[0.3, 0.4], [0.64, 0.32], [0.74, 0.65], [0.44, 0.72]],
                )
            ):
                part(
                    parts,
                    f"{name}-fruit-{i}",
                    tile,
                    motion=1,
                    period=33,
                    phase=i,
                    role="fruit",
                )
            image = plain
        centers = rig.get("centers")
        if not centers and "crown" in spec:
            centers = [[0.5, 0.18], [0.22, 0.66], [0.78, 0.66]]
        if centers:
            if image.getchannel("A").getextrema()[1] != 255:
                raise ValueError("Confira a opacidade da peça.")
            for i, tile in enumerate(split(image, centers)):
                part(
                    parts,
                    f"{name}-leaf-{i}",
                    tile,
                    motion=rig.get("amplitude", 1),
                    period=37 + i * 5,
                    phase=i * 7,
                    role="leaf",
                )
            parts.sort(key=lambda p: p["role"] == "fruit")
        else:
            part(parts, name, image)
    af.save_json(out / "bundle.json", plan)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--recipe", type=Path)
    args = parser.parse_args()
    print(
        export(
            args.folder,
            yaml.safe_load(args.recipe.read_text()) if args.recipe else None,
        )
    )
