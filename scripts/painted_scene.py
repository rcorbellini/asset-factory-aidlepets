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


def shorten_shadow(floor, spec):
    """Encurta só a sombra projetada. Preserva o pé e a areia ao redor."""
    box = spec["box"]
    patch = floor.crop(box)
    shade = np.asarray(patch)[:, :, 0] < spec["red_limit"]
    # Reponha o piso com a cor da areia livre na mesma linha.
    pixels = np.array(patch)
    pixels[shade] = np.broadcast_to(pixels[:, -1:], pixels.shape)[shade]
    overlay = patch.copy()
    overlay.putalpha(Image.fromarray(shade).convert("L"))
    small = overlay.resize((spec["width"], patch.height), Image.Resampling.NEAREST)
    clean = Image.fromarray(pixels)
    clean.paste(small, (0, 0), small)
    floor.paste(clean, box)


def tide_frames(floor, output, spec):
    """Separa o mar por cor e move as faixas na grade nativa. O quadro zero é a guia."""
    height, surf = spec["height"], spec["surf"]
    if not 0 < height <= floor.height or not 0 < surf <= 3:
        raise ValueError("Confira a altura da água e o alcance da maré.")
    pixels = np.array(floor.crop((0, 0, floor.width, height)))
    colors = [list(bytes.fromhex(value)) for value in spec["colors"]]
    water = np.logical_or.reduce(
        [np.all(pixels[:, :, :3] == color, axis=2) for color in colors]
    )
    # Nas pontas, a água encosta em pedras. Só a faixa de areia recebe a onda.
    y, x = np.indices(water.shape)
    coast = np.max(np.where(water, y, -1), axis=0)
    # Pequenos reflexos da cor da areia entre dois pontos de espuma também se movem.
    left, right = spec["beach"]
    start, end = spec["breakers"]
    open_beach = (coast > start - 2) & (x >= left) & (x < right)
    water |= open_beach & (y <= coast + 1)
    coast = np.max(np.where(water, y, -1), axis=0)
    sand = (y > coast) & (y <= coast + surf) & (pixels[:, :, 0] > 240)
    pixels[~water] = 0
    Image.fromarray(pixels).save(output / "water.png")
    floor.paste(
        tuple(spec["sand"]) + (255,),
        (0, 0, floor.width, height),
        Image.fromarray(water),
    )
    distance = cv2.distanceTransform(water.astype(np.uint8), cv2.DIST_L1, 3)
    # Um ciclo completo. A espuma sobe e recua, o brilho no fundo corre de lado.
    reach = np.clip((coast - start) / (end - start), 0, 1)
    for i in range(16):
        phase = i * np.pi / 8
        swell = np.sin(phase) * np.cos(x * 0.034) + 0.45 * np.sin(phase * 2) * np.sin(
            x * 0.034
        )
        dy = np.rint(surf * reach * swell * np.clip((y - 48) / 55, 0, 1)).astype(int)
        dx = np.rint(
            2
            * (np.sin(phase + y * 0.16) - np.sin(y * 0.16))
            * np.clip((80 - y) / 20, 0, 1)
        ).astype(int)
        frame = pixels[
            np.clip(y - dy, 0, height - 1), np.clip(x - dx, 0, floor.width - 1)
        ].copy()
        mobile = (distance > 3) | ((y >= coast - 5) & (reach > 0) & (water | sand))
        frame[~mobile] = pixels[~mobile]
        # Um deslocamento junto às pedras não pode perfurar a superfície.
        gaps = water & (frame[:, :, 3] == 0) & (y < coast - surf)
        frame[gaps] = pixels[gaps]
        Image.fromarray(frame).save(output / f"stream-{i:02}.png")
    return {"origin": [0, 0], "frames": 16, "fps": 8}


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
    if "shadow" in spec:
        shorten_shadow(floor, spec["shadow"])
    removed = Image.new("L", floor.size)
    mask(floor.size, spec["walkable"]).save(output / "walkable.png")
    assets = {}
    instances = [["glow", *point] for point in spec["lights"]]
    # As receitas antigas exportam a luz mesmo quando a cena não a instancia.
    if instances or spec.get("export_glow", True):
        y, x = np.mgrid[-48:49, -48:49]
        light = np.zeros((97, 97, 4), dtype=np.uint8)
        light[:, :, :3] = [255, 122, 35]
        light[:, :, 3] = np.round(220 * np.maximum(0, 1 - np.hypot(x, y) / 48) ** 3)
        Image.fromarray(light).save(output / "glow.png")
        assets = {"glow": {"anchor": [48, 48], "radius": [0, 0]}}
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
        if color := obj.get("key"):
            distance = np.linalg.norm(
                np.asarray(floor)[:, :, :3] - np.array(color["rgb"]), axis=2
            )
            alpha.paste(0, mask=Image.fromarray(distance < color["tolerance"]))
            if "solid" in obj:
                alpha.paste(255, mask=mask(floor.size, obj["solid"]))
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
    if "floor_sample" in spec:
        # A praia tem faixas de areia livres entre as peças. Prolongue-as sob os recortes.
        x = spec["floor_sample"]
        strip = floor.crop((x, 0, x + 1, floor.height))
        floor.paste(strip.resize(floor.size, Image.Resampling.NEAREST), mask=removed)
    elif removed.getbbox():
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

    scene = {
        "size": floor.size,
        "layers": ["terrain"],
        "collision": "walkable",
        "assets": assets,
        "instances": instances,
    }
    if "tide" in spec:
        scene["stream"] = tide_frames(floor, output, spec["tide"])
    floor.save(output / "terrain.png")
    (output / "scene.json").write_text(json.dumps(scene))
    return export(output, {"contacts": spec["contacts"], "animation": spec["assets"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipe", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(build(args.recipe, args.output))
