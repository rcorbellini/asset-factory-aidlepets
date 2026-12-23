"""O contrato dos assets que o CardLine carrega. Só medidas e conferência, sem nada de geração.

Os números vêm do CardLine (cardline/web/pets/*/manifest.json, scripts/bichinho_atlas_384.py,
tests/test_petlayers.py e docs/bichinho-arte.md, "As medidas"). Quando o jogo mudar, mude aqui e nos testes.
"""

import json
from pathlib import Path

from PIL import Image

# O bichinho redesenhado: quadro nativo de 48 px, ampliado 8 vezes no atlas da página.
NATIVE = 48
FRAME = 384
SCALE = FRAME // NATIVE
COLUMNS = 4
ORIGIN = (192, 365)
# A linha nativa do pé. 8 × 46 − 3 = 365: o atlas desloca o quadro ampliado 3 px para cima.
FOOT_ROW = 45
SHIFT = ORIGIN[1] - SCALE * (FOOT_ROW + 1)

# Clipe: (quadros, ms por quadro, repete). O ataque, o crítico e o poder soltam no quadro 6.
CLIPS = {
    "idle": (8, 150, True),
    "walk": (8, 100, True),
    "run": (8, 72, True),
    "attack": (12, 95, False),
    "critical": (12, 85, False),
    "power": (12, 104, False),
    "hurt": (5, 82, False),
    "dodge": (8, 78, False),
    "eat": (8, 115, True),
    "sleep": (6, 240, True),
    "blink": (4, 72, False),
    "victory": (10, 110, False),
    "defeat": (8, 130, False),
    "guard": (6, 132, True),
    "watch": (6, 142, True),
    "happy": (8, 110, True),
    "angry": (6, 110, True),
    "sad": (6, 145, True),
}
STRIKES = ("attack", "critical", "power")
RELEASE = 6

# Fase do jogo → pasta do modelo na página e altura máxima do corpo no quadro nativo (petart.STAGE_SCALE × 44).
STAGES = {
    "filhote": ("child", 27),
    "jovem": ("young", 33),
    "adulto": ("", 40),
    "veterano": ("", 44),
}
BODIES = (
    "bolota",
    "bipede",
    "quadrupede",
    "ave",
    "serpente",
    "fantasma",
    "inseto",
    "golem",
    "anfibio",
)
ELEMENTS = ("brasa", "mare", "folha", "raio", "sombra", "rocha")
GEAR_KINDS = ("elmo", "oculos", "lenco", "amuleto", "luvas", "botas")
GRADES = ("simple", "epic", "legendary")
HATS = (
    "bone",
    "bruxa",
    "cartola",
    "coroa_chefao",
    "coroa_flores",
    "explorador",
    "festa",
    "gorro",
    "laco",
)
ANCHORS = (
    "head",
    "crest",
    "eyes",
    "torso",
    "back",
    "neck",
    "belly",
    "core",
    "root",
    "shoulderLeft",
    "shoulderRight",
    "handLeft",
    "handRight",
    "footLeft",
    "footRight",
    "projectile",
    "card",
    "hat",
)

# Peças avulsas: (largura, altura, pé em x, pé em y ou None quando não apoia no chão).
PIECES = {
    "item-rancho": (32, 32, 16, 31),
    "coisa-cenario": (64, 64, 32, 60),
    "monstrinho": (28, 28, 14, 26),
    "icone-unico": (24, 24, 12, None),
    "icone-equipamento": (12, 12, 6, None),
    "comida": (12, 12, 6, None),
    "icone-reliquia": (12, 12, 6, None),
}


