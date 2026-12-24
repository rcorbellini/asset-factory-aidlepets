"""Compila peças independentes de uma guia com máscaras definidas pelo artista."""

import json
import random
import shutil
import time
from pathlib import Path
from uuid import uuid4

import yaml
from PIL import Image, ImageDraw, ImageFilter, ImageOps

import asset_factory as af


def mask(size, outline):
    plane = Image.new("L", size)
    points = [tuple(map(int, xy.split(","))) for xy in outline.split()]
    ImageDraw.Draw(plane).polygon(points, fill=255)
    return plane


def build_scene(recipe, seed=722, output="runs", *, reuse=None):
    recipe = Path(recipe).resolve()
    data = yaml.safe_load(recipe.read_text())
    profile = recipe.parent / data["profile"]
    settings = yaml.safe_load(profile.read_text())
    guide = Image.open(recipe.parent / data["guide"]).convert("RGB")
    if not 0 <= seed < 2**64 - len(data["assets"]):
        raise ValueError("Selecione uma seed menor para acomodar todas as peças.")
    folder = Path(output).resolve() / (
        time.strftime("%Y%m%d-%H%M%S-") + uuid4().hex[:8]
    )
    folder.mkdir(parents=True)
    work = folder / "sources"
    work.mkdir()
    guide.save(work / "guide.png")
    frozen = dict(data, profile="profile.yaml", guide="guide.png")
    (work / "recipe.yaml").write_text(yaml.safe_dump(frozen, sort_keys=False))
    (work / "workflow.json").write_bytes(
        (profile.parent / settings["workflow"]).read_bytes()
    )
    (work / "source.png").write_bytes(
        (profile.parent / settings["reference"]).read_bytes()
    )
    (work / "profile.yaml").write_text(
        yaml.safe_dump(dict(settings, reference="source.png", workflow="workflow.json"))
    )
    scene = {k: data[k] for k in ("instances", "spawn", "route")}
    scene["falls"] = data.get("falls", [0, 0, 0, 0])
    if data.get("surf"):
        scene["surf"] = data["surf"]
    scene.update(
        size=guide.size,
        assets={},
        layers=["terrain", "rim", "flowers"],
        collision="walkable",
        actor={"frames": 4, "anchor": [21, 43]},
    )
    jobs = {}
    seeds = data.get("seeds", {})

    def run(name, image, prompt, options):
        cfg = {
            **settings,
            **options,
            "workflow": str((profile.parent / settings["workflow"]).resolve()),
        }
        ref = work / (name + ".png")
        image.save(ref)
        path = work / (name + ".yaml")
        cfg["reference"] = ref.name
        path.write_text(yaml.safe_dump(cfg))
        value = seeds.get(name, seed + len(jobs))
        if reuse and name in reuse:
            source = reuse[name]
            info = json.loads((source / "manifest.json").read_text())
            if info["seed"] != value or info["candidates"][0]["hashes"][
                "native.png"
            ] != af.digest(source / str(value) / "native.png"):
                raise ValueError(f"Peça anterior alterada: {name}")
            batch = work / source.name
            shutil.copytree(source, batch)
        else:
            batch = af.generate(path, prompt, value, 1, output=work)
        jobs[name] = str(batch.relative_to(folder))
        return Image.open(batch / str(value) / "native.png").convert("RGBA")

    terrain = data["terrain"].copy()
    base = run(
        "terrain",
        Image.open(profile.parent / settings["reference"]),
        terrain.pop("prompt"),
        terrain,
    )
    base.convert("RGB").save(folder / "terrain.png")
    for name, spec in data["assets"].items():
        alpha = mask(guide.size, spec["outline"])
        left, top, right, bottom = alpha.getbbox()
        piece = guide.crop((left, top, right, bottom))
        piece.putalpha(alpha.crop((left, top, right, bottom)))
        # Retira a cor do chão entre folhas finas sem alterar o contorno externo.
        if key := spec.get("key"):
            import numpy as np

            pixels = np.array(piece)
            distance = np.linalg.norm(pixels[:, :, :3] - np.array(key["rgb"]), axis=2)
            pixels[distance < key["tolerance"], 3] = 0
            piece = Image.fromarray(pixels)
        w, h = piece.size
        ref = ImageOps.expand(piece, 4)
        result = run(
            name,
            ref,
            spec["prompt"],
            {
                "crop": [0, 0, *ref.size],
                "grid": list(ref.size),
                "cell": min(12, round(512 / max(ref.size))),
                "denoise": 0.28,
                "mask": True,
                "style": data.get(
                    "piece_style",
                    "hand painted game sprite, warm dappled sunlight, naturalistic pixel art, isolated on plain background",
                ),
            },
        )
        result = result.crop((4, 4, w + 4, h + 4))
        if "crown" in spec and w < h and spec.get("bark", True):
            # O pé é estreito e fica em sombra sob a última fiada de galhos.
            tx, ty = spec["foot"][0] - left, spec["foot"][1] - top
            bark = ImageDraw.Draw(result)
            bark.polygon(
                [
                    (tx - 3, ty - 9),
                    (tx + 2, ty - 9),
                    (tx + 3, ty - 2),
                    (tx + 6, ty),
                    (tx - 5, ty),
                ],
                fill="#362626",
            )
            bark.line((tx - 2, ty - 7, tx - 2, ty - 1), fill="#88512b", width=2)
        result.save(folder / (name + ".png"))
        x, y = spec["foot"]
        obj = {
            "anchor": [x - left, y - top],
            "radius": spec["radius"],
            "interact": spec.get("interact"),
        }
        if "crown" in spec:
            cut = spec["crown"] - top
            obj["crown"] = cut
            result.crop((0, 0, w, cut)).save(folder / (name + "-crown.png"))
            result.crop((0, cut, w, h)).save(folder / (name + "-base.png"))
        scene["assets"][name] = obj
    layers(folder, guide, data)
    finish(folder, scene)
    from bundle import export

    pack = export(folder, data)

    env = json.loads((folder / jobs["terrain"] / "manifest.json").read_text())[
        "environment"
    ]
    af.save_json(
        folder / "manifest.json",
        {
            "kind": "scene",
            "seed": seed,
            "jobs": jobs,
            "bundle": af.digest(pack / "bundle.json"),
            "environment": env,
            "code": version(),
            "inputs": {p.name: af.digest(p) for p in work.iterdir() if p.is_file()},
            "hashes": {p.name: af.digest(p) for p in folder.iterdir() if p.is_file()},
        },
    )
    return folder


