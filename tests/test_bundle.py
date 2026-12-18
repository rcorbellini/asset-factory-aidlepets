import json
import shutil
from pathlib import Path

import pytest
import yaml
from PIL import Image, ImageChops

import asset_factory as af
from bundle import export
from modular import remake

RECIPE = af.ROOT / "scenes/bosque.yaml"


def test_parts_reconstruct_the_sprites(tmp_path):
    root = shutil.copytree(
        af.ROOT / "examples/bosque",
        tmp_path / "scene",
        ignore=shutil.ignore_patterns("bundle"),
    )
    out = export(root, yaml.safe_load(RECIPE.read_text()))
    plan = json.loads((out / "bundle.json").read_text())
    for key, digest in plan["files"].items():
        assert af.digest(out / (key + ".png")) == digest
    assert len(plan["stream"]["frames"]) == 16
    assert len(plan["assets"]["oak"]["parts"]) == 6
    assert sum(p["role"] == "fruit" for p in plan["assets"]["berries"]["parts"]) == 4
    for name, obj in plan["assets"].items():
        original = Image.open(root / (name + ".png")).convert("RGBA")
        assembled = Image.new("RGBA", original.size)
        for part in obj["parts"]:
            tile = Image.open(out / (part["file"] + ".png"))
            assembled.alpha_composite(tile, tuple(part["at"]))
        for bg in ["white", "black"]:

            def flatten(im, bg=bg):
                frame = Image.new("RGB", im.size, bg)
                frame.paste(im, mask=im.getchannel("A"))
                return frame

            assert not ImageChops.difference(
                flatten(original), flatten(assembled)
            ).getbbox()


def test_remake_only_runs_one_job(tmp_path, monkeypatch):
    from modular import build_scene

    calls = []

    def fake(profile, prompt, seed, count, output):
        calls.append(seed)
        path = Path(profile)
        cfg = yaml.safe_load(path.read_text())
        img, _ = af.prepare(Image.open(path.parent / cfg["reference"]), cfg)
        folder = output / ("mock-" + str(seed))
        dest = folder / str(seed)
        dest.mkdir(parents=True)
        img.save(dest / "native.png")
        af.save_json(
            folder / "manifest.json",
            {
                "seed": seed,
                "environment": {},
                "candidates": [
                    {"hashes": {"native.png": af.digest(dest / "native.png")}}
                ],
            },
        )
        return folder

    monkeypatch.setattr(af, "generate", fake)
    monkeypatch.setattr(af, "versions", lambda cfg: {})
    first = build_scene(RECIPE, 722, tmp_path)
    assert len(calls) == 8
    changed = remake(first, "oak", 913, tmp_path)
    assert len(calls) == 9 and calls[-1] == 913
    assert (changed / "bundle/bundle.json").is_file()
    assert yaml.safe_load((changed / "sources/recipe.yaml").read_text())["seeds"] == {
        "oak": 913
    }
    with pytest.raises(ValueError):
        remake(first, "missing", 5, tmp_path)
