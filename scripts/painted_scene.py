"""Reúne uma pintura de 1024 × 1536, recortes de cenário e piso de passeio."""

import argparse
import json
import re
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

from bundle import export
from modular import mask


def build(recipe: Path, output: Path, guide=None):
    spec = yaml.safe_load(recipe.read_text())
    output.mkdir(parents=True, exist_ok=True)
    with Image.open(guide or recipe.parent / spec["guide"]) as source:
        if source.size != (1024, 1536):
            raise ValueError("Use uma pintura de 1024 × 1536.")
        floor = source.convert("RGBA")
    floor.save(output / "terrain.png")
    mask(floor.size, spec["walkable"]).save(output / "walkable.png")
    y, x = np.mgrid[-48:49, -48:49]
    light = np.zeros((97, 97, 4), dtype=np.uint8)
    light[:, :, :3] = [255, 122, 35]
    light[:, :, 3] = np.round(220 * np.maximum(0, 1 - np.hypot(x, y) / 48) ** 3)
    Image.fromarray(light).save(output / "glow.png")
    assets = {"glow": {"anchor": [48, 48], "radius": [0, 0]}}
    instances = [["glow", *point] for point in spec["lights"]]
    for key, obj in spec["assets"].items():
        if not re.fullmatch("[a-z][a-z0-9_-]*", key) or key in {
            "terrain",
            "walkable",
            "glow",
        }:
            raise ValueError("Use um identificador de peça simples e livre.")
        alpha = mask(floor.size, obj["outline"])
        box = alpha.getbbox()
        if box is None:
            raise ValueError(f"Confira o contorno de {key}.")
        tile = floor.crop(box)
        if any(
            not 0 <= n < limit
            for n, limit in zip(obj["anchor"], tile.size, strict=True)
        ):
            raise ValueError(f"Confira o apoio de {key}.")
        tile.putalpha(alpha.crop(box))
        tile.save(output / f"{key}.png")
        assets[key] = {"anchor": obj["anchor"], "radius": obj["radius"]}
        instances.append([key, *obj["at"]])
    scene = {
        "size": floor.size,
        "layers": ["terrain"],
        "collision": "walkable",
        "assets": assets,
        "instances": instances,
    }
    (output / "scene.json").write_text(json.dumps(scene))
    return export(output, {"contacts": spec["contacts"], "animation": spec["assets"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipe", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(build(args.recipe, args.output))
