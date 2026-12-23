"""Fila de pedidos públicos. Só consome dados do formulário, nunca código remoto."""

import io
import json
import math
import re
import shutil
import subprocess
import tempfile
import time
import zipfile
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urljoin, urlparse

import cv2
import numpy as np
import requests
import yaml
from PIL import Image, ImageOps

import asset_factory as af
import cardline_spec as spec
from actors import build_actor
from modular import build_scene

REPO = "rcorbellini/asset-factory-aidlepets"
OWNER = 151217
ROOT = af.ROOT
LIMIT = 8 * 1024 * 1024
FORM_URL = f"https://github.com/{REPO}/issues/new/choose"
# Cada formulário tem o seu prefixo no título. [Asset] é o formulário antigo, ainda aceito para reabrir pedidos.
PREFIXES = (
    "[Personagem]",
    "[Cenário novo]",
    "[Cenário]",
    "[Peça]",
    "[Atualizar]",
    "[Instalar]",
    "[Cenário 3D]",
    "[Escolher pintura]",
    "[Asset]",
)
PIECES = {
    "Item do rancho (32×32)": "item-rancho",
    "Coisa do cenário (64×64)": "coisa-cenario",
    "Monstrinho (28×28)": "monstrinho",
    "Ícone de único (24×24)": "icone-unico",
    "Ícone de equipamento (12×12)": "icone-equipamento",
    "Comida (12×12)": "comida",
    "Ícone de relíquia (12×12)": "icone-reliquia",
}
ELEMENTS = {
    "Brasa": "brasa",
    "Maré": "mare",
    "Folha": "folha",
    "Raio": "raio",
    "Sombra": "sombra",
    "Rocha": "rocha",
}
BODIES = {
    "Bolota": "bolota",
    "Bípede": "bipede",
    "Quadrúpede": "quadrupede",
    "Ave": "ave",
    "Serpente": "serpente",
    "Fantasma": "fantasma",
    "Inseto": "inseto",
    "Golem": "golem",
    "Anfíbio": "anfibio",
}
REFERENCE = re.compile(
    r"https://(?:github\.com/user-attachments/assets/[0-9a-fA-F-]{36}|raw\.githubusercontent\.com/rcorbellini/asset-factory-aidlepets/(?:main|[a-f0-9]{40})/(?:art|examples)/[\w/-]+\.(?:png|jpeg|jpg|webp))(?=[\s)\"'<>]|$)"
)


def fields_of(body):
    fields = {}
    for item in re.split(r"(?m)^### ", body.replace("\r", ""))[1:]:
        key, _, value = item.partition("\n")
        key = key.strip()
        if key in fields:
            raise ValueError("Campo repetido.")
        fields[key] = "" if value.strip() == "_No response_" else value.strip()
    return fields


def _seed(fields):
    seed = fields.get("Seed") or "813"
    if not re.fullmatch("[0-9]{1,15}", seed):
        raise ValueError("Confira a seed: só números.")
    return int(seed)


def _reference(text, required=False):
    urls = REFERENCE.findall(text)
    if text and len(urls) != 1:
        raise ValueError("Use uma única imagem anexada ao GitHub na referência.")
    if required and not urls:
        raise ValueError("Inclua a imagem de referência.")
    return urls[0] if urls else None


def parse(body):
    """Lê qualquer um dos três formulários (e o antigo) e devolve só os campos que a geração usa."""
    fields = fields_of(body)
    if "Nome da espécie" in fields:
        return parse_character(fields)
    if "Nome do cenário" in fields:
        return parse_new_scene(fields)
    if "Tipo de peça" in fields:
        return parse_piece(fields)
    if "Cenário" in fields:
        return parse_scene(fields)
    if "Nome do layout" in fields:
        return parse_layout(fields)
    if "Pintura escolhida" in fields:
        return parse_pick(fields)
    if "O que instalar" in fields:
        if fields["O que instalar"] not in INSTALLS:
            raise ValueError("Confira o que instalar.")
        return {"mode": "instalar", "seed": 0, "count": 1, "url": None}
    if "Commit esperado" in fields:
        expected = fields["Commit esperado"].strip().lower()
        if expected and not re.fullmatch("[0-9a-f]{7,40}", expected):
            raise ValueError(
                "Confira o commit esperado: de 7 a 40 caracteres hexadecimais, ou em branco."
            )
        return {
            "mode": "atualizar",
            "expected": expected,
            "seed": 0,
            "count": 1,
            "url": None,
        }
    if "Entrega" in fields:
        return parse_legacy(fields)
    raise ValueError("Use um dos formulários de pedido.")


