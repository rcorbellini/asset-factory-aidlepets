"""Da imagem de referência ao kit do personagem no formato que o CardLine carrega.

O modo simples anima a silhueta. A prancha de bolota separa as peças, as expressões e os contatos.
"""

import argparse
import colorsys
import json
import re
import time
from pathlib import Path
from uuid import uuid4

import numpy as np
from PIL import Image, ImageDraw, ImageOps

import cardline_spec as spec
from asset_factory import digest

NEAREST = Image.Resampling.NEAREST
MAX_COLORS = 32
SLUG = re.compile(r"[a-z][a-z0-9-]{1,39}")

# Movimento de corpo inteiro por quadro: (dx, dy, encolhe em px, efeito). Pixels nativos inteiros.
# O golpe junta força antes do quadro 6, estica nele e volta devagar (docs/bichinho-arte.md, "Animação").
M = None
MOTION = {
    "idle": [(0, 0, 0, M)] * 3 + [(0, 0, 1, M)] * 3 + [(0, 0, 0, M)] * 2,
    "walk": [
        (0, 0, 0, M),
        (1, -1, 0, M),
        (1, 0, 0, M),
        (0, -1, 0, M),
        (0, 0, 0, M),
        (-1, -1, 0, M),
        (-1, 0, 0, M),
        (0, -1, 0, M),
    ],
    "run": [
        (1, 0, 1, M),
        (2, -2, 0, M),
        (2, -1, 0, M),
        (1, 0, 1, M),
        (1, 0, 1, M),
        (2, -2, 0, M),
        (2, -1, 0, M),
        (1, 0, 1, M),
    ],
    "attack": [
        (0, 0, 0, M),
        (-1, 0, 0, M),
        (-2, 0, 1, M),
        (-3, 0, 1, M),
        (-3, 0, 1, M),
        (-1, 0, 0, M),
        (4, 0, 0, M),
        (3, 0, 0, M),
        (2, 0, 0, M),
        (1, 0, 0, M),
        (0, 0, 0, M),
        (0, 0, 0, M),
    ],
    "critical": [
        (0, 0, 0, M),
        (-1, 0, 1, M),
        (-2, 0, 2, M),
        (-2, 0, 3, M),
        (-1, -3, 0, M),
        (1, -5, 0, M),
        (4, 0, 2, "flash"),
        (4, 0, 1, M),
        (3, 0, 0, M),
        (2, 0, 0, M),
        (1, 0, 0, M),
        (0, 0, 0, M),
    ],
    "power": [
        (0, 0, 0, M),
        (0, 0, 1, M),
        (0, 0, 1, "glow"),
        (-1, 0, 2, "glow"),
        (-1, 0, 2, "glow"),
        (-1, 0, 1, "glow"),
        (2, 0, 0, "glow"),
        (2, 0, 0, M),
        (1, 0, 0, M),
        (1, 0, 0, M),
        (0, 0, 0, M),
        (0, 0, 0, M),
    ],
    "hurt": [
        (-2, 0, 0, "flash"),
        (-2, 0, 1, M),
        (-1, 0, 0, M),
        (-1, 0, 0, M),
        (0, 0, 0, M),
    ],
    "dodge": [
        (0, 0, 1, M),
        (-2, -1, 0, M),
        (-4, -2, 0, M),
        (-5, -1, 0, M),
        (-5, 0, 1, M),
        (-3, 0, 0, M),
        (-1, 0, 0, M),
        (0, 0, 0, M),
    ],
    "eat": [(0, 0, 0, M), (0, 0, 1, M), (0, 0, 2, M), (0, 0, 1, M)] * 2,
    "sleep": [
        (0, 0, "lie", "dim"),
        (0, 0, "lie", "dim"),
        (0, 0, "lie+", "dim"),
        (0, 0, "lie+", "dim"),
        (0, 0, "lie", "dim"),
        (0, 0, "lie", "dim"),
    ],
    "blink": [(0, 0, 0, M), (0, 0, 1, M), (0, 0, 1, M), (0, 0, 0, M)],
    "victory": [
        (0, 0, 1, M),
        (0, -3, 0, M),
        (0, -5, 0, "glow"),
        (0, -3, 0, M),
        (0, 0, 1, M),
        (0, -2, 0, M),
        (0, -4, 0, "glow"),
        (0, -2, 0, M),
        (0, 0, 1, M),
        (0, 0, 0, M),
    ],
    "defeat": [
        (0, 0, 0, M),
        (-1, 0, 1, M),
        (-2, 0, 3, "dim"),
        (-2, 0, "lie", "dim"),
        (-3, 0, "lie+", "dim"),
        (-3, 0, "flat", "dim"),
        (-3, 0, "flat", "dim"),
        (-3, 0, "flat", "dim"),
    ],
    "guard": [
        (-1, 0, 1, M),
        (-1, 0, 2, M),
        (-1, 0, 2, M),
        (-1, 0, 2, M),
        (-1, 0, 1, M),
        (-1, 0, 2, M),
    ],
    "watch": [
        (0, 0, 0, M),
        (1, 0, 0, M),
        (1, -1, 0, M),
        (0, 0, 0, M),
        (-1, 0, 0, M),
        (-1, -1, 0, M),
    ],
    "happy": [
        (0, 0, 1, M),
        (0, -2, 0, M),
        (0, -3, 0, M),
        (0, -2, 0, M),
        (0, 0, 1, M),
        (0, -1, 0, M),
        (0, -2, 0, M),
        (0, 0, 0, M),
    ],
    "angry": [
        (1, 0, 1, "red"),
        (-1, 0, 1, "red"),
        (1, 0, 1, "red"),
        (-1, 0, 1, "red"),
        (0, 0, 0, M),
        (0, 0, 0, M),
    ],
    "sad": [
        (0, 0, 1, "dim"),
        (0, 0, 2, "dim"),
        (0, 0, 2, "dim"),
        (0, 0, 2, "dim"),
        (0, 0, 1, "dim"),
        (0, 0, 1, "dim"),
    ],
}


