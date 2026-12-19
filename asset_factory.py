"""Geração local de variações com grade explícita."""

import argparse
import hashlib
import json
import subprocess
import time
from pathlib import Path
from uuid import uuid4

import cv2
import numpy as np
import requests
import yaml
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "runtime/ComfyUI"
URL = "http://127.0.0.1:8188"
NEAREST = Image.Resampling.NEAREST


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def prepare(ref, cfg):
    if "crop" in cfg:
        ref = ref.crop(cfg["crop"])
    w, h = cfg["grid"]
    cell = cfg["cell"]
    if min(w, h, cell, cfg["scale"]) < 1 or max(w, h) * cell > 1536:
        raise ValueError("Confira a grade, a escala e a célula do perfil.")
    native = ImageOps.pad(ref.convert("RGBA"), (w, h), method=NEAREST)
    size = (w * cell, h * cell)
    canvas = Image.new("RGB", tuple((n + 7) // 8 * 8 for n in size), "#dededb")
    large = native.resize(size, NEAREST)
    canvas.paste(large, mask=large.getchannel("A"))
    return native, canvas


def snap(raw, native, cfg):
    """Descarta o preenchimento do VAE e escolhe a mediana do centro de cada bloco."""
    w, h = native.size
    c = cfg["cell"]
    blocks = np.asarray(raw.convert("RGB"))[: h * c, : w * c].reshape(h, c, w, c, 3)
    inner = slice(c // 4, c - c // 4)
    rgb = np.median(blocks[:, inner, :, inner], axis=(1, 3)).astype(np.uint8)
    ref = np.asarray(native)
    visible = ref[:, :, 3] >= 128
    if cfg["palette"] == "reference":
        colors = np.unique(ref[visible, :3], axis=0)
        if not len(colors):
            raise ValueError("Escolha uma referência com pixels visíveis.")
        if len(colors) > 256:
            colors = colors[np.linspace(0, len(colors) - 1, 256, dtype=int)]
        lab = cv2.cvtColor(rgb.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
        palette = cv2.cvtColor(
            colors[None].astype(np.float32) / 255, cv2.COLOR_RGB2LAB
        )[0]
        for row, values in zip(rgb, lab):
            distance = ((values[:, None] - palette) ** 2).sum(axis=2)
            row[:] = colors[distance.argmin(axis=1)]
    elif cfg["palette"] != "none":
        raise ValueError("Use palette reference ou none.")
    result = Image.fromarray(rgb)
    if cfg["mask"]:
        result.putalpha(Image.fromarray(visible.astype(np.uint8) * 255))
    return result


def sheet(items, path):
    cols = min(len(items), 4)
    w, h = items[0][1].size
    dx, dy = max(w + 32, 180), h + 64
    board = Image.new(
        "RGB", (dx * cols, dy * ((len(items) + cols - 1) // cols)), "#19242d"
    )
    draw = ImageDraw.Draw(board)
    for i, (label, image) in enumerate(items):
        x, y = i % cols * dx, i // cols * dy
        draw.rounded_rectangle((x + 6, y + 6, x + dx - 7, y + h + 25), 8, "#c7d0cc")
        tile = image.convert("RGBA")
        board.paste(tile, (x + (dx - w) // 2, y + 16), tile.getchannel("A"))
        draw.text(
            (x + 14, y + h + 35),
            label,
            font=ImageFont.truetype("DejaVuSans.ttf", 16),
            fill="#ffffff",
        )
    board.save(path)


def render(template, params):
    return {
        key: {
            **node,
            "inputs": {
                k: params[v[1:]] if isinstance(v, str) and v.startswith("$") else v
                for k, v in node["inputs"].items()
            },
        }
        for key, node in template.items()
    }


def request(method, route, **kwargs):
    response = requests.request(method, URL + route, timeout=60, **kwargs)
    if not response.ok:
        raise RuntimeError(f"{route} ({response.status_code}) {response.text[:1000]}")
    return response


def infer(graph, output):
    job = request("POST", "/prompt", json={"prompt": graph}).json()["prompt_id"]
    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        history = request("GET", "/history/" + job).json().get(job)
        if history:
            if not history["status"]["completed"]:
                raise RuntimeError(str(history["status"]["messages"])[-1500:])
            image = history["outputs"]["9"]["images"][0]
            output.write_bytes(request("GET", "/view", params=image).content)
            return job
        time.sleep(0.5)
    raise TimeoutError(f"Confira o trabalho {job} no ComfyUI antes de repetir.")


def versions(cfg):
    stats = request("GET", "/system_stats").json()
    return {
        "comfyui": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=BACKEND, text=True
        ).strip(),
        "system": {
            k: v
            for k, v in stats["system"].items()
            if k not in ("ram_free", "ram_total")
        },
        "device": stats["devices"][0]["name"],
        "sha256": {
            key: digest(BACKEND / "models" / folder / cfg[key])
            for key, folder in [("checkpoint", "checkpoints"), ("lora", "loras")]
        }
        | {
            f"control-{name}": digest(BACKEND / "models/controlnet" / spec["model"])
            for name, spec in cfg.get("controls", {}).items()
        },
        "factory": digest(Path(__file__)),
        "dependencies": digest(ROOT / "uv.lock"),
        "backend_lock": digest(ROOT / "backend.lock"),
    }


def generate(
    profile, prompt, seed=42, count=3, reference=None, output="runs", expected=None
):
    """Executa um candidato por vez e devolve a pasta da rodada."""
    if not 1 <= count <= 64 or not 0 <= seed <= 2**64 - count:
        raise ValueError("Use 1 a 64 candidatos e seeds de 64 bits sem sinal.")
    profile = Path(profile).resolve()
    cfg = yaml.safe_load(profile.read_text())
    source = Path(reference) if reference else profile.parent / cfg["reference"]
    workflow = profile.parent / cfg["workflow"]
    template = json.loads(workflow.read_text())
    native, canvas = prepare(Image.open(source), cfg)
    env = versions(cfg)
    if expected and expected != env:
        raise ValueError("Ambiente ou pesos diferentes da rodada gravada.")
    folder = Path(output) / (time.strftime("%Y%m%d-%H%M%S-") + uuid4().hex[:8])
    folder.mkdir(parents=True)
    ref = folder / "reference.png"
    Image.open(source).convert("RGBA").save(ref)
    (folder / "workflow.json").write_bytes(workflow.read_bytes())
    frozen = dict(cfg, reference="reference.png", workflow="workflow.json")
    (folder / "profile.yaml").write_text(yaml.safe_dump(frozen, allow_unicode=True))
    canvas.save(folder / "input.png")
    # Mapas de controle (profundidade, contorno): vão no tamanho exato da tela que o ComfyUI recebe.
    controls = {}
    for name, spec in cfg.get("controls", {}).items():
        if name not in ("depth", "lineart"):
            raise ValueError("Use os controles depth e lineart.")
        target = folder / f"control-{name}.png"
        Image.open(profile.parent / spec["image"]).convert("RGB").resize(
            canvas.size, NEAREST
        ).save(target)
        controls[name] = dict(spec, image=target.name)
    if controls:
        frozen["controls"] = controls
        (folder / "profile.yaml").write_text(yaml.safe_dump(frozen, allow_unicode=True))
    meta = {
        "prompt": prompt,
        "seed": seed,
        "count": count,
        "environment": env,
        "candidates": [],
        "source": source.name,
        "hashes": {
            name: digest(folder / name)
            for name in ("reference.png", "profile.yaml", "input.png", "workflow.json")
            + tuple(f"control-{n}.png" for n in controls)
        },
    }
    save_json(folder / "manifest.json", meta)
    upload = request(
        "POST",
        "/upload/image",
        data={"overwrite": "true"},
        files={
            "image": (
                "af-" + meta["hashes"]["input.png"] + ".png",
                (folder / "input.png").read_bytes(),
                "image/png",
            )
        },
    ).json()
    params = {}
    for name, spec in controls.items():
        sent = request(
            "POST",
            "/upload/image",
            data={"overwrite": "true"},
            files={
                "image": (
                    "af-" + meta["hashes"][f"control-{name}.png"] + ".png",
                    (folder / f"control-{name}.png").read_bytes(),
                    "image/png",
                )
            },
        ).json()
        params |= {
            f"{name}_image": sent["name"],
            f"{name}_model": spec["model"],
            f"{name}_strength": spec["strength"],
            f"{name}_end": spec["end"],
        }
    size = tuple(v * cfg["scale"] for v in native.size)
    items = [("Referência", native.resize(size, NEAREST))]
    for n in range(seed, seed + count):
        target = folder / str(n)
        target.mkdir()
        graph = render(
            template,
            dict(
                cfg,
                **params,
                seed=n,
                image=upload["name"],
                positive=cfg["style"] + ", " + prompt,
            ),
        )
        save_json(target / "prompt.json", graph)
        raw = target / "original.png"
        job = infer(graph, raw)
        with Image.open(raw) as image:
            if image.size != canvas.size:
                raise ValueError("O ComfyUI devolveu dimensões inesperadas.")
            pixel = snap(image, native, cfg)
        pixel.save(target / "native.png")
        enlarged = pixel.resize(size, NEAREST)
        enlarged.save(target / "export.png")
        items.append((f"Seed {n}", enlarged))
        meta["candidates"].append(
            {
                "seed": n,
                "job": job,
                "hashes": {p.name: digest(p) for p in sorted(target.iterdir())},
            }
        )
        save_json(folder / "manifest.json", meta)
        sheet(items, folder / "sheet.png")
    return folder


def replay(folder, output="runs"):
    folder = Path(folder)
    meta = json.loads((folder / "manifest.json").read_text())
    if meta.get("kind") == "scene":
        from modular import rebuild

        return rebuild(folder, meta, output)
    for name, checksum in meta["hashes"].items():
        if digest(folder / name) != checksum:
            raise ValueError(f"Arquivo alterado desde a geração: {name}")
    if meta.get("kind") == "actor":
        from actors import build_actor

        return build_actor(folder / "actor.yaml", output)
    return generate(
        folder / "profile.yaml",
        meta["prompt"],
        meta["seed"],
        meta["count"],
        output=output,
        expected=meta["environment"],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    gen = sub.add_parser("generate")
    gen.add_argument("--profile", required=True)
    gen.add_argument("--prompt", required=True)
    gen.add_argument("--reference")
    gen.add_argument("--seed", type=int, default=42)
    gen.add_argument("--count", type=int, default=3)
    sub.add_parser("replay").add_argument("folder")
    redo = sub.add_parser(
        "remake", help="Gera só uma peça e preserva o restante em uma nova rodada."
    )
    redo.add_argument("folder")
    redo.add_argument("name")
    redo.add_argument("--seed", type=int, required=True)
    build = sub.add_parser("build-scene", help="Gera o terreno, as peças e a prévia.")
    build.add_argument("--profile", required=True)
    build.add_argument("--seed", type=int, default=722)
    sub.add_parser("play", help="Explora uma pasta pronta.").add_argument("folder")
    record = sub.add_parser("record", help="Grava o percurso sem abrir uma janela.")
    record.add_argument("folder")
    record.add_argument("movie")
    parser.add_argument("--output", default="runs")
    args = vars(parser.parse_args())
    command = args.pop("command")
    try:
        if command == "remake":
            from modular import remake

            print(remake(**args))
            return
        if command == "play":
            from scene_player import play

            return play(args["folder"])
        if command == "record":
            from scene_player import World, demo

            return demo(World(args["folder"]), args["movie"])
        if command == "build-scene":
            from modular import build_scene

            print(
                build_scene(
                    ROOT / "scenes" / (args["profile"] + ".yaml"),
                    args["seed"],
                    args["output"],
                )
            )
            return
        action = generate if command == "generate" else replay
        print(action(**args))
    except (OSError, RuntimeError, ValueError, KeyError, yaml.YAMLError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