def parse_character(fields):
    name = fields.get("Nome da espécie", "").strip().lower()
    stage = fields.get("Fase", "").lower()
    body = BODIES.get(fields.get("Corpo", ""))
    element = ELEMENTS.get(fields.get("Elemento", ""))
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,39}", name):
        raise ValueError(
            "Confira o nome da espécie: letras minúsculas, números e hífen (ex.: golem-de-brasa)."
        )
    if stage not in spec.STAGES or not body or not element:
        raise ValueError("Confira a fase, o corpo e o elemento.")
    from character import parse_crop

    rigs = {
        "Silhueta": None,
        "Redesenhar como Mino": "mino",
        "Redesenhar como Breu": "breu",
        "Redesenhar como Brotinho": "brotinho",
        "Prancha articulada": "bolota",
    }
    mode = fields.get("Animação", "Silhueta")
    if mode not in rigs:
        raise ValueError("Confira a animação.")
    rig = rigs[mode]
    if rig == "brotinho":
        if (body, element, stage) != ("bolota", "folha", "adulto"):
            raise ValueError("Escolha Bolota adulta de Folha para o Brotinho.")
    elif rig == "breu":
        if (body, element, stage) != ("golem", "sombra", "adulto"):
            raise ValueError("Escolha Golem adulto de Sombra para o Breu.")
    elif rig and (body != "bolota" or stage not in ("adulto", "veterano")):
        raise ValueError("Use Bolota adulta ou veterana para articular.")
    if rig == "mino" and element != "rocha":
        raise ValueError("Escolha Rocha para o Mino.")
    if rig == "bolota" and fields.get("Recorte"):
        raise ValueError("Use a prancha inteira sem recorte.")

    return {
        "mode": "personagem",
        **({"rig": rig} if rig else {}),
        "name": name,
        "stage": stage,
        "body": body,
        "element": element,
        "crop": parse_crop(fields.get("Recorte", "")),
        "url": _reference(fields.get("Referência", ""), required=True),
        "seed": 0,
        "count": 1,
    }


INSTALLS = ("Blender e ControlNets (etapas 1 e 3 dos cenários)",)
GROUND_NAMES = {"Neve": "snow", "Grama": "grass", "Areia": "sand", "Pedra": "stone"}
KIND_NAMES = {
    "pinheiro": "pine",
    "pinheiros": "pine",
    "rocha": "rock",
    "rochas": "rock",
    "arbusto": "bush",
    "arbustos": "bush",
    "cristal": "crystal",
    "cristais": "crystal",
    "penhasco": "cliff",
    "penhascos": "cliff",
}
DENSITIES = {"Rala": 0.7, "Normal": 1.0, "Densa": 1.4}
CLEARINGS = {"Pequena": (100, 150), "Média": (125, 185), "Grande": (145, 215)}
WATERS = {
    "Sem água": "none",
    "À direita": "right",
    "À esquerda": "left",
    "Em cima": "top",
    "Embaixo": "bottom",
}
READY = "Nenhum: monto pelos campos abaixo"
FINISHES = {
    "Peças do Bosque: monta com os pixels da família, sem GPU": "pecas",
    "Pintura com IA: Blender e ControlNets na GPU": "pintura",
}
REPAINTS = {
    "Pouco: mantém as cores da estrutura": "pouco",
    "Médio: refaz o acabamento e guarda as cores": "medio",
    "Muito: só a forma da estrutura": "muito",
}
LAYOUT_NAME = re.compile(r"[a-z][a-z0-9-]{1,30}")


def _count(fields):
    count = fields.get("Pinturas") or "3"
    if count not in {"1", "2", "3", "4"}:
        raise ValueError("Confira as pinturas: de 1 a 4.")
    return int(count)


def _objects(text, center, radius, stream, seed):
    """Cada linha é um tipo e uma quantidade (rocha 2) ou um tipo e a posição na guia (rocha 230 420)."""
    import random

    from layout import GRID, near

    rng = random.Random(seed * 31 + 5)
    placed, loose = [], []
    for line in text.splitlines():
        words = line.replace(",", " ").lower().split()
        if not words:
            continue
        kind = KIND_NAMES.get(words[0].lstrip("-*• "))
        numbers = words[1:]
        if (
            kind is None
            or len(numbers) > 3
            or not all(re.fullmatch(r"[0-9]{1,3}(\.[0-9])?", n) for n in numbers)
        ):
            raise ValueError(
                "Confira os objetos: um por linha, como 'rocha 2' ou 'rocha 230 420'."
            )
        if len(numbers) >= 2:
            x, y = float(numbers[0]), float(numbers[1])
            size = float(numbers[2]) if len(numbers) == 3 else 1.0
            if not (0 <= x < GRID[0] and 0 <= y < GRID[1] and 0.3 <= size <= 2):
                raise ValueError(
                    "Confira os objetos: posição dentro de 376 × 600 e tamanho de 0.3 a 2."
                )
            placed.append({"kind": kind, "at": [x, y], "size": size})
        else:
            amount = int(float(numbers[0])) if numbers else 1
            if not 1 <= amount <= 8:
                raise ValueError("Confira os objetos: de 1 a 8 de cada tipo.")
            loose += [kind] * amount
    if len(placed) + len(loose) > 16:
        raise ValueError("Use no máximo 16 objetos na clareira.")
    cx, cy = center
    rx, ry = radius
    taken = [tuple(o["at"]) for o in placed]
    for kind in loose:
        for _ in range(400):
            angle, dist = rng.uniform(0, math.tau), math.sqrt(rng.uniform(0.08, 0.6))
            x, y = cx + rx * dist * math.cos(angle), cy + ry * dist * math.sin(angle)
            if not near(stream, x, y, 34) and all(
                (x - a) ** 2 + (y - b) ** 2 > 44**2 for a, b in taken
            ):
                break
        taken.append((x, y))
        placed.append(
            {
                "kind": kind,
                "at": [round(x), round(y)],
                "size": round(rng.uniform(0.7, 1.0), 2),
            }
        )
    return placed


