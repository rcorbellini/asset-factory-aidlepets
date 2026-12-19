"""Etapa 3 da pipeline de cenários: pintar a estrutura do Blender no estilo da Praia e do Bosque.

O SD 1.5 com a LoRA de pixel art parte do bloco de cor do layout e é guiado por dois ControlNets nativos do
ComfyUI: a profundidade segura os volumes e o contorno segura a silhueta de cada objeto. Assim a composição e as
máscaras da etapa 1 continuam valendo para a pintura, e a receita do cenário não precisa ser refeita.
"""

import argparse
import json
import shutil
from pathlib import Path

import yaml
from PIL import Image

from scene_draft import FAMILY_STYLE, NEGATIVE, split_brief

ROOT = Path(__file__).resolve().parent
DEPTH = "control_v11f1p_sd15_depth_fp16.safetensors"
LINEART = "control_v11p_sd15_lineart_fp16.safetensors"
# Quanto a pintura se afasta do bloco de cor do Blender (denoise). Com 0.9, o Pico de neve da issue #21 perdeu o verde
# dos pinheiros e o riacho numa das seeds: tudo virou pedra cinza. O padrão agora guarda as cores da estrutura.
CHANGE = {"pouco": 0.5, "medio": 0.65, "muito": 0.85}
# Vistos de cima, os cones do Blender viram círculos no contorno, e o modelo lê círculo cinza como pedra. Cada tipo
# presente no layout entra no prompt com o que ele é visto de cima.
KIND_WORDS = {
    "pine": "dark green pine tree crowns seen from above",
    "bush": "round green shrubs",
    "rock": "grey boulders",
    "crystal": "glowing ice crystals",
    "cliff": "rocky cliff ledges",
}


def settings(name, brief, change=CHANGE["medio"], kinds=()):
    """O perfil da pintura. Os números são o ponto de partida e ficam no YAML para ajustar sem mexer no código."""
    positive, negative = split_brief(brief)
    words = [KIND_WORDS[k] for k in dict.fromkeys(kinds) if k in KIND_WORDS]
    positive = ", ".join(filter(None, [positive, *words]))
    if not 0.3 <= change <= 0.95:
        raise ValueError("Use o quanto repintar entre 0.3 e 0.95.")
    profile = {
        "reference": f"../art/{name}/estrutura.png",
        "crop": [0, 0, 752, 1200],
        "workflow": str(ROOT / "workflows/controlnet-v1.json"),
        "checkpoint": "v1-5-pruned-emaonly-fp16.safetensors",
        "lora": "sedatal-kohya.safetensors",
        "strength": 0.55,
        "style": FAMILY_STYLE,
        "negative": ", ".join(filter(None, [NEGATIVE, negative])),
        "steps": 30,
        "cfg": 6.5,
        # O bloco de cor do Blender dá as cores de cada objeto; a difusão refaz o acabamento, presa pelos controles.
        "denoise": change,
        "grid": [376, 600],
        "cell": 2,
        "scale": 1,
        "mask": False,
        "palette": "none",
        "controls": {
            "depth": {
                "image": "../controle/depth.png",
                "model": DEPTH,
                "strength": 0.8,
                "end": 0.85,
            },
            "lineart": {
                "image": "../controle/lineart.png",
                "model": LINEART,
                # Mais fraco e mais curto que a profundidade: o contorno só segura a silhueta no começo.
                "strength": 0.45,
                "end": 0.5,
            },
        },
    }
    return profile, positive


def paint_layout(
    folder, brief=None, seed=813, count=3, generate=None, change=CHANGE["medio"]
):
    """Gera os candidatos de pintura de uma pasta de layout. Precisa do ComfyUI no ar."""
    import asset_factory as af

    generate = generate or af.generate
    folder = Path(folder)
    plan = json.loads((folder / "controle/plan.json").read_text())
    name = plan["name"]
    brief = brief or plan.get("brief") or f"{plan['ground']} landscape"
    kinds = sorted({o["kind"] for o in plan["objects"]})
    profile, positive = settings(name, brief, change, kinds)
    if plan["stream"]:
        positive += ", winding blue stream"
    path = folder / "profiles" / f"{name}-pintura.yaml"
    path.write_text(yaml.safe_dump(profile, sort_keys=False, allow_unicode=True))
    run = Path(generate(path, positive, seed, count, output=folder / "pinturas"))
    if (run / "sheet.png").exists():
        shutil.copy(run / "sheet.png", folder / f"{name}-pinturas.png")
    return run


def use_painting(folder, run, seed):
    """Escolhe uma pintura: ela vira a guia e a referência do perfil do cenário. A receita continua a mesma."""
    folder, run = Path(folder), Path(run)
    name = json.loads((folder / "controle/plan.json").read_text())["name"]
    candidate = run / str(seed)
    if not (candidate / "native.png").exists():
        raise ValueError(f"Não achei a pintura da seed {seed} em {run.name}.")
    art = folder / "art" / name
    Image.open(candidate / "original.png").convert("RGB").save(art / "pintura.png")
    Image.open(candidate / "native.png").convert("RGB").save(art / "guia.png")
    path = folder / "profiles" / f"{name}.yaml"
    profile = yaml.safe_load(path.read_text())
    painted = yaml.safe_load((folder / "profiles" / f"{name}-pintura.yaml").read_text())
    profile.update(
        reference=f"../art/{name}/pintura.png",
        style=painted["style"],
        negative=painted["negative"],
    )
    path.write_text(yaml.safe_dump(profile, sort_keys=False, allow_unicode=True))
    scene_path = folder / "scenes" / f"{name}.yaml"
    scene = yaml.safe_load(scene_path.read_text())
    scene["piece_style"] = (
        "hand painted game sprite, isolated on plain background, " + painted["style"]
    )
    scene_path.write_text(yaml.safe_dump(scene, sort_keys=False, allow_unicode=True))
    return art / "guia.png"


def build(folder, seed=813, output="runs"):
    """Monta o pacote do cenário a partir da pintura escolhida, com a receita das máscaras."""
    from modular import build_scene

    folder = Path(folder)
    name = json.loads((folder / "controle/plan.json").read_text())["name"]
    shutil.copytree(ROOT / "workflows", folder / "workflows", dirs_exist_ok=True)
    try:
        return build_scene(folder / "scenes" / f"{name}.yaml", seed, output)
    finally:
        shutil.rmtree(folder / "workflows", ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="a pasta runs/layout-ID da etapa 1")
    parser.add_argument(
        "--brief", help="a descrição do lugar; sem ela vale o campo brief do layout"
    )
    parser.add_argument("--seed", type=int, default=813)
    parser.add_argument("--count", type=int, default=3)
    parser.add_argument(
        "--change",
        type=float,
        default=CHANGE["medio"],
        help="quanto a pintura se afasta das cores da estrutura (denoise, de 0.3 a 0.95)",
    )
    parser.add_argument(
        "--use",
        type=int,
        metavar="SEED",
        help="escolhe a pintura dessa seed na última rodada",
    )
    parser.add_argument(
        "--build", action="store_true", help="depois de --use, monta o pacote bundle"
    )
    args = parser.parse_args()
    if args.use is None:
        print(
            paint_layout(
                args.folder, args.brief, args.seed, args.count, change=args.change
            )
        )
        return
    runs = sorted((args.folder / "pinturas").iterdir())
    if not runs:
        raise SystemExit("Rode a pintura antes de escolher.")
    print(use_painting(args.folder, runs[-1], args.use))
    if args.build:
        print(build(args.folder, args.use))