def layers(folder, guide, data):
    # As flores e tufos são decoração rasteira, sem colisão.
    rng = random.Random(45)
    meadow = Image.new("RGBA", guide.size)
    brush = ImageDraw.Draw(meadow)
    for x, y in data.get("flowers", []):
        for _ in range(18):
            u = x + rng.randrange(-10, 11)
            v = y + rng.randrange(-5, 6)
            h = rng.randint(2, 6)
            brush.line(
                (u, v, u + rng.choice([-3, -1, 2]), v - h),
                fill=rng.choice(["#3b531e", "#819427", "#adb938", "#60751f"]),
            )
        for _ in range(5):
            u = x + rng.randint(-7, 7)
            v = y + rng.randint(-6, 1)
            brush.line((u, v, u, v + 4), fill="#354e1b")
            brush.line((u - 1, v, u + 1, v), fill="#fff5cc")
            brush.point((u, v - 1), fill="#fcfff0")
            brush.point((u, v + 1), fill="#e8b942")
    meadow.save(folder / "flowers.png")
    for name in ("rim", "water"):
        layer = guide.copy()
        alpha = (
            mask(guide.size, data[name])
            if data.get(name)
            else Image.new("L", guide.size)
        )
        if name == "rim":
            if "backfill" in data:
                patch = data["backfill"]
                x, y, r, b = patch["target"]
                fill = ImageOps.mirror(guide.crop(patch["source"])).resize(
                    (r - x, b - y), af.NEAREST
                )
                blend = mask(guide.size, patch["outline"]).filter(
                    ImageFilter.GaussianBlur(6)
                )
                layer.paste(fill, (x, y), blend.crop((x, y, r, b)))
            alpha = alpha.filter(ImageFilter.GaussianBlur(5))
            if data.get("water"):
                alpha.paste(0, mask=mask(guide.size, data["water"]))
        layer.paste((0, 0, 0), mask=alpha.point(lambda v: 255 if not v else 0))
        layer.putalpha(alpha)
        layer.save(folder / (name + ".png"))
    walkable(folder, data)