def parse_layout(fields):
    """O formulário Cenário 3D: um layout pronto de layouts/ ou um montado pelos campos."""
    import random

    from layout import GRID, river

    name = fields.get("Nome do layout", "").strip().lower()
    if not LAYOUT_NAME.fullmatch(name):
        raise ValueError(
            "Confira o nome do layout: letras minúsculas, números e hífen (ex.: pico-neve)."
        )
    brief = " ".join(fields.get("Descrição", "").split())
    if len(brief) > 4000:
        raise ValueError("Confira a descrição: até 4000 caracteres.")
    seed = _seed(fields)
    ready = fields.get("Layout pronto") or READY
    if ready != READY:
        path = ROOT / "layouts" / f"{ready}.yaml"
        if not LAYOUT_NAME.fullmatch(ready) or not path.exists():
            raise ValueError("Confira o layout pronto.")
        data = yaml.safe_load(path.read_text())
    else:
        ground = GROUND_NAMES.get(fields.get("Chão") or "Neve")
        density = DENSITIES.get(fields.get("Densidade das bordas") or "Normal")
        radius = CLEARINGS.get(fields.get("Clareira") or "Média")
        side = WATERS.get(fields.get("Água") or "Sem água")
        names = [
            x.strip() for x in (fields.get("Bordas") or "").split(",") if x.strip()
        ]
        kinds = [KIND_NAMES.get(x.lower()) for x in names] or ["pine", "rock"]
        if None in (ground, density, radius, side) or None in kinds:
            raise ValueError("Confira o chão, as bordas, a clareira e a água.")
        w, h = GRID
        shift = {"right": (-22, 0), "left": (22, 0), "top": (0, 26), "bottom": (0, -26)}
        dx, dy = shift.get(side, (0, 0))
        center = [w // 2 + dx, h // 2 + 20 + dy]
        width = 26
        # O mesmo sorteio do layout.expand: o riacho sai do primeiro número da seed.
        stream = river(side, width, random.Random(seed)) if side != "none" else []
        text = fields.get("Objetos na clareira") or "pinheiro\nrocha 2\narbusto"
        data = {
            "name": name,
            "ground": ground,
            "clearing": {"center": center, "radius": list(radius)},
            "border": {"kinds": kinds, "density": density},
            "water": {"side": side, "width": width},
            "objects": _objects(text, center, radius, stream, seed),
            "seed": seed,
        }
    # O layout pronto mantém a própria seed, que decide as bordas. A seed do formulário vale para a pintura.
    data["name"] = name
    if brief:
        data["brief"] = brief
    from layout import expand

    expand(data)  # confere tudo antes de entrar na fila da GPU
    finish = FINISHES.get(
        fields.get("Acabamento")
        or "Peças do Bosque: monta com os pixels da família, sem GPU"
    )
    if finish is None:
        raise ValueError("Confira o acabamento.")
    if finish == "pecas":
        from kitbash import validate

        validate(data)  # confere o que a montagem aceita antes de entrar na fila
    repaint = REPAINTS.get(
        fields.get("Quanto repintar") or "Médio: refaz o acabamento e guarda as cores"
    )
    if repaint is None:
        raise ValueError("Confira o quanto repintar.")
    return {
        "mode": "cenario-3d",
        "name": name,
        "layout": data,
        "finish": finish,
        "repaint": repaint,
        "seed": seed,
        "count": _count(fields),
        "url": None,
    }


def parse_pick(fields):
    issue = fields.get("Pedido da pintura", "").strip().lstrip("#")
    chosen = fields.get("Pintura escolhida", "").strip()
    if not re.fullmatch(r"[0-9]{1,7}", issue):
        raise ValueError("Confira o pedido da pintura: o número da issue, como #18.")
    if not re.fullmatch(r"[0-9]{1,15}", chosen):
        raise ValueError(
            "Confira a pintura escolhida: o número da seed que aparece na folha."
        )
    return {
        "mode": "escolher-pintura",
        "issue": int(issue),
        "chosen": int(chosen),
        "seed": _seed(fields),
        "count": 1,
        "url": None,
    }


CHANGES = {
    "Nenhuma: usa a pintura como está": 0.0,
    "Pouco: troca o acabamento e mantém o desenho": 0.35,
    "Médio: redesenha mantendo a composição": 0.55,
    "Muito: usa a referência só como composição": 0.75,
}


def parse_new_scene(fields):
    name = fields.get("Nome do cenário", "").strip().lower()
    # O formulário chamava o campo de Estilo; pedidos antigos ainda o usam.
    style = fields.get("Descrição", fields.get("Estilo", "")).strip()
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,30}", name):
        raise ValueError(
            "Confira o nome do cenário: letras minúsculas, números e hífen (ex.: pico-neve)."
        )
    if (ROOT / "scenes" / f"{name}.yaml").exists():
        raise ValueError(
            "Use outro nome: já existe uma receita com esse nome. Para refazê-la, use o formulário Cenário."
        )
    if not 10 <= len(" ".join(style.split())) <= 4000:
        raise ValueError("Confira a descrição: de 10 a 4000 caracteres.")
    change = CHANGES.get(
        fields.get("Quanto mudar", "") or "Médio: redesenha mantendo a composição"
    )
    if change is None:
        raise ValueError("Confira o quanto mudar.")
    return {
        "mode": "cenario-novo",
        "name": name,
        "style": style,
        "change": change,
        "seed": _seed(fields),
        "count": 1,
        "url": _reference(fields.get("Referência", ""), required=True),
    }


