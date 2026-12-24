"""Reúne uma pintura na grade da receita, recortes de cenário e piso de passeio."""

import argparse
import json
import re
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image

from bundle import export
from modular import mask


def build(recipe: Path, output: Path, guide=None):
    spec = yaml.safe_load(recipe.read_text())
    output.mkdir(parents=True, exist_ok=True)
    with Image.open(guide or recipe.parent / spec["guide"]) as source:
        size = tuple(spec.get("size", [1024, 1536]))
        if size not in {(376, 600), (1024, 1536)} or source.size != size:
            raise ValueError(
                "Confira a grade da receita e da pintura (376 × 600 ou 1024 × 1536)."
            )
        floor = source.convert("RGBA")
    removed = Image.new("L", floor.size)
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
        for hole in obj.get("holes", []):
            alpha.paste(0, mask=mask(floor.size, hole))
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
        if obj.get("lift"):
            # Reconstrói o fundo que aparece quando o parapeito perde opacidade.
            if [a + b for a, b in zip(box[:2], obj["anchor"], strict=True)] != obj[
                "at"
            ]:
                raise ValueError("A peça destacada precisa voltar à posição original.")
            removed.paste(255, mask=alpha)
        tile.save(output / f"{key}.png")
        assets[key] = {"anchor": obj["anchor"], "radius": obj["radius"]}
        if "crown" in obj:
            cut = obj["crown"]
            if not 0 < cut < tile.height:
                raise ValueError(f"Confira a divisão da copa de {key}.")
            tile.crop((0, 0, tile.width, cut)).save(output / f"{key}-crown.png")
            tile.crop((0, cut, tile.width, tile.height)).save(
                output / f"{key}-base.png"
            )
            assets[key]["crown"] = cut
        instances.append([key, *obj["at"]])
    if removed.getbbox():
        fill = cv2.inpaint(
            np.array(floor.convert("RGB")), np.asarray(removed), 4, cv2.INPAINT_TELEA
        )
        if size == (376, 600):
            # Só o fundo oculto recebe a reconstrução. Preserve as cores da guia.
            palette = floor.convert("RGB").quantize(colors=64, dither=Image.Dither.NONE)
            patch = Image.fromarray(fill).quantize(
                palette=palette, dither=Image.Dither.NONE
            )
            floor.paste(patch.convert("RGBA"), mask=removed)
        else:
            floor = Image.fromarray(fill).convert("RGBA")
    floor.save(output / "terrain.png")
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