def check_kit(folder):
    """Confere uma pasta de modelo no formato do petLayers. Devolve a lista de problemas (vazia quando passa)."""
    folder = Path(folder)
    problems = []
    try:
        m = json.loads((folder / "manifest.json").read_text())
    except (OSError, ValueError):
        return ["Falta um manifest.json legível."]
    if (
        m.get("version") != 1
        or m.get("frameSize") != FRAME
        or m.get("origin") != list(ORIGIN)
    ):
        problems.append(
            f"O manifesto precisa da versão 1, frameSize {FRAME} e origin {list(ORIGIN)}."
        )
    if (
        m.get("atlasColumns") != COLUMNS
        or m.get("frameCount") != 12
        or len(m.get("frames", [])) != 12
    ):
        problems.append("O quadro base precisa de 12 quadros em 4 colunas.")
    clips = m.get("animations", {})
    for name, (count, ms, loop) in CLIPS.items():
        seq = clips.get(name)
        if not seq:
            problems.append(f"Falta o clipe {name}.")
            continue
        if seq.get("frames") != list(range(count)) or seq.get("loop") is not loop:
            problems.append(f"O clipe {name} precisa de {count} quadros e loop {loop}.")
        if name in STRIKES and seq.get("releaseFrame") != RELEASE:
            problems.append(f"O clipe {name} solta no quadro {RELEASE}.")
        points = seq.get("frameData", m.get("frames", []))
        for i in seq.get("frames", []):
            anchors = points[i]["anchors"] if i < len(points) else {}
            if len(anchors) < 14 or not all(_int_point(p) for p in anchors.values()):
                problems.append(
                    f"O quadro {i} de {name} precisa de 14 âncoras inteiras."
                )
                break
        src = seq.get("overrides", {}).get("base", {}).get("src", "body.png")
        problems += _check_atlas(folder / src, count, name)
    rig = m.get("factory", {}).get("pass")
    if rig in ("mino", "bolota", "brotinho", "breu"):
        import sprout_rig
        from round_rig import CONTACTS, LAYERS

        if rig != "bolota":
            expected = set(ELEMENTS) - {m.get("primary")}
            growth = [layer for layer in m["layers"] if layer.get("anchor") == "growth"]
            if {
                layer.get("when", {}).get("element2") for layer in growth
            } != expected or len(growth) != 5:
                problems.append(
                    "Gere um crescimento para cada uma das cinco afinidades."
                )
            if set(m.get("affinityColors", {})) != set(ELEMENTS):
                problems.append("Faltam as paletas de afinidade.")
            for layer in growth:
                if not (folder / layer["src"]).is_file():
                    problems.append(f"Falta {layer['src']}.")
        planes = sprout_rig.LAYERS if rig == "brotinho" else LAYERS
        if [layer.get("id") for layer in m["layers"] if layer.get("atlas")] != list(
            planes
        ):
            problems.append("Confira a ordem das camadas do personagem.")
        for name, (count, ms, loop) in (CLIPS | CONTACTS).items():
            seq = clips.get(name, {})
            if (
                seq.get("frameDurationMs") != ms
                or seq.get("loop") is not loop
                or seq.get("frames") != list(range(count))
            ):
                problems.append(f"Confira a duração de {name}.")
            if name in CONTACTS and (
                seq.get("contactFrame") != 4
                or not all(
                    "contact" in frame.get("anchors", {})
                    for frame in seq.get("frameData", [])
                )
            ):
                problems.append(f"Confira o contato de {name}.")
            if len(seq.get("frameData", [])) != count:
                problems.append(f"Faltam âncoras em {name}.")
            for layer in planes:
                src = seq.get("overrides", {}).get(layer, {}).get("src")
                if not src:
                    problems.append(f"Falta a camada {layer} em {name}.")
                elif layer == "light" and name not in ("critical", "power"):
                    if not (folder / src).is_file():
                        problems.append(f"Falta {src}.")
                elif layer != "base" or name in CONTACTS:
                    problems += _check_atlas(
                        folder / src, count, name, allow_empty=layer == "light"
                    )
    base = next(
        (layer for layer in m.get("layers", []) if layer.get("id") == "base"), None
    )
    if not base or not base.get("atlas"):
        problems.append("Falta a camada base em atlas.")
    else:
        problems += _check_atlas(folder / base["src"], 12, "base")
        idle = (
            clips.get("idle", {})
            .get("overrides", {})
            .get("base", {})
            .get("src", base["src"])
        )
        try:
            with Image.open(folder / idle) as im:
                box = im.crop((0, 0, FRAME, FRAME)).getbbox()
            if not box or box[3] != ORIGIN[1]:
                problems.append(
                    f"O pé do idle precisa terminar na linha {ORIGIN[1]} do atlas."
                )
        except OSError:
            pass
    return problems


def _int_point(p):
    values = (
        [p.get("x"), p.get("y"), p.get("rotation", 0)] if isinstance(p, dict) else p
    )
    return (
        isinstance(values, list)
        and len(values) >= 2
        and all(type(v) is int for v in values)
    )


def _check_atlas(path, count, name, allow_empty=False):
    try:
        with Image.open(path) as im:
            if im.mode != "RGBA":
                return [f"{path.name} precisa ser RGBA."]
            rows = (count - 1) // COLUMNS + 1
            if im.width != COLUMNS * FRAME or im.height < rows * FRAME:
                return [
                    f"{path.name} precisa de {COLUMNS} colunas de {FRAME} px e {rows} linhas para {name}."
                ]
            alpha = im.getchannel("A")
            if not set(alpha.tobytes()) <= {0, 255} or not alpha.getbbox():
                return [
                    f"{path.name} precisa de transparência binária e algum pixel visível."
                ]
            for i in range(count):
                x, y = i % COLUMNS * FRAME, i // COLUMNS * FRAME
                box = alpha.crop((x, y, x + FRAME, y + FRAME)).getbbox()
                if not box and allow_empty:
                    continue
                if not box:
                    return [f"O quadro {i} de {name} está vazio."]
                if box[0] == 0 or box[2] == FRAME or box[1] == 0:
                    return [f"O quadro {i} de {name} encosta na beira."]
    except OSError:
        return [f"Falta {path.name}."]
    return []


def check_piece(image, kind):
    """Confere uma peça avulsa contra a medida do CardLine."""
    w, h, _, foot = PIECES[kind]
    problems = []
    if image.mode != "RGBA" or image.size != (w, h):
        problems.append(f"A peça {kind} precisa de {w}×{h} em RGBA.")
        return problems
    alpha = image.getchannel("A")
    if not set(alpha.tobytes()) <= {0, 255}:
        problems.append("Use transparência binária.")
    box = alpha.getbbox()
    if not box:
        problems.append("A peça está vazia.")
    elif foot is not None and box[3] != foot + 1:
        problems.append(f"O pé precisa ficar na linha {foot}.")
    return problems
