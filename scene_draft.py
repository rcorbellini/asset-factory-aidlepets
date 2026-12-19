"""Rascunho de cenário modular a partir de uma pintura de referência, sem GPU.

Lê a pintura vista de cima, monta a guia de 376 × 600 e propõe a receita no formato de scenes/praia.yaml: o recorte
de chão limpo para o terreno, o anel das bordas, as peças soltas no meio com contorno, pé e raio, o ponto de partida e
o percurso. A receita é um ponto de partida para revisar na prévia marcada, não uma composição aprovada.
"""

import argparse
import re
import shutil
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageOps

GRID = (376, 600)
SLUG = re.compile(r"[a-z][a-z0-9-]{1,30}")
MAX_ASSETS = 8
# O que a Clareira e a Enseada têm em comum no perfil. Dá a mesma família visual a um lugar novo.
FAMILY_STYLE = (
    "masterpiece, lush detailed naturalistic pixel art, overhead view straight down, top down fantasy RPG map, "
    "hand painted pixel clusters, organic natural shapes, light from the upper left, rich deep shadows"
)
# Quanto a repintura pode se afastar da referência (denoise do img2img).
CHANGE = {"nenhuma": 0.0, "pouco": 0.35, "medio": 0.55, "muito": 0.75}
NEGATIVE = (
    "horizon, sky, mountains, perspective, text, watermark, letters, interface, buildings, people, character, "
    "animals, road, path, pavement, grid lines, border, collage, blurry"
)


def split_brief(text):
    """Separa a descrição em positivo e negativo: cada item que começa com "No" ou "Sem" vira negativo.

    O modelo do PC lê palavras-chave, não instruções. Títulos como "Output requirements:" saem, e o resto vai
    em ordem, porque o começo pesa mais no prompt.
    """
    positive, negative = [], []
    for raw in re.split(r"\n+|(?<=[.;])\s+", text):
        line = raw.strip().lstrip("-•* ").strip()
        if not line or line.endswith(":"):
            continue
        match = re.match(r"(?i)^(no|sem|without)\s+(.*)", line)
        if match:
            negative.append(match.group(2).rstrip(". "))
        else:
            positive.append(line.rstrip("."))
    return ", ".join(positive), ", ".join(negative)


def repaint(reference, brief, change, seed, folder, generate=None):
    """Repinta a referência inteira no estilo da família, guiada pela descrição. Precisa do ComfyUI.

    Devolve a pintura nova em 376 × 600, que passa a ser a referência do rascunho.
    """
    import asset_factory as af

    generate = generate or af.generate
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    painting, _ = fit(reference)
    painting.save(folder / "source.png")
    positive, negative = split_brief(brief)
    profile = {
        "reference": "source.png",
        "workflow": str(Path(__file__).resolve().parent / "workflows/img2img-v1.json"),
        "checkpoint": "v1-5-pruned-emaonly-fp16.safetensors",
        "lora": "sedatal-kohya.safetensors",
        "strength": 0.55,
        "style": FAMILY_STYLE,
        "negative": ", ".join(filter(None, [NEGATIVE, negative])),
        "steps": 28,
        "cfg": 6.5,
        "denoise": change,
        "grid": list(GRID),
        "cell": 2,
        "scale": 1,
        "mask": False,
        "palette": "none",
    }
    (folder / "repintura.yaml").write_text(
        yaml.safe_dump(profile, sort_keys=False, allow_unicode=True)
    )
    run = generate(folder / "repintura.yaml", positive, seed, 1, output=folder)
    return Image.open(Path(run) / str(seed) / "native.png").convert("RGB")


def fit(reference):
    """Recorta a pintura na proporção da guia, pelo meio, e devolve o recorte e a caixa usada."""
    image = ImageOps.exif_transpose(reference).convert("RGB")
    w, h = image.size
    ratio = GRID[0] / GRID[1]
    if w / h > ratio:
        cw, ch = round(h * ratio), h
    else:
        cw, ch = w, round(w / ratio)
    left, top = (w - cw) // 2, (h - ch) // 2
    box = (left, top, left + cw, top + ch)
    return image.crop(box), box


def guide_of(painting, colors=64):
    small = painting.resize(GRID, Image.Resampling.BOX)
    return small.quantize(colors, method=Image.Quantize.MEDIANCUT, kmeans=2).convert(
        "RGB"
    )