def parse_scene(fields):
    # Qualquer receita versionada em scenes/ vale; o formulário lista as que já foram aprovadas.
    profile = "-".join(fields.get("Cenário", "").lower().split())
    prompt = fields.get("Terreno", "")
    if (
        not re.fullmatch(r"[a-z][a-z0-9-]{1,30}", profile)
        or not (ROOT / "scenes" / f"{profile}.yaml").exists()
    ):
        raise ValueError("Confira o cenário.")
    if len(prompt) > 1200:
        raise ValueError("Confira o terreno (até 1200 caracteres).")
    return {
        "mode": "cenario",
        "profile": profile,
        "prompt": prompt,
        "seed": _seed(fields),
        "count": 1,
        "url": None,
    }


def parse_piece(fields):
    kind = PIECES.get(fields.get("Tipo de peça", ""))
    profile = fields.get("Estilo", "").lower()
    prompt = fields.get("Descrição", "")
    count = fields.get("Candidatos") or "1"
    if not kind or profile not in ("praia", "bosque"):
        raise ValueError("Confira o tipo de peça e o estilo.")
    if count not in {"1", "2", "3", "4"} or len(prompt) > 1200:
        raise ValueError("Confira candidatos e descrição (até 1200 caracteres).")
    url = _reference(fields.get("Referência", ""))
    if not (prompt or url):
        raise ValueError("Inclua uma descrição ou uma referência.")
    return {
        "mode": "peca",
        "kind": kind,
        "profile": profile,
        "prompt": prompt,
        "seed": _seed(fields),
        "count": int(count),
        "url": url,
    }


def parse_legacy(fields):
    """O formulário único de antes. Imagem vira peça sem medida, Cena modular vira cenário e Ator exporta o teste."""
    mode = fields.get("Entrega")
    profile = fields.get("Perfil", "").lower()
    if mode not in ("Imagem", "Cena modular", "Ator articulado") or profile not in (
        "praia",
        "bosque",
    ):
        raise ValueError("Confira a entrega e o perfil.")
    prompt = fields.get("Descrição", "")
    count = fields.get("Candidatos") or "1"
    seed = _seed(fields)
    if count not in {"1", "2", "3", "4"} or len(prompt) > 1200:
        raise ValueError("Confira seed, candidatos e descrição (até 1200 caracteres).")
    ref = fields.get("Referência", "")
    if ref and mode != "Imagem":
        raise ValueError(
            "Use o formulário Personagem para mandar uma referência de personagem."
        )
    url = _reference(ref)
    if mode == "Imagem" and not (prompt or ref):
        raise ValueError("Inclua uma descrição ou uma referência.")
    if mode != "Imagem" and count != "1":
        raise ValueError("Para cenas e atores use um candidato.")
    if mode == "Ator articulado" and prompt:
        raise ValueError("Use o formulário Personagem para pedir um personagem novo.")
    kind = {
        "Imagem": "peca",
        "Cena modular": "cenario",
        "Ator articulado": "ator-teste",
    }[mode]
    return {
        "mode": kind,
        "kind": None,
        "profile": profile,
        "prompt": prompt,
        "seed": seed,
        "count": int(count),
        "url": url,
    }


def download(url):
    if not REFERENCE.fullmatch(url):
        raise ValueError("Origem inválida.")
    for _ in range(4):
        with requests.get(
            url, stream=True, allow_redirects=False, timeout=(8, 25)
        ) as reply:
            if reply.is_redirect:
                url = urljoin(url, reply.headers["Location"])
                parsed = urlparse(url)
                if parsed.scheme != "https" or parsed.netloc not in {
                    "github.com",
                    "user-images.githubusercontent.com",
                    "private-user-images.githubusercontent.com",
                    "github-production-user-asset-6210df.s3.amazonaws.com",
                    "objects.githubusercontent.com",
                }:
                    raise ValueError("Endereço de anexo inesperado.")
                continue
            reply.raise_for_status()
            buf = io.BytesIO()
            for chunk in reply.iter_content(65536):
                if buf.tell() + len(chunk) > LIMIT:
                    raise ValueError("Use uma referência menor que 8 MiB.")
                buf.write(chunk)
            with Image.open(buf, formats=["PNG", "JPEG", "WEBP"]) as src:
                if src.width * src.height > 12000000 or getattr(
                    src, "is_animated", False
                ):
                    raise ValueError("Use uma imagem estática de até 12 megapixels.")
                img = ImageOps.exif_transpose(src).convert("RGBA")
                img.info.clear()
                return img
    raise ValueError("Confira o link do anexo.")