def walkable(folder, data):
    """Abre o acesso em terra firme e mantém a água fora do passeio."""
    rim = Image.open(folder / "rim.png").getchannel("A")
    if data.get("shore"):
        rim.paste(0, mask=mask(rim.size, data["shore"]))
    water = Image.open(folder / "water.png").getchannel("A")
    rim.paste(255, mask=water)
    rim.point(lambda a: 255 if a < 150 else 0).save(folder / "walkable.png")


def finish(folder, scene):
    import numpy as np

    from scene_player import World, prepare_frames

    for name, spec in scene["assets"].items():
        if spec.get("interact") == "harvest":
            pixels = np.array(Image.open(folder / (name + ".png")).convert("RGBA"))
            red = pixels[:, :, 0].astype(float) > pixels[:, :, 1] * 1.25
            pixels[red, :3] = [45, 82, 39]
            empty = Image.fromarray(pixels)
            empty.save(folder / (name + "-empty.png"))
            ripe = empty.copy()
            draw = ImageDraw.Draw(ripe)
            for u, v in [(0.3, 0.4), (0.64, 0.32), (0.74, 0.65), (0.44, 0.72)]:
                x, y = round(u * ripe.width), round(v * ripe.height)
                for dx, dy in [(0, 0), (4, 1), (2, 4)]:
                    a, b = x + dx, y + dy
                    draw.ellipse(
                        (a - 2, b - 2, a + 2, b + 2), fill="#9a1c2b", outline="#501831"
                    )
                    draw.point((a, b - 1), fill="#ffbf56")
                    draw.point((a, b), fill="#ff5132")
            ripe.save(folder / (name + ".png"))
    prepare_frames(folder, scene)
    af.save_json(folder / "scene.json", scene)
    world = World(folder)
    world.frame().save(folder / "preview.png")
    cards = []
    for name in scene["assets"]:
        tile = Image.new("RGBA", (192, 168))
        im = world.image(name)
        tile.alpha_composite(im, ((192 - im.width) // 2, 160 - im.height))
        cards.append((name, tile))
    af.sheet(cards, folder / "pieces.png")


def version():
    return {
        p: af.digest(af.ROOT / p)
        for p in ("modular.py", "scene_player.py", "bundle.py")
    }


def verify_scene(folder, meta):
    work = folder / "sources"
    for name, checksum in meta["inputs"].items():
        if af.digest(work / name) != checksum:
            raise ValueError(f"Entrada alterada: {name}")
    cfg = yaml.safe_load((work / "profile.yaml").read_text())
    if version() != meta["code"] or af.versions(cfg) != meta["environment"]:
        raise ValueError("Confira a versão do gerador, o ambiente e os pesos.")
    return work / "recipe.yaml"


def rebuild(folder, meta, output):
    return build_scene(verify_scene(folder, meta), meta["seed"], output)


def remake(folder, name, seed, output="runs"):
    """Só o alvo volta ao ComfyUI. O lote novo é autossuficiente."""
    import tempfile

    folder = Path(folder).resolve()
    meta = json.loads((folder / "manifest.json").read_text())
    if meta.get("kind") != "scene" or name not in meta["jobs"]:
        raise ValueError("Selecione uma peça da rodada ou terrain.")
    recipe = verify_scene(folder, meta)
    data = yaml.safe_load(recipe.read_text())
    data.setdefault("seeds", {})[name] = seed
    for key in ("guide", "profile"):
        data[key] = str(recipe.parent / data[key])
    reuse = {k: folder / v for k, v in meta["jobs"].items() if k != name}
    with tempfile.TemporaryDirectory() as tmp:
        updated = Path(tmp) / "recipe.yaml"
        updated.write_text(yaml.safe_dump(data, sort_keys=False))
        return build_scene(updated, meta["seed"], output, reuse=reuse)