def isolate(image, crop=None):
    """Recorta o personagem: usa o alfa do PNG ou tira o fundo liso ligado à borda."""
    from issue_ops import cutout

    image = ImageOps.exif_transpose(image).convert("RGBA")
    if crop:
        left, top, right, bottom = crop
        if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
            raise ValueError(
                "Confira o recorte: esquerda, topo, direita e base dentro da imagem."
            )
        image = image.crop(crop)
    if image.getchannel("A").getextrema()[0] >= 128:
        piece = cutout(image)
        if piece is None:
            raise ValueError(
                "Use um PNG transparente ou recorte um trecho com fundo liso em volta do personagem."
            )
        image = piece
    alpha = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    image.putalpha(alpha)
    # Só a maior mancha: sobras de texto e de outros desenhos do recorte ficam de fora.
    import cv2

    count, ids, stats, _ = cv2.connectedComponentsWithStats(
        np.asarray(alpha) // 255, connectivity=8
    )
    if count < 2:
        raise ValueError("Não achei o personagem no recorte.")
    keep = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    mask = Image.fromarray(((ids == keep) * 255).astype(np.uint8))
    image.putalpha(mask)
    return image.crop(mask.getbbox())


def reduce(image, height, width=spec.NATIVE - 4):
    """Leva o recorte ao pixel nativo: cada pixel final é a cor mais comum do seu bloco, na paleta da referência."""
    scale = min(height / image.height, width / image.width)
    w, h = max(1, round(image.width * scale)), max(1, round(image.height * scale))
    opaque = np.asarray(image.getchannel("A")) > 0
    # A paleta sai só dos pixels do personagem, sem o fundo, e cada pixel vai para a cor mais próxima, sem pontilhado.
    pixels = np.asarray(image.convert("RGB"))[opaque]
    palette = Image.fromarray(pixels[None]).quantize(
        MAX_COLORS, method=Image.Quantize.MEDIANCUT, kmeans=3
    )
    paletted = image.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE)
    index = np.asarray(paletted).astype(np.int64)
    colors = np.array(paletted.getpalette()[: 3 * MAX_COLORS]).reshape(-1, 3)
    ys = np.minimum(np.arange(image.height) * h // image.height, h - 1)
    xs = np.minimum(np.arange(image.width) * w // image.width, w - 1)
    cell = ys[:, None] * w + xs[None, :]
    filled = np.bincount(cell[opaque], minlength=w * h)
    total = np.bincount(cell.ravel(), minlength=w * h)
    votes = np.bincount(
        cell[opaque] * MAX_COLORS + index[opaque], minlength=w * h * MAX_COLORS
    )
    best = votes.reshape(w * h, MAX_COLORS).argmax(axis=1)
    rgba = np.zeros((h * w, 4), np.uint8)
    rgba[:, :3] = colors[best]
    rgba[:, 3] = np.where(filled * 2 >= total, 255, 0)
    return Image.fromarray(rgba.reshape(h, w, 4), "RGBA")


def _effect(img, kind):
    if not kind:
        return img
    a = np.asarray(img).astype(np.float32)
    rgb = a[..., :3]
    if kind == "flash":
        rgb[:] = rgb * 0.25 + 255 * 0.75
    elif kind == "glow":
        rgb[:] = rgb * 0.7 + np.array([255, 233, 160]) * 0.3
    elif kind == "dim":
        rgb[:] = rgb * 0.78 + np.array([40, 40, 90]) * 0.22
    elif kind == "red":
        rgb[:] = rgb * 0.75 + np.array([230, 60, 40]) * 0.25
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def pose(sprite, dx, dy, squash, effect):
    """Um quadro nativo de 48 px com o pé na linha do chão."""
    w, h = sprite.size
    if squash in ("lie", "lie+", "flat"):
        factor = {"lie": 0.72, "lie+": 0.68, "flat": 0.5}[squash]
        sprite = sprite.resize(
            (
                min(w + (2 if squash != "lie" else 1), spec.NATIVE - 4),
                max(1, round(h * factor)),
            ),
            NEAREST,
        )
    elif squash:
        sprite = sprite.resize((w, max(1, h - squash)), NEAREST)
    frame = Image.new("RGBA", (spec.NATIVE, spec.NATIVE))
    # O passo encolhe quando o corpo é largo: nenhum quadro encosta na beira.
    x = min(
        max((spec.NATIVE - sprite.width) // 2 + dx, 1), spec.NATIVE - 1 - sprite.width
    )
    y = max(spec.FOOT_ROW + 1 - sprite.height + dy, 1)
    frame.alpha_composite(_effect(sprite, effect), (x, y))
    return frame


def anchors(frame):
    """As âncoras do quadro, em pixels do atlas, tiradas da caixa do corpo."""
    left, top, right, bottom = frame.getchannel("A").getbbox()
    w, h = right - left, bottom - top

    def at(fx, fy):
        return [
            int(spec.SCALE * (left + fx * w)),
            int(spec.SCALE * (top + fy * h) + spec.SHIFT),
        ]

    head, hand = at(0.55, 0.25), at(1.0, 0.62)
    return {
        "head": head,
        "crest": at(0.5, 0.0),
        "eyes": at(0.6, 0.3),
        "torso": at(0.5, 0.6),
        "back": at(0.15, 0.4),
        "neck": at(0.55, 0.42),
        "belly": at(0.5, 0.72),
        "core": at(0.5, 0.66),
        "root": at(0.5, 0.75),
        "shoulderLeft": at(0.2, 0.42),
        "shoulderRight": at(0.8, 0.42),
        "handLeft": at(0.0, 0.62),
        "handRight": hand,
        "footLeft": at(0.3, 1.0),
        "footRight": at(0.7, 1.0),
        "projectile": hand,
        "card": at(0.05, -0.15),
        "hat": at(0.55, 0.0),
    }


def atlas(frames):
    rows = (len(frames) - 1) // spec.COLUMNS + 1
    sheet = Image.new("RGBA", (spec.COLUMNS * spec.FRAME, rows * spec.FRAME))
    for i, frame in enumerate(frames):
        big = frame.resize((spec.FRAME, spec.FRAME), NEAREST)
        # O quadro sobe 3 px para o pé cair na linha 365 da página; a linha nativa 0 fica vazia.
        cell = Image.new("RGBA", (spec.FRAME, spec.FRAME))
        cell.paste(big.crop((0, -spec.SHIFT, spec.FRAME, spec.FRAME)), (0, 0))
        sheet.paste(
            cell, (i % spec.COLUMNS * spec.FRAME, i // spec.COLUMNS * spec.FRAME)
        )
    return sheet


def skin_colors(sprite):
    """A rampa do corpo para a tinta e o brilhante: as cores do tom dominante, em cinco degraus de luz."""
    a = np.asarray(sprite)
    pixels = a[a[..., 3] > 0][:, :3]
    colors, counts = np.unique(pixels, axis=0, return_counts=True)
    hls = np.array([colorsys.rgb_to_hls(*(c / 255)) for c in colors])
    vivid = hls[:, 2] > 0.15
    if not vivid.any():
        return []
    hues = np.round(hls[vivid, 0] * 12) % 12
    main = np.bincount(hues.astype(int), weights=counts[vivid], minlength=12).argmax()
    near = vivid.copy()
    near[vivid] = np.minimum(np.abs(hues - main), 12 - np.abs(hues - main)) <= 1
    chosen = colors[near][np.argsort(hls[near, 1])]
    groups = np.array_split(chosen, min(5, len(chosen)))
    return [["#{:02x}{:02x}{:02x}".format(*c) for c in g] for g in groups if len(g)]


def build_character(
    reference,
    name,
    stage="adulto",
    body="golem",
    element="brasa",
    crop=None,
    output="runs",
    *,
    rig=None,
):
    if not SLUG.fullmatch(name):
        raise ValueError(
            "Use um nome de espécie com letras minúsculas, números e hífen (ex.: golem-de-brasa)."
        )
    if (
        stage not in spec.STAGES
        or body not in spec.BODIES
        or element not in spec.ELEMENTS
    ):
        raise ValueError("Confira a fase, o corpo e o elemento.")
    folder_name, height = spec.STAGES[stage]
    batch = None
    if rig is not None:
        from round_rig import compile_rig, split

        if rig == "brotinho":
            if (body, element, stage) != ("bolota", "folha", "adulto"):
                raise ValueError("Escolha Bolota adulta de Folha para o Brotinho.")
        elif rig == "breu":
            if (body, element, stage) != ("golem", "sombra", "adulto"):
                raise ValueError("Escolha Golem adulto de Sombra para o Breu.")
        elif (
            rig not in ("bolota", "mino")
            or body != "bolota"
            or stage not in ("veterano", "adulto")
            or (rig == "bolota" and crop)
            or (rig == "mino" and element != "rocha")
        ):
            raise ValueError("Use a prancha de bolota adulta ou veterana sem recorte.")
        if rig in ("mino", "breu", "brotinho"):
            from round_rig import repaint

            original = isolate(reference, crop)
            source, batch, seed = repaint(original, output, rig)
        else:
            source = reference.convert("RGBA")
        parts = split(source, rig)
        sprite = parts["body"]
    else:
        source = isolate(reference, crop)
        sprite = reduce(source, height)
    folder = Path(output) / (time.strftime("%Y%m%d-%H%M%S-") + uuid4().hex[:8])
    kit = folder / "cardline/web/pets" / name / folder_name
    native = folder / "cardline" / f"pet{name.replace('-', '')}_art"
    kit.mkdir(parents=True)
    native.mkdir(parents=True)
    source.save(folder / "recorte.png")
    if rig:
        clips, animations, layers = compile_rig(parts, folder, kit, rig)
        clips["idle"][0].save(native / f"{stage}.png")
    else:
        clips = {}
        for clip, steps in MOTION.items():
            count = spec.CLIPS[clip][0]
            if len(steps) != count:
                raise AssertionError(
                    f"O movimento de {clip} precisa de {count} quadros."
                )
            clips[clip] = [pose(sprite, *step) for step in steps]
        still = clips["idle"][0]
        still.save(native / f"{stage}.png")
        animations = {}
        for clip, frames in clips.items():
            count, ms, loop = spec.CLIPS[clip]
            seq = {"frames": list(range(count)), "frameDurationMs": ms, "loop": loop}
            if clip in spec.STRIKES:
                seq["releaseFrame"] = spec.RELEASE
            if clip != "attack":
                atlas(frames).save(kit / f"pose-{clip}.png")
                seq["frameData"] = [{"anchors": anchors(f)} for f in frames]
                seq["overrides"] = {"base": {"src": f"pose-{clip}.png"}}
            animations[clip] = seq
        atlas(clips["attack"]).save(kit / "body.png")
    manifest = {
        "version": 1,
        "species": name,
        "stage": {"child": "child", "young": "young"}.get(folder_name, "adult"),
        "frameSize": spec.FRAME,
        "atlasColumns": spec.COLUMNS,
        "frameCount": 12,
        "frameDurationMs": 95,
        "showEquipment": False,
        "portraitPad": 32,
        "origin": list(spec.ORIGIN),
        "animations": animations,
        "layers": layers
        if rig
        else [
            {
                "id": "base",
                "src": "body.png",
                "x": 0,
                "y": 0,
                "z": 40,
                "op": "RECOLOR",
                "region": "skin",
                "atlas": True,
            }
        ],
        "skinColors": skin_colors(sprite),
        "frames": animations["attack"]["frameData"]
        if rig
        else [{"anchors": anchors(f)} for f in clips["attack"]],
        "sceneScale": 1,
        "factory": {
            "body": body,
            "element": element,
            "stage": stage,
            "pass": rig or "corpo-inteiro",
            **({"element2": "brasa"} if rig == "breu" else {}),
        },
    }
    from affinities import PRIMARY, ages, install

    install(kit, manifest, rig)
    if rig in PRIMARY:
        ages(kit, manifest)
    (kit / "manifest.json").write_text(
        json.dumps(manifest, indent=1, ensure_ascii=False) + "\n"
    )
    problems = spec.check_kit(kit)
    if not rig:
        preview(clips, folder)
    report(
        folder,
        name,
        stage,
        body,
        element,
        sprite,
        kit.relative_to(folder),
        native.relative_to(folder),
        problems,
        rig,
    )
    meta = {
        "rig": rig,
        "clips": list(animations),
        "kind": "character",
        "version": 1,
        "species": name,
        "stage": stage,
        "body": body,
        "element": element,
        "crop": list(crop) if crop else None,
        "colors": len(
            np.unique(np.asarray(sprite)[np.asarray(sprite)[..., 3] > 0], axis=0)
        ),
        "problems": problems,
    }
    if batch:
        original.save(folder / "referencia.png")
        model = json.loads((batch / "manifest.json").read_text())["environment"]
        meta["repaint"] = {
            "seed": seed,
            "model": model["sha256"],
            "comfyui": model["comfyui"],
            "profile": digest(Path(__file__).parent / f"profiles/{rig}.yaml"),
            "master": digest(Path(__file__).parent / f"art/{rig}/partes.png"),
        }
        (folder / "workflow.json").write_bytes((batch / "workflow.json").read_bytes())
        (folder / "profile.yaml").write_bytes((batch / "profile.yaml").read_bytes())
    meta["hashes"] = {
        str(p.relative_to(folder)): digest(p)
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }
    (folder / "manifest.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False) + "\n"
    )
    if problems:
        raise RuntimeError("O kit não passou na conferência: " + " ".join(problems))
    return folder


def preview(clips, folder, zoom=4):
    """sheet.png com uma linha por clipe e preview.gif com todos em sequência, no fundo de areia da fábrica."""
    size = spec.NATIVE * zoom
    label = 110
    sheet = Image.new("RGB", (label + 12 * size, len(clips) * size), "#1e2230")
    draw = ImageDraw.Draw(sheet)
    gif, durations = [], []
    for row, (clip, frames) in enumerate(clips.items()):
        draw.text((8, row * size + size // 2 - 6), clip, fill="#f2f2f2")
        for i, frame in enumerate(frames):
            big = frame.resize((size, size), NEAREST)
            bg = Image.new("RGB", (size, size), "#efd49a")
            bg.paste(big, mask=big)
            sheet.paste(bg, (label + i * size, row * size))
            gif.append(bg)
            durations.append(spec.CLIPS.get(clip, (8, 125, False))[1])
    sheet.save(folder / "sheet.png")
    gif[0].save(
        folder / "preview.gif",
        save_all=True,
        append_images=gif[1:],
        duration=durations,
        loop=0,
    )


def report(folder, name, stage, body, element, sprite, kit, native, problems, rig=None):
    colors = len(np.unique(np.asarray(sprite)[np.asarray(sprite)[..., 3] > 0], axis=0))
    lines = [
        f"# Kit de {name} ({stage})",
        "",
        f"Corpo {body}, elemento {element}. Quadro nativo de {spec.NATIVE} px, {sprite.width}×{sprite.height} de corpo, {colors} cores.",
        "",
        "## O que veio",
        "",
        f"- `{kit}/`: manifest.json, body.png (ataque) e pose-*.png dos 18 clipes, atlas de {spec.FRAME} px em {spec.COLUMNS} colunas, pé em {list(spec.ORIGIN)}.",
        f"- `{native}/{stage}.png`: o quadro parado de {spec.NATIVE}×{spec.NATIVE}.",
        "- sheet.png e preview.gif para conferir; recorte.png é o personagem isolado da referência.",
        "",
        "## Conferência automática",
        "",
        "Passou." if not problems else "\n".join(f"- {p}" for p in problems),
        "",
        "## O que esta passada ainda não faz",
        "",
        "- Os membros não se articulam: o soco, o passo e o sono movem o corpo inteiro.",
        "- O piscar repete o rosto aberto, porque os olhos ainda não são uma peça.",
        "- Faltam as camadas do segundo elemento, os chapéus, a carta do lendário, o veterano e o equipamento.",
        "- As outras fases precisam de uma referência própria cada uma.",
        "- No CardLine, ligue a espécie em petart.MODULAR_SPECIES e confira com a skill receber-ator.",
    ]
    if rig:
        lines = lines[:4] + [
            f"Modelo em `{kit}/`. São 20 clipes, quatro camadas e sete peças em parts. Use clips para inspecionar cada ação.",
            "Ataque, crítico e poder disparam no quadro 6. Beber e colher fazem contato no quadro 4.",
            "Os atlas de cada ação se completam. Carregue todas as camadas do manifesto.",
            "As cinco afinidades incluem apêndices e paletas. Filhote e jovem usam o atlas em escalas diferentes."
            if rig in ("mino", "brotinho", "breu")
            else "A prancha avulsa não inclui afinidades.",
            "Conferência concluída." if not problems else str(problems),
        ]
    (folder / "relatorio.md").write_text("\n".join(lines) + "\n")


def fit_piece(image, kind):
    """Uma peça avulsa na medida do CardLine: recortada, no pixel nativo e com o pé na linha do jogo."""
    w, h, foot_x, foot = spec.PIECES[kind]
    source = isolate(image)
    room = h - 2 if foot is None else foot
    piece = reduce(source, room, w - 2)
    canvas = Image.new("RGBA", (w, h))
    x = foot_x - piece.width // 2
    y = (h - piece.height) // 2 if foot is None else foot + 1 - piece.height
    canvas.alpha_composite(piece, (min(max(x, 1), w - 1 - piece.width), max(y, 0)))
    return canvas


def parse_crop(text):
    if not text:
        return None
    values = [int(v) for v in re.findall(r"-?\d+", text)]
    if len(values) != 4:
        raise ValueError(
            "Use o recorte como esquerda, topo, direita, base (ex.: 735, 40, 965, 265)."
        )
    return tuple(values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--name", required=True)
    parser.add_argument("--stage", default="adulto", choices=spec.STAGES)
    parser.add_argument("--body", default="golem", choices=spec.BODIES)
    parser.add_argument("--element", default="brasa", choices=spec.ELEMENTS)
    parser.add_argument(
        "--crop", help="esquerda,topo,direita,base em pixels da referência"
    )
    parser.add_argument("--rig", choices=["bolota", "mino", "breu", "brotinho"])
    parser.add_argument("--output", default="runs")
    args = parser.parse_args()
    with Image.open(args.reference) as image:
        print(
            build_character(
                image,
                args.name,
                args.stage,
                args.body,
                args.element,
                parse_crop(args.crop),
                args.output,
                rig=args.rig,
            )
        )