@contextmanager
def comfy():
    process = None
    try:
        try:
            af.request("GET", "/system_stats")
        except requests.ConnectionError:
            process = subprocess.Popen(["bash", "scripts/start.sh"], cwd=ROOT)
            for _ in range(90):
                if process.poll() is not None:
                    raise RuntimeError("Falha ao iniciar o ComfyUI.")
                time.sleep(1)
                try:
                    af.request("GET", "/system_stats")
                    break
                except requests.ConnectionError:
                    pass
            else:
                raise TimeoutError("ComfyUI indisponível.")
        yield
    finally:
        if process and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def cutout(image):
    """Só recorta a cor predominante ligada à borda. Preserva o original."""
    rgb = np.asarray(image.convert("RGB"), dtype=np.int16)
    edge = np.concatenate((rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]))
    color = np.median(edge, axis=0)
    if (np.abs(edge - color).max(axis=1) <= 18).mean() < 0.95:
        return None
    near = np.abs(rgb - color).max(axis=2) <= 28
    _, ids = cv2.connectedComponents(near.astype(np.uint8), connectivity=4)
    border = np.unique(np.concatenate((ids[0], ids[-1], ids[:, 0], ids[:, -1])))
    mask = np.isin(ids, border[border != 0])
    if not 0.08 < mask.mean() < 0.96:
        return None
    result = image.convert("RGBA")
    result.putalpha(Image.fromarray(np.where(mask, 0, 255).astype(np.uint8)))
    return result


def missing_extras():
    """O que falta no PC para as etapas 1 e 3: o Python do Blender e os dois ControlNets."""
    from layout import blender_python
    from paint import DEPTH, LINEART

    missing = []
    try:
        blender_python()
    except RuntimeError:
        missing.append("o Blender")
    folder = ROOT / "runtime/ComfyUI/models/controlnet"
    if not all((folder / name).exists() for name in (DEPTH, LINEART)):
        missing.append("os ControlNets")
    return missing


def install_extras(run=subprocess.run):
    """Instala o Blender (bpy fixado por hash no blender.lock) e os ControlNets, sem mexer no resto do setup.

    Pode rodar de novo: o uv não reinstala o que já está igual e o controlnet.sh só baixa o arquivo que não
    confere com o SHA-256 do lock.
    """

    def sh(*args, timeout):
        return run(
            list(args),
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        ).stdout.strip()

    uv = _uv()
    steps = (
        (
            "criar o Python do Blender",
            (uv, "venv", "--allow-existing", "runtime/blender", "--python", "3.11"),
            600,
        ),
        (
            "instalar o Blender",
            (
                uv,
                "pip",
                "install",
                "--python",
                "runtime/blender/bin/python",
                "--require-hashes",
                "-r",
                "blender.lock",
            ),
            1500,
        ),
        (
            "conferir o Blender",
            (
                "runtime/blender/bin/python",
                "-c",
                "import bpy; print(bpy.app.version_string)",
            ),
            300,
        ),
        ("baixar os ControlNets", ("bash", "scripts/controlnet.sh"), 1800),
    )
    out = {}
    for what, command, timeout in steps:
        try:
            out[what] = sh(*command, timeout=timeout)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
            done = ", ".join(w for w, *_ in steps if w in out) or "nada"
            raise UpdateRefused(
                f"Não instalei: falhou ao {what}. Já feito: {done}. Reabra a issue para continuar de onde parou."
            )
    version = (
        out["conferir o Blender"].splitlines()[-1] if out["conferir o Blender"] else "?"
    )
    lock = ROOT / "controlnet.lock"
    note = "O `controlnet.lock` versionado na raiz conferiu os dois arquivos."
    if not lock.exists():
        text = (ROOT / "runtime/controlnet.lock").read_text().strip()
        note = (
            "Para fixar a versão dos ControlNets, faça o commit deste conteúdo como `controlnet.lock` na raiz:\n\n"
            f"```\n{text}\n```"
        )
    return (
        f"**Instalado.** Blender {version} em `runtime/blender` e os ControlNets de profundidade e contorno em "
        f"`runtime/ComfyUI/models/controlnet`. Os pedidos [Cenário 3D] já podem rodar.\n\n{note}"
    )


def registry(number):
    return ROOT / "runs" / "pedidos" / f"{number}.json"


def generate_kit(job):
    """A montagem com as peças da família: o pacote sai pronto, com a prévia ao lado do Bosque."""
    from kitbash import build_kit

    folder = build_kit(job["layout"], ROOT / "runs")
    note = (
        "Montado com os próprios pixels das peças do Bosque, recoloridos para o chão pedido. A primeira imagem "
        "mostra o Bosque à esquerda e o cenário novo à direita, na mesma escala. O ZIP traz o pacote bundle."
    )
    return folder, f"{job['name']}-comparacao.png", ["preview.png"], note


