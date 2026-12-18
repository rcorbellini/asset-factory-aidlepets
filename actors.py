"""Compila poses em pixels inteiros. O relógio do jogo continua soberano."""

import argparse
import json
import re
import time
from pathlib import Path
from uuid import uuid4

import yaml
from PIL import Image, ImageColor

from asset_factory import digest


def build_actor(recipe, output="runs"):
    recipe = Path(recipe)
    raw = recipe.read_bytes()
    spec = yaml.safe_load(raw)
    w, h = spec["size"]
    if not all(type(v) is int and 1 <= v <= 512 for v in (w, h)):
        raise ValueError("Confira a grade.")

    def check(x, y):
        if type(x) != int or type(y) != int or not (0 <= x < w and 0 <= y < h):
            raise ValueError("Ponto fora da grade.")
        return [x, y]

    parts = {}
    planes = ("far", "floor", "ground", "body", "air")
    for name, p in spec["parts"].items():
        if (
            not re.fullmatch("[a-z][a-z0-9_-]*", name)
            or p.get("plane", "body") not in planes
        ):
            raise ValueError("Confira a peça e seu plano.")
        if "png" in p:
            src = (recipe.parent / p["png"]).resolve()
            if not src.is_relative_to(recipe.parent.resolve()):
                raise ValueError("Use um PNG local.")
            image = Image.open(src).convert("RGBA")
        else:
            rows = p["rows"]
            image = Image.new("RGBA", (len(rows[0]), len(rows)))
            for y, row in enumerate(rows):
                if len(row) != image.width:
                    raise ValueError("Linha irregular.")
                for x, symbol in enumerate(row):
                    if symbol != ".":
                        image.putpixel(
                            (x, y), ImageColor.getrgb(spec["palette"][symbol])
                        )
        if not image.getbbox():
            raise ValueError("Peça vazia.")
        parts[name] = image
    manifest = {
        "kind": "actor",
        "version": 1,
        "size": [w, h],
        "feet": check(*spec["feet"]),
        "fps": 8,
        "clips": {},
        "parts": {},
    }
    frames = []
    for clip, poses in spec["clips"].items():
        timeline = []
        tick = 0
        for pose in poses:
            duration = pose["ticks"]
            if type(duration) != int or duration < 1:
                raise ValueError("Use tempos inteiros positivos.")
            move = pose.get("move", {})
            show = pose.get("show", [])
            hide = pose.get("hide", [])
            if set(show) & set(hide):
                raise ValueError("A peça não pode aparecer e sumir no mesmo quadro.")
            if (set(move) | set(show) | set(hide)) - parts.keys():
                raise ValueError("Peça desconhecida.")
            placements = {}
            frame = Image.new("RGBA", (w, h))
            for plane in planes:
                for name, p in spec["parts"].items():
                    visible = p.get("visible", plane == "body")
                    if (
                        p.get("plane", "body") != plane
                        or name in hide
                        or (not visible and name not in show)
                    ):
                        continue
                    dx, dy = move.get(name, [0, 0])
                    x, y = p["at"]
                    at = check(x + dx, y + dy)
                    image = parts[name]
                    check(at[0] + image.width - 1, at[1] + image.height - 1)
                    placements[name] = at
                    frame.alpha_composite(image, tuple(at))
            anchors = {}
            for key, (part, x, y) in (
                spec["anchors"] | pose.get("anchors", {})
            ).items():
                if part not in placements:
                    raise ValueError(f"Reaponte a âncora {key} para uma peça visível.")
                px, py = placements[part]
                anchors[key] = check(px + x, py + y)
            timeline.append(
                {
                    "frame": len(frames),
                    "start": tick,
                    "ticks": duration,
                    "cue": pose.get("cue"),
                    "at": placements,
                    "anchors": anchors,
                }
            )
            frames.append(frame)
            tick += duration
        if not timeline:
            raise ValueError("Clipe vazio.")
        cues = [p["cue"] for p in timeline if p["cue"]]
        if clip in ("cast", "attack") and cues != (
            ["warn", "release", "impact", "recover"]
            if clip == "cast"
            else ["warn", "impact", "recover"]
        ):
            raise ValueError("Confira a ordem dos sinais.")
        manifest["clips"][clip] = timeline
    if (
        not {"idle", "walk", "attack", "cast", "hit", "fall"}
        <= manifest["clips"].keys()
    ):
        raise ValueError("Faltam ações.")
    folder = Path(output) / (time.strftime("%Y%m%d-%H%M%S-") + uuid4().hex[:8])
    folder.mkdir(parents=True)
    for name, image in parts.items():
        file = "part-" + name + ".png"
        image.save(folder / file)
        manifest["parts"][name] = {
            "file": file,
            "plane": spec["parts"][name].get("plane", "body"),
        }
        if "png" in spec["parts"][name]:
            spec["parts"][name]["png"] = file
    (folder / "actor.yaml").write_text(yaml.safe_dump(spec, sort_keys=False))
    sheet = Image.new("RGBA", (w * len(frames), h))
    for i, image in enumerate(frames):
        sheet.paste(image, (w * i, 0))
    sheet.save(folder / "sheet.png")
    previews = []
    scale = max(1, min(6, 384 // max(w, h)))
    for frame in frames:
        bg = Image.new("RGB", (w, h), "#efd49a")
        bg.paste(frame, mask=frame)
        previews.append(bg.resize((w * scale, h * scale), Image.Resampling.NEAREST))
    previews[0].save(
        folder / "preview.gif",
        save_all=True,
        append_images=previews[1:],
        duration=[p["ticks"] * 125 for seq in manifest["clips"].values() for p in seq],
        loop=0,
    )
    manifest["hashes"] = {f.name: digest(f) for f in sorted(folder.iterdir())}
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipe", type=Path)
    print(build_actor(parser.parse_args().recipe))
