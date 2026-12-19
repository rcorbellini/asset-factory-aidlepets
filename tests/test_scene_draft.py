import numpy as np
import pytest
import yaml
from PIL import Image, ImageDraw

import scene_draft as sd
from modular import mask


def painting(seed=3):
    """Neve com grão leve no miolo, pinheiros escuros em toda a borda e três objetos soltos."""
    rng = np.random.default_rng(seed)
    base = np.full((800, 500, 3), (226, 232, 240), np.float32) + rng.normal(
        0, 2.5, (800, 500, 3)
    )
    image = Image.fromarray(base.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(image)
    for x in range(0, 500, 34):
        for y in (0, 760):
            d.polygon(
                [(x, y + 40), (x + 17, y - 30), (x + 34, y + 40)], fill=(28, 64, 66)
            )
    for y in range(0, 800, 34):
        for x in (0, 460):
            d.polygon(
                [(x, y + 34), (x + 20, y - 20), (x + 40, y + 34)], fill=(28, 64, 66)
            )
    d.polygon([(150, 300), (175, 220), (200, 300)], fill=(24, 70, 70))
    d.ellipse((300, 500, 350, 535), fill=(110, 112, 120))
    d.rectangle((120, 560, 150, 600), fill=(90, 160, 210))
    return image


def test_draft_proposes_a_recipe_the_compiler_reads(tmp_path):
    folder = sd.draft_scene(
        painting(), "pico-teste", "snowy peak with dark pines and grey rocks", tmp_path
    )
    recipe = yaml.safe_load((folder / "scenes/pico-teste.yaml").read_text())
    profile = yaml.safe_load((folder / "profiles/pico-teste.yaml").read_text())
    assert profile["grid"] == [376, 600] and "snowy peak" in profile["style"]
    assert Image.open(folder / "art/pico-teste/guia.png").size == (376, 600)
    assert 3 <= len(recipe["assets"]) <= sd.MAX_ASSETS
    assert {name for name, *_ in recipe["instances"]} == set(recipe["assets"])
    rim = np.asarray(mask((376, 600), recipe["rim"])) > 0
    assert rim[5, 5] and rim[595, 370] and not rim[300, 188]
    for x, y in [recipe["spawn"], *recipe["route"]]:
        assert not rim[y, x]
    left, top, right, bottom = recipe["terrain"]["crop"]
    assert 0 <= left < right <= 500 and 0 <= top < bottom <= 800
    assert abs((right - left) / (bottom - top) - 376 / 600) < 0.03
    assert (folder / "pico-teste-marcado.png").exists()


def test_draft_refuses_what_it_cannot_read(tmp_path):
    with pytest.raises(ValueError):
        sd.draft_scene(painting(), "Pico", "snowy peak with dark pines", tmp_path)
    with pytest.raises(ValueError):
        # Só neve, sem nenhum objeto no miolo: não há o que virar peça.
        sd.draft_scene(
            Image.new("RGB", (500, 800), "white"),
            "vazio",
            "only snow here, nothing else",
            tmp_path,
        )


def test_install_never_overwrites(tmp_path):
    folder = sd.draft_scene(
        painting(), "pico-teste", "snowy peak with dark pines", tmp_path / "draft"
    )
    root = tmp_path / "repo"
    sd.install(folder, root)
    assert (root / "scenes/pico-teste.yaml").exists()
    with pytest.raises(FileExistsError):
        sd.install(folder, root)


def test_worker_drafts_then_builds(tmp_path, monkeypatch):
    import contextlib

    import issue_ops as ops

    seen = {}

    def fake_build(recipe, seed, output):
        data = yaml.safe_load(recipe.read_text())
        profile = yaml.safe_load((recipe.parent / data["profile"]).read_text())
        seen["workflow"] = (
            (recipe.parent / data["profile"])
            .parent.joinpath(profile["workflow"])
            .exists()
        )
        seen["guide"] = (recipe.parent / data["guide"]).exists()
        out = tmp_path / "run"
        out.mkdir()
        return out

    monkeypatch.setattr(ops, "download", lambda url: painting())
    monkeypatch.setattr(ops, "comfy", contextlib.nullcontext)
    monkeypatch.setattr(ops, "build_scene", fake_build)
    job = {
        "mode": "cenario-novo",
        "name": "pico-teste",
        "style": "snowy peak with dark pines",
        "seed": 813,
        "url": "x",
    }
    folder, preview = ops.generate(job, tmp_path / "stage")
    assert seen == {"workflow": True, "guide": True} and preview == "preview.png"
    assert (folder / "rascunho/scenes/pico-teste.yaml").exists()
    assert not (folder / "rascunho/workflows").exists()