def generate_layout(job, stage):
    """Etapas 1 e 3: o Blender monta a estrutura e a GPU pinta os candidatos com os dois ControlNets."""
    if job.get("finish") == "pecas":
        return generate_kit(job)
    from layout import build_layout
    from paint import CHANGE, paint_layout

    missing = missing_extras()
    if missing:
        raise ValueError(
            f"Para o Cenário 3D falta {' e '.join(missing)}. Abra antes um pedido [Instalar]."
        )
    path = stage / "layout.yaml"
    path.write_text(yaml.safe_dump(job["layout"], sort_keys=False, allow_unicode=True))
    folder = build_layout(path, ROOT / "runs")
    with comfy():
        change = CHANGE[job.get("repaint", "medio")]
        run = paint_layout(folder, None, job["seed"], job["count"], change=change)
    name = job["name"]
    registry(job["issue"]).parent.mkdir(parents=True, exist_ok=True)
    registry(job["issue"]).write_text(
        json.dumps({"folder": folder.name, "run": run.name, "name": name})
    )
    seeds = ", ".join(str(n) for n in range(job["seed"], job["seed"] + job["count"]))
    note = (
        f"Na folha, cada pintura tem a sua seed ({seeds}). Para usar uma, abra um pedido **[Escolher pintura]** "
        f"com o pedido #{job['issue']} e a seed. A estrutura e os mapas vêm logo abaixo."
    )
    return (
        folder,
        f"{name}-pinturas.png",
        [f"{name}-mapas.png", f"{name}-marcado.png"],
        note,
    )


def generate_pick(job, stage):
    """Etapa 3, escolha: a pintura vira guia e referência, e a fábrica monta o pacote do cenário."""
    from paint import build, use_painting

    entry = registry(job["issue"])
    if not entry.exists():
        raise ValueError(
            f"Não achei a pintura do pedido #{job['issue']} neste PC. Confira o número da issue do Cenário 3D."
        )
    info = json.loads(entry.read_text())
    folder = ROOT / "runs" / info["folder"]
    run = folder / "pinturas" / info["run"]
    if not re.fullmatch(r"layout-[\w-]+", info["folder"]) or not run.is_dir():
        raise ValueError(f"Não achei a pintura do pedido #{job['issue']} neste PC.")
    use_painting(folder, run, job["chosen"])
    with comfy():
        bundle = build(folder, job["seed"], ROOT / "runs")
    name = info["name"]
    keep = bundle / "estrutura"
    for sub in ("art", "profiles", "scenes"):
        shutil.copytree(folder / sub, keep / sub)
    for extra in (f"{name}-mapas.png", f"{name}-marcado.png"):
        shutil.copy(folder / extra, keep / extra)
    note = (
        f"Pintura da seed {job['chosen']} do pedido #{job['issue']}. A pasta `estrutura` traz a receita, o perfil "
        "e a pintura escolhida, para versionar no repositório depois de conferir."
    )
    return bundle, "preview.png", [], note


