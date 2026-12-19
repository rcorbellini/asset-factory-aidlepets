"""Fila de pedidos públicos. Só consome dados do formulário, nunca código remoto."""

import io
import json
import re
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
PREFIXES = ("[Personagem]", "[Cenário]", "[Peça]", "[Asset]")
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
        raise ValueError("Inclua a imagem de referência do personagem.")
    return urls[0] if urls else None


def parse(body):
    """Lê qualquer um dos três formulários (e o antigo) e devolve só os campos que a geração usa."""
    fields = fields_of(body)
    if "Nome da espécie" in fields:
        return parse_character(fields)
    if "Tipo de peça" in fields:
        return parse_piece(fields)
    if "Cenário" in fields:
        return parse_scene(fields)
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

    return {
        "mode": "personagem",
        "name": name,
        "stage": stage,
        "body": body,
        "element": element,
        "crop": parse_crop(fields.get("Recorte", "")),
        "url": _reference(fields.get("Referência", ""), required=True),
        "seed": 0,
        "count": 1,
    }


def parse_scene(fields):
    profile = fields.get("Cenário", "").lower()
    prompt = fields.get("Terreno", "")
    if profile not in ("praia", "bosque"):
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


def generate(job, stage):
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
        )
        return folder, "preview.gif"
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
                env.pop("system", None)
                env.pop("device", None)
                out.writestr(str(rel), json.dumps(meta, indent=2))
            elif path.suffix in {".png", ".gif", ".json", ".yaml", ".md"}:
                out.write(path, rel)
    return target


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
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)
            folder, preview = generate(job, stage)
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
            comment(
                f"**Geração concluída.** [Baixar ZIP]({base}/assets.zip) · [Abrir prévia]({base}/{preview})\n\n![Prévia]({base}/{preview})\n\nRodada `{folder.name}`."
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
            if type(exc) is ValueError
            and str(exc).startswith(
                ("Use ", "Para ", "Confira ", "Inclua ", "Não achei ")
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