def ground_mask(guide):
    """Verdadeiro onde a cor está perto da cor do chão no miolo da guia."""
    lab = cv2.cvtColor(np.asarray(guide), cv2.COLOR_RGB2LAB).astype(np.float32)
    lab = cv2.GaussianBlur(lab, (0, 0), 2.2)
    h, w = lab.shape[:2]
    core = lab[h * 3 // 10 : h * 7 // 10, w * 3 // 10 : w * 7 // 10].reshape(-1, 3)
    # O chão é o grupo de cor mais comum do miolo. A média de neve e rio, por exemplo, não é nenhum dos dois.
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
    cv2.setRNGSeed(7)
    _, labels, _ = cv2.kmeans(core, 3, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
    core = core[labels.ravel() == np.bincount(labels.ravel(), minlength=3).argmax()]
    color = np.median(core, axis=0)
    distance = np.linalg.norm(lab - color, axis=2)
    spread = np.percentile(np.linalg.norm(core - color, axis=1), 90)
    ground = distance <= max(14.0, spread * 1.6)
    # Folhagem pode ter a cor do chão, mas não a textura: o chão tem pouco contraste local.
    light = np.asarray(guide.convert("L"), np.float32)
    mean = cv2.blur(light, (7, 7))
    rough = np.sqrt(np.maximum(cv2.blur(light * light, (7, 7)) - mean * mean, 0))
    core_rough = rough[h * 3 // 10 : h * 7 // 10, w * 3 // 10 : w * 7 // 10]
    ground &= rough <= max(6.0, np.percentile(core_rough, 90) * 1.5)
    kernel = np.ones((3, 3), np.uint8)
    ground = cv2.morphologyEx(ground.astype(np.uint8), cv2.MORPH_OPEN, kernel)
    return ground.astype(bool), color


def interior(ground):
    """A área andável: a maior mancha de chão, com os buracos das peças soltas fechados."""
    closed = cv2.morphologyEx(
        ground.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)
    )
    count, ids, stats, _ = cv2.connectedComponentsWithStats(closed, connectivity=4)
    if count < 2:
        raise ValueError(
            "Não achei chão contínuo na referência. Use uma pintura vista de cima com o miolo aberto."
        )
    keep = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    region = (ids == keep).astype(np.uint8)
    contours, _ = cv2.findContours(region, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    filled = np.zeros_like(region)
    cv2.drawContours(filled, contours, -1, 1, thickness=cv2.FILLED)
    if filled.mean() < 0.15:
        raise ValueError(
            "O chão aberto ocupa pouco da referência. Deixe o miolo livre para os personagens."
        )
    return filled.astype(bool), max(contours, key=cv2.contourArea)


def points(contour, epsilon=1.6):
    approx = cv2.approxPolyDP(contour, epsilon, True).reshape(-1, 2)
    return " ".join(f"{int(x)},{int(y)}" for x, y in approx)


def rim_polygon(contour):
    """O anel externo no formato das receitas: o quadro inteiro e a borda do miolo, ligados pela esquerda."""
    w, h = GRID
    inner = cv2.approxPolyDP(contour, 2.0, True).reshape(-1, 2)
    start = int(np.argmin(inner[:, 0] * 4 + np.abs(inner[:, 1] - h / 2) / 10))
    inner = np.roll(inner, -start, axis=0)
    y0 = int(inner[0][1])
    ring = [(0, 0), (w - 1, 0), (w - 1, h - 1), (0, h - 1), (0, 0), (0, y0)]
    ring += [(int(x), int(y)) for x, y in inner] + [(int(inner[0][0]), y0), (0, y0)]
    return " ".join(f"{x},{y}" for x, y in ring)


def pieces(ground, walk, lab=None, color=None):
    """As peças soltas dentro do miolo: manchas que não são chão, nem grãos, nem a borda."""
    solid = (~ground & walk).astype(np.uint8)
    solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    count, ids, stats, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
    found = []
    for i in range(1, count):
        x, y, w, h, area = stats[i]
        if (
            area < 40
            or area > 9000
            or x == 0
            or y == 0
            or x + w >= GRID[0]
            or y + h >= GRID[1]
        ):
            continue
        if (
            lab is not None
            and np.linalg.norm(lab[ids == i] - color, axis=1).mean() < 15
        ):
            continue  # Variação do próprio chão (marcas na areia, sombra leve), não um objeto.
        contours, _ = cv2.findContours(
            (ids == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE
        )
        found.append((area, x, y, w, h, max(contours, key=cv2.contourArea)))
    found.sort(key=lambda f: -f[0])
    return found[:MAX_ASSETS]


def terrain_crop(ground, box, scale):
    """O maior retângulo de chão limpo na proporção da guia, em pixels da pintura original."""
    clean = (~ground).astype(np.int32)
    total = np.pad(clean, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    h, w = ground.shape
    for height in range(h, 39, -10):
        width = round(height * GRID[0] / GRID[1])
        if width > w:
            continue
        best = None
        for top in range(0, h - height + 1, 5):
            for left in range(0, w - width + 1, 5):
                dirt = (
                    total[top + height, left + width]
                    - total[top, left + width]
                    - total[top + height, left]
                    + total[top, left]
                )
                if dirt <= 0.02 * width * height and (best is None or dirt < best[0]):
                    best = (dirt, left, top)
        if best:
            _, left, top = best
            return [
                box[0] + round(left * scale),
                box[1] + round(top * scale),
                box[0] + round((left + width) * scale),
                box[1] + round((top + height) * scale),
            ]
    raise ValueError(
        "Não achei um trecho de chão limpo para o terreno. Deixe uma área aberta sem objetos."
    )


def path(walk, blocked):
    """O ponto de partida no meio do miolo e um percurso em volta dele, sempre em chão livre."""
    free = (walk & ~blocked).astype(np.uint8)
    distance = cv2.distanceTransform(free, cv2.DIST_L2, 5)
    sy, sx = np.unravel_index(int(np.argmax(distance)), distance.shape)
    route = [[int(sx), int(sy)]]
    for k in range(8):
        angle = 2 * np.pi * k / 8
        for reach in (110, 90, 70, 50, 30):
            x = int(sx + reach * np.cos(angle) * 0.75)
            y = int(sy + reach * np.sin(angle))
            if 0 <= x < GRID[0] and 0 <= y < GRID[1] and distance[y, x] >= 8:
                route.append([x, y])
                break
    route.append([int(sx), int(sy)])
    return [int(sx), int(sy)], route


def draft_scene(reference, name, style, output="runs"):
    """Grava a guia, o perfil, a receita e a prévia marcada numa pasta com o mesmo layout do repositório."""
    if not SLUG.fullmatch(name):
        raise ValueError(
            "Use um nome de cenário com letras minúsculas, números e hífen (ex.: pico-neve)."
        )
    if not 10 <= len(" ".join(style.split())) <= 4000:
        raise ValueError("Confira a descrição: de 10 a 4000 caracteres.")
    positive, _ = split_brief(style)
    style = positive[:400].rsplit(",", 1)[0] if len(positive) > 400 else positive
    painting, box = fit(reference)
    scale = painting.width / GRID[0]
    guide = guide_of(painting)
    ground, color = ground_mask(guide)
    walk, contour = interior(ground)
    lab = cv2.GaussianBlur(
        cv2.cvtColor(np.asarray(guide), cv2.COLOR_RGB2LAB).astype(np.float32),
        (0, 0),
        2.2,
    )
    found = pieces(ground, walk, lab, color)
    blocked = np.zeros(walk.shape, np.uint8)
    folder = Path(output)
    for sub in ("art/" + name, "profiles", "scenes"):
        (folder / sub).mkdir(parents=True, exist_ok=True)
    reference.convert("RGB").save(folder / "art" / name / "referencia.png")
    guide.save(folder / "art" / name / "guia.png")
    profile = {
        "reference": f"../art/{name}/referencia.png",
        "crop": list(box),
        "workflow": "../workflows/img2img-v1.json",
        "checkpoint": "v1-5-pruned-emaonly-fp16.safetensors",
        "lora": "sedatal-kohya.safetensors",
        "strength": 0.55,
        "style": FAMILY_STYLE + ", " + style,
        "negative": NEGATIVE,
        "steps": 20,
        "cfg": 5.0,
        "denoise": 0.2,
        "grid": list(GRID),
        "cell": 2,
        "scale": 1,
        "mask": False,
        "palette": "reference",
    }
    (folder / "profiles" / f"{name}.yaml").write_text(
        yaml.safe_dump(profile, sort_keys=False, allow_unicode=True)
    )
    assets, instances, animation = {}, [], {}
    for n, (area, x, y, w, h, outline) in enumerate(found, 1):
        key = f"peca{n}"
        foot = [int(x + w // 2), int(y + h - 1)]
        spec = {
            "prompt": f"single object from this place, {style}",
            "foot": foot,
            "radius": [max(3, round(w / 2.5)), max(2, round(h / 6))],
            "outline": points(outline),
        }
        if h > 1.6 * w and h >= 30:
            spec["crown"] = int(y + h - max(4, h // 10))
        assets[key] = spec
        instances.append([key, *foot])
        animation[key] = {"role": "fixed"}
        cv2.drawContours(blocked, [outline], -1, 1, thickness=cv2.FILLED)
    if not assets:
        raise ValueError(
            "Não achei peças soltas no miolo. A receita precisa de pelo menos um objeto."
        )
    spawn, route = path(walk, blocked.astype(bool))
    recipe = {
        "profile": f"../profiles/{name}.yaml",
        "guide": f"../art/{name}/guia.png",
        "terrain": {
            "crop": terrain_crop(ground, box, scale),
            "style": "top down pixel art ground texture, even lighting, " + style,
            "negative": "objects, plants, trees, rocks, water, footprints, horizon, text",
            "denoise": 0.3,
            "prompt": f"flat ground texture of this place seen from above, {style}",
        },
        "assets": assets,
        "rim": rim_polygon(contour),
        "instances": instances,
        "spawn": spawn,
        "route": route,
        "animation": animation,
        "piece_style": "hand painted game sprite, naturalistic pixel art, isolated on plain background, "
        + style,
        "draft": {
            "from": "scene_draft",
            "pieces": len(assets),
            "review": "confira contornos, nomes e prompts",
        },
    }
    (folder / "scenes" / f"{name}.yaml").write_text(
        yaml.safe_dump(recipe, sort_keys=False, allow_unicode=True)
    )
    marked(guide, recipe, folder / f"{name}-marcado.png")
    return folder


def marked(guide, recipe, path_out, zoom=2):
    """A guia com o anel em vermelho, cada peça contornada e numerada, o terreno em azul e o percurso em amarelo."""
    from modular import mask

    base = guide.convert("RGBA")
    tint = Image.new("RGBA", base.size, (220, 40, 40, 110))
    base.paste(tint, mask=mask(base.size, recipe["rim"]))
    big = base.resize((base.width * zoom, base.height * zoom), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(big)
    for key, spec in recipe["assets"].items():
        pts = [
            tuple(int(v) * zoom for v in xy.split(","))
            for xy in spec["outline"].split()
        ]
        draw.polygon(pts, outline=(60, 255, 120))
        fx, fy = (v * zoom for v in spec["foot"])
        draw.ellipse((fx - 3, fy - 3, fx + 3, fy + 3), fill=(255, 255, 255))
        draw.text((pts[0][0], pts[0][1] - 12), key, fill=(255, 255, 255))
    route = [tuple(v * zoom for v in p) for p in recipe["route"]]
    draw.line(route, fill=(255, 220, 60), width=2)
    big.save(path_out)


def install(folder, root):
    """Copia o rascunho para o repositório, sem sobrescrever um cenário que já exista."""
    folder, root = Path(folder), Path(root)
    for path in folder.rglob("*"):
        if path.is_file() and path.parts[len(folder.parts)] in (
            "art",
            "profiles",
            "scenes",
        ):
            target = root / path.relative_to(folder)
            if target.exists():
                raise FileExistsError(f"Já existe {target.relative_to(root)}.")
    for sub in ("art", "profiles", "scenes"):
        shutil.copytree(folder / sub, root / sub, dirs_exist_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--name", required=True)
    parser.add_argument(
        "--style",
        required=True,
        help="a direção de arte do lugar, de preferência em inglês",
    )
    parser.add_argument("--output", type=Path, default=Path("runs/rascunhos"))
    parser.add_argument(
        "--install",
        action="store_true",
        help="copia para art/, profiles/ e scenes/ deste repositório",
    )
    args = parser.parse_args()
    with Image.open(args.reference) as image:
        folder = draft_scene(image, args.name, args.style, args.output / args.name)
    if args.install:
        install(folder, Path(__file__).resolve().parent)
    print(folder)