def generate(job, stage):
    if job["mode"] == "cenario-3d":
        return generate_layout(job, stage)
    if job["mode"] == "escolher-pintura":
        return generate_pick(job, stage)
    if job["mode"] == "ator-teste":
        return build_actor(ROOT / "actors/crab.yaml", ROOT / "runs"), "preview.gif"
    if job["mode"] == "personagem":
        from character import build_character

        image = download(job["url"])
        folder = build_character(
            image,
            job["name"],
            job["stage"],
            job["body"],
            job["element"],
            job["crop"],
            ROOT / "runs",
            rig=job.get("rig"),
        )
        if job.get("rig"):
            return (
                folder,
                "preview.gif",
                ["movimentos.gif", "sheet.png"],
                "20 clipes. O ZIP inclui as peças, os atlas e as animações individuais.",
            )
        return folder, "preview.gif"
    if job["mode"] == "cenario-novo":
        from scene_draft import draft_scene, repaint

        draft = stage / "rascunho"
        original = painting = download(job["url"])
        with comfy():
            if job.get("change", 0) > 0:
                # A referência vira pintura nova no estilo da família antes de virar receita.
                painting = repaint(
                    painting,
                    job["style"],
                    job["change"],
                    job["seed"],
                    stage / "repintura",
                )
            draft_scene(painting, job["name"], job["style"], draft)
            if painting is not original:
                original.convert("RGB").save(
                    draft / "art" / job["name"] / "original.png"
                )
            shutil.copytree(ROOT / "workflows", draft / "workflows")
            folder = build_scene(
                draft / "scenes" / f"{job['name']}.yaml", job["seed"], ROOT / "runs"
            )
        shutil.rmtree(draft / "workflows")
        shutil.copytree(draft, folder / "rascunho")
        return folder, "preview.png"
    profile = job["profile"]
    with comfy():
        if job["mode"] == "cenario":
            path = ROOT / "scenes" / (profile + ".yaml")
            recipe = yaml.safe_load(path.read_text())
            for key in ("guide", "profile"):
                recipe[key] = str((path.parent / recipe[key]).resolve())
            if job["prompt"]:
                recipe["terrain"]["prompt"] += ", " + job["prompt"]
            path = stage / "scene.yaml"
            path.write_text(yaml.safe_dump(recipe, sort_keys=False))
            return build_scene(path, job["seed"], ROOT / "runs"), "preview.png"
        cfg = yaml.safe_load((ROOT / "profiles" / (profile + ".yaml")).read_text())
        cfg.pop("crop", None)
        image = download(job["url"]) if job["url"] else None
        transparent = image is not None and image.getchannel("A").getextrema()[0] < 128
        if image is None:
            image = Image.new("RGB", (128, 128), "white")
        image.save(stage / "source.png")
        workflow = "img2img-v1" if job["url"] else "text2img-v1"
        style = (
            "warm golden highlights, turquoise coastal colors"
            if profile == "praia"
            else "moss greens, amber leaves and cool forest shadows"
        )
        cfg.update(
            reference="source.png",
            workflow=str(ROOT / "workflows" / (workflow + ".json")),
            grid=[128, 128],
            cell=4,
            scale=3,
            mask=transparent,
            palette="reference" if transparent else "none",
            denoise=0.35 if job["url"] else 1.0,
            strength=0.8,
            cfg=7.0,
            steps=26,
            style="pixel art, one isolated game sprite, clear silhouette, naturalistic detailed clusters, centered on plain white background, "
            + style,
            negative="text, watermark, border, collage, multiple views, blurry, photo, interface",
        )
        path = stage / "image.yaml"
        path.write_text(yaml.safe_dump(cfg))
        folder = af.generate(
            path,
            job["prompt"] or "same object as reference",
            job["seed"],
            job["count"],
            output=ROOT / "runs",
        )
        for n in range(job["seed"], job["seed"] + job["count"]):
            with Image.open(folder / str(n) / "native.png") as native:
                piece = native.convert("RGBA") if transparent else cutout(native)
            if piece is None:
                continue
            if not transparent:
                piece.save(folder / str(n) / "cutout.png")
            if job.get("kind"):
                # A peça na medida do CardLine, pronta para a pasta do jogo.
                from character import fit_piece

                fitted = fit_piece(piece, job["kind"])
                if spec.check_piece(fitted, job["kind"]):
                    raise RuntimeError("A peça não passou na conferência.")
                fitted.save(folder / str(n) / f"{job['kind']}.png")
        if not job["url"]:
            af.sheet(
                [
                    (
                        f"Seed {n}",
                        Image.open(folder / str(n) / "export.png").convert("RGBA"),
                    )
                    for n in range(job["seed"], job["seed"] + job["count"])
                ],
                folder / "sheet.png",
            )
        return folder, "sheet.png"


def package(folder, job, stage):
    target = stage / "assets.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
        out.writestr("pedido.json", json.dumps(job, ensure_ascii=False, indent=2))
        for path in sorted(folder.rglob("*")):
            rel = path.relative_to(folder)
            if path.is_symlink() or not path.is_file() or "sources" in rel.parts:
                continue
            if path.name == "manifest.json":
                meta = json.loads(path.read_text())
                env = meta.get("environment", {})
                # O kit assina os bytes do manifesto interno, inclusive a formatação.
                if "system" not in env and "device" not in env:
                    out.write(path, rel)
                    continue
                env.pop("system", None)
                env.pop("device", None)
                out.writestr(str(rel), json.dumps(meta, indent=2))
            elif path.suffix in {".png", ".gif", ".json", ".yaml", ".md"}:
                out.write(path, rel)
    return target


class UpdateRefused(ValueError):
    """A atualização parou antes de mudar o checkout, ou voltou ao commit anterior."""


def _uv():
    for candidate in (
        shutil.which("uv"),
        Path.home() / ".local/bin/uv",
        Path.home() / ".cargo/bin/uv",
    ):
        if candidate and Path(candidate).is_file():
            return str(candidate)
    raise UpdateRefused(
        "Não atualizei: o uv não está no PATH do serviço nem em ~/.local/bin."
    )


def update_factory(expected="", run=subprocess.run):
    """Avança o checkout local para a main deste repositório, sem merge e sem código de issue ou PR.

    Só aceita avanço rápido de origin/main, com a cópia limpa e na main. Reinstala com o lock, roda os testes e,
    se algo falhar, volta ao commit anterior. No fim reinicia o timer, e a próxima coleta já usa o código novo.
    """

    def sh(*args, timeout=600):
        return run(
            list(args),
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        ).stdout.strip()

    if sh("git", "rev-parse", "--abbrev-ref", "HEAD") != "main":
        raise UpdateRefused("Não atualizei: a cópia local não está na main.")
    if sh("git", "status", "--porcelain", "--untracked-files=no"):
        raise UpdateRefused("Não atualizei: a cópia local tem mudanças sem commit.")
    old = sh("git", "rev-parse", "HEAD")
    sh("git", "fetch", "--quiet", "origin", "main", timeout=180)
    new = sh("git", "rev-parse", "origin/main")
    if expected and not new.startswith(expected):
        raise UpdateRefused(
            f"Não atualizei: a main está em {new[:12]}, não em {expected}."
        )
    if old == new:
        return f"**Já estava atualizada.** A fábrica roda o commit `{new[:12]}`."
    try:
        sh("git", "merge-base", "--is-ancestor", old, new)
    except subprocess.CalledProcessError:
        raise UpdateRefused(
            "Não atualizei: a main não avança a partir do commit local. Confira o checkout à mão."
        )
    log = sh("git", "log", "--format=- %h %s", f"{old}..{new}")
    uv = _uv()
    sh("git", "merge", "--ff-only", "--quiet", new)
    try:
        sh(uv, "sync", "--frozen", timeout=900)
        sh(uv, "run", "--frozen", "-q", "pytest", "-q", timeout=900)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        sh("git", "reset", "--hard", "--quiet", old)
        sh(uv, "sync", "--frozen", timeout=900)
        raise UpdateRefused(
            f"Não atualizei: a instalação ou os testes de `{new[:12]}` falharam, e a fábrica voltou para `{old[:12]}`."
        )
    sh("systemctl", "--user", "daemon-reload")
    sh("systemctl", "--user", "restart", "asset-factory.timer")
    return f"**Fábrica atualizada** de `{old[:12]}` para `{new[:12]}`. Os testes passaram e o timer reiniciou.\n\n{log}"


