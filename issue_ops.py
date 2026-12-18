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
from actors import build_actor
from modular import build_scene

REPO = "rcorbellini/asset-factory-aidlepets"
OWNER = 151217
ROOT = af.ROOT
LIMIT = 8 * 1024 * 1024
FORM_URL = f"https://github.com/{REPO}/issues/new?template=asset.yml"
REFERENCE = re.compile(
    r"https://(?:github\.com/user-attachments/assets/[0-9a-fA-F-]{36}|raw\.githubusercontent\.com/rcorbellini/asset-factory-aidlepets/(?:main|[a-f0-9]{40})/(?:art|examples)/[\w/-]+\.(?:png|jpeg|jpg|webp))(?=[\s)\"'<>]|$)"
)


def parse(body):
    fields = {}
    for item in re.split(r"(?m)^### ", body.replace("\r", ""))[1:]:
        key, _, value = item.partition("\n")
        if key in fields:
            raise ValueError("Campo repetido.")
        fields[key] = "" if value.strip() == "_No response_" else value.strip()
    mode = fields.get("Entrega")
    profile = fields.get("Perfil", "").lower()
    if mode not in ("Imagem", "Cena modular", "Ator articulado") or profile not in (
        "praia",
        "bosque",
    ):
        raise ValueError("Confira a entrega e o perfil.")
    prompt = fields.get("Descrição", "")
    seed = fields.get("Seed") or "813"
    count = fields.get("Candidatos") or "1"
    if (
        not re.fullmatch("[0-9]{1,15}", seed)
        or count not in {"1", "2", "3", "4"}
        or len(prompt) > 1200
    ):
        raise ValueError("Confira seed, candidatos e descrição (até 1200 caracteres).")
    ref = fields.get("Referência", "")
    urls = REFERENCE.findall(ref)
    if ref and (len(urls) != 1 or mode != "Imagem"):
        raise ValueError("Use uma imagem anexada ao GitHub apenas no modo Imagem.")
    if mode == "Imagem" and not (prompt or ref):
        raise ValueError("Inclua uma descrição ou uma referência.")
    if mode != "Imagem" and count != "1":
        raise ValueError("Para cenas e atores use um candidato.")
    if mode == "Ator articulado" and prompt:
        raise ValueError("Para exportar o ator de teste deixe a descrição em branco.")
    return {
        "mode": mode,
        "profile": profile,
        "seed": int(seed),
        "count": int(count),
        "prompt": prompt,
        "url": urls[0] if urls else None,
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
    profile = job["profile"]
    if job["mode"] == "Ator articulado":
        return build_actor(ROOT / "actors/crab.yaml", ROOT / "runs"), "preview.gif"
    with comfy():
        if job["mode"] == "Cena modular":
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
        if not transparent:
            for n in range(job["seed"], job["seed"] + job["count"]):
                with Image.open(folder / str(n) / "native.png") as native:
                    piece = cutout(native)
                    if piece is not None:
                        piece.save(folder / str(n) / "cutout.png")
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
            elif path.suffix in {".png", ".gif", ".json", ".yaml"}:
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
        and issue.get("title", "").startswith("[Asset]")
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
            and str(exc).startswith(("Use ", "Para ", "Confira ", "Inclua "))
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
