"""Reúne as seis famílias e verifica as referências internas do pacote."""

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

NAMES = ("mino", "breu", "brotinho", "jougofix", "samambaia", "luar")
ROOT = Path(__file__).resolve().parents[1]


def sources(obj):
    if isinstance(obj, list):
        for entry in obj:
            yield from sources(entry)
    if isinstance(obj, dict):
        if "src" in obj:
            yield obj["src"]
        yield from obj.get("elementSources", {}).values()
        for value in obj.values():
            yield from sources(value)


def pack(game, target):
    root = (game / "cardline/web/pets").resolve()
    files = {}
    for name in NAMES:
        manifests = sorted((root / name).rglob("manifest.json"))
        if not manifests:
            raise ValueError(f"Falta o modelo {name}.")
        for manifest in manifests:
            model = json.loads(manifest.read_text())
            if model["species"] != name or len(model["animations"]) != 20:
                raise ValueError(f"Confira as animações de {manifest}.")
            for src in {"manifest.json", *sources(model)}:
                path = (manifest.parent / src).resolve()
                rel = path.relative_to(root)
                if path.suffix not in {".png", ".webp", ".json"} or rel.parts[
                    0
                ] not in (name, "emblemas"):
                    raise ValueError(f"Referência inesperada em {manifest}.")
                files["cardline/web/pets/" + rel.as_posix()] = path
    files["docs/arte-pets.md"] = ROOT / "docs/arte-pets.md"
    for path in (ROOT / "examples/afinidades").glob("*.png"):
        files["examples/afinidades/" + path.name] = path
    files["examples/afinidades/README.md"] = ROOT / "examples/afinidades/README.md"
    files["art/bosque/clareira.png"] = ROOT / "art/bosque/clareira.png"
    for name in ("mino", "brotinho"):
        files[f"examples/{name}/movimentos.gif"] = (
            ROOT / "examples" / name / "movimentos.gif"
        )
    hashes = {}
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as out:
        for name, path in sorted(files.items()):
            data = path.read_bytes()
            hashes[name] = hashlib.sha256(data).hexdigest()
            out.writestr(name, data)
        out.writestr("sha256.json", json.dumps(hashes, indent=2))
    return len(files)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("game", type=Path)
    p.add_argument("target", type=Path)
    args = p.parse_args()
    print(pack(args.game, args.target), "arquivos conferidos")