def gh(*args):
    return subprocess.run(
        ["gh", *args], check=True, capture_output=True, text=True, timeout=150
    ).stdout.strip()


def api(path, *args):
    return gh("api", f"repos/{REPO}/" + path, *args)


def allowed(issue):
    return (
        issue.get("user", {}).get("id") == OWNER
        and issue.get("state") == "open"
        and "pull_request" not in issue
        and issue.get("title", "").startswith(PREFIXES)
    )


def process(issue):
    number = int(issue["number"])
    path = f"issues/{number}"

    def label(name):
        api(path + "/labels", "-X", "POST", "-f", "labels[]=" + name)

    def remove(name):
        api(path + "/labels/" + name, "-X", "DELETE")

    def comment(msg):
        api(path + "/comments", "-f", "body=" + msg)

    labels = {x["name"] for x in issue["labels"]}
    if not allowed(issue) or not labels.intersection({"asset-fila", "asset-gerando"}):
        return
    print(f"Processando #{number}", flush=True)
    if "asset-gerando" not in labels:
        label("asset-gerando")
    for name in ("asset-fila", "asset-pronto", "asset-erro"):
        if name in labels:
            remove(name)
    try:
        job = parse(issue["body"] or "")
        if job["mode"] in ("atualizar", "instalar"):
            if job["mode"] == "atualizar":
                message = update_factory(job["expected"])
                missing = missing_extras()
                if missing:
                    message += f"\n\nPara os pedidos [Cenário 3D] ainda falta {' e '.join(missing)}: abra um pedido [Instalar]."
            else:
                message = install_extras()
            comment(message)
            label("asset-pronto")
            remove("asset-gerando")
            return
        job["issue"] = number
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)
            folder, preview, *more = generate(job, stage)
            extras, note = [*more, [], ""][:2]
            archive = package(folder, job, stage)
            latest = json.loads(api(path))
            if not allowed(latest) or latest["body"] != issue["body"]:
                raise RuntimeError("Pedido alterado.")
            tag = f"asset-{number}-{folder.name}"
            gh(
                "release",
                "create",
                tag,
                str(archive),
                str(folder / preview),
                *(str(folder / x) for x in extras),
                "--repo",
                REPO,
                "--target",
                "main",
                "--latest=false",
                "--title",
                f"Asset #{number}",
                "--notes",
                f"Entrega do pedido #{number}.",
            )
            base = f"https://github.com/{REPO}/releases/download/{tag}"
            images = "".join(f"\n\n![{x}]({base}/{x})" for x in extras)
            comment(
                f"**Geração concluída.** [Baixar ZIP]({base}/assets.zip) · [Abrir prévia]({base}/{preview})\n\n![Prévia]({base}/{preview})"
                + (f"\n\n{note}" if note else "")
                + images
                + f"\n\nRodada `{folder.name}`."
            )
            label("asset-pronto")
    except (
        ValueError,
        OSError,
        RuntimeError,
        subprocess.SubprocessError,
        KeyError,
        yaml.YAMLError,
        Image.DecompressionBombError,
    ) as exc:
        print(f"Falha #{number}: {type(exc).__name__}", flush=True)
        label("asset-erro")
        note = (
            str(exc)
            if isinstance(exc, ValueError)
            and str(exc).startswith(
                (
                    "Use ",
                    "Para ",
                    "Confira ",
                    "Inclua ",
                    "Não achei ",
                    "Não atualizei",
                    "Não instalei",
                )
            )
            else "Confira o formulário e o serviço local."
        )
        comment(
            "Geração interrompida. "
            + note
            + " Feche e reabra a issue para tentar novamente."
        )
    remove("asset-gerando")


def main():
    for status in ("asset-gerando", "asset-fila"):
        issues = json.loads(
            api(
                "issues?state=open&labels="
                + status
                + "&sort=created&direction=asc&per_page=100&creator=rcorbellini"
            )
        )
        for issue in issues:
            if allowed(issue):
                process(issue)
                return


if __name__ == "__main__":
    main()
