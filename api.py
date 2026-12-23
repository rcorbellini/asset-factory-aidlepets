"""API local síncrona. Só aceita perfis instalados na fábrica."""

import json
from threading import Lock

from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

import asset_factory as factory

app = FastAPI(docs_url=None, redoc_url=None)
RUNS = factory.ROOT / "runs"
PROFILES = factory.ROOT / "profiles"
gpu = Lock()


class Batch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile: str = Field(pattern=r"^[a-zA-Z0-9_-]+$")
    prompt: str = Field(min_length=1, max_length=2000)
    seed: int = Field(default=42, ge=0, lt=2**64)
    count: int = Field(default=3, ge=1, le=64)


def locate(run):
    import re

    if (
        not re.fullmatch(r"[0-9]{8}-[0-9]{6}-[a-f0-9]{8}", run)
        or not (RUNS / run / "manifest.json").is_file()
    ):
        raise HTTPException(404, "Confira a rodada.")
    return RUNS / run


def execute(action, *args):
    if not gpu.acquire(blocking=False):
        raise HTTPException(409, "Espere a rodada atual terminar.")
    try:
        folder = action(*args, output=RUNS)
        return {
            "run": folder.name,
            "manifest": json.loads((folder / "manifest.json").read_text()),
        }
    except (ValueError, KeyError) as exc:
        raise HTTPException(422, str(exc)) from exc
    except (RuntimeError, OSError) as exc:
        raise HTTPException(502, str(exc)) from exc
    finally:
        gpu.release()


@app.post("/runs")
def generate(batch: Batch):
    profile = PROFILES / (batch.profile + ".yaml")
    if not profile.is_file():
        raise HTTPException(404, "Confira o perfil.")
    return execute(factory.generate, profile, batch.prompt, batch.seed, batch.count)


@app.post("/runs/{run}/replay")
def replay(run: str):
    return execute(factory.replay, locate(run))


@app.get("/runs/{run}/{name:path}")
def download(run: str, name: str):
    folder = locate(run)
    path = (folder / name).resolve()
    if not path.is_relative_to(folder) or not path.is_file():
        raise HTTPException(404, "Confira o arquivo.")
    return FileResponse(path)


class SceneRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile: str = Field(pattern=r"^[a-zA-Z0-9_-]+$")
    seed: int = Field(default=722, ge=0, lt=2**64)


@app.post("/scenes")
def scene(batch: SceneRequest):
    from modular import build_scene

    recipe = factory.ROOT / "scenes" / (batch.profile + ".yaml")
    if not recipe.is_file():
        raise HTTPException(404, "Confira a cena.")
    return execute(build_scene, recipe, batch.seed)


class RemakeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(pattern=r"^[a-z][a-z0-9_-]*$")
    seed: int = Field(ge=0, lt=2**64)


@app.post("/runs/{run}/remake")
def remake(run: str, batch: RemakeRequest):
    from modular import remake as change

    return execute(change, locate(run), batch.name, batch.seed)


@app.post("/actors/{name}")
def actor(name: str):
    import re

    from actors import build_actor

    if not re.fullmatch("[a-z][a-z0-9_-]*", name):
        raise HTTPException(404, "Confira o ator.")
    recipe = factory.ROOT / "actors" / (name + ".yaml")
    if not recipe.is_file():
        raise HTTPException(404, "Confira o ator.")
    return execute(build_actor, recipe)


@app.post("/characters")
def character(
    reference: bytes = Body(media_type="image/png"),
    *,
    name: str,
    stage: str = "veterano",
    body: str = "bolota",
    element: str = "rocha",
    rig: str | None = None,
):
    """Recebe uma imagem, sem acesso a caminhos de arquivo fornecidos pelo cliente."""
    from functools import partial
    from io import BytesIO

    from PIL import Image

    from character import build_character

    if len(reference) > 8 * 1024 * 1024:
        raise HTTPException(413, "Use uma referência de até 8 MiB.")
    try:
        with Image.open(BytesIO(reference), formats=["PNG", "JPEG", "WEBP"]) as source:
            if source.width * source.height > 12000000 or getattr(
                source, "is_animated", False
            ):
                raise HTTPException(
                    422, "Use uma imagem estática de até 12 megapixels."
                )
            image = source.copy()
    except (OSError, Image.DecompressionBombError) as exc:
        raise HTTPException(422, "Envie uma imagem válida.") from exc
    return execute(partial(build_character, rig=rig), image, name, stage, body, element)
