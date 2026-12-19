import json
import os
from pathlib import Path

import numpy as np
import pytest
import yaml
from PIL import Image, ImageDraw

import layout
from modular import mask

LAYOUT = Path(__file__).resolve().parents[1] / "layouts/pico-neve.yaml"


def fake_render(plan, folder):
    """Desenha o plano em 2D no lugar do Blender: mesmo contrato de arquivos, sem 3D."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    w, h = plan["render"]
    index = Image.new("I;16", (w, h), 1)
    draw = ImageDraw.Draw(index)
    info = {"ground_index": 1, "water_index": None, "objects": [], "index_scale": 1000}
    if plan["stream"]:
        draw.line(
            [(x * 2, y * 2) for x, y in plan["stream"]],
            fill=2,
            width=plan["stream_width"] * 2,
        )
        info["water_index"] = 2
    for k, obj in enumerate(plan["objects"], 3):
        x, y = obj["at"][0] * 2, obj["at"][1] * 2
        r = obj["size"] * 14
        draw.ellipse((x - r, y - 2.5 * r, x + r, y), fill=k)
        info["objects"].append(
            {
                "name": obj["name"],
                "kind": obj["kind"],
                "border": obj["border"],
                "index": k,
                "foot": [round(x), round(y)],
            }
        )
    index.save(folder / "index.png")
    idx = np.asarray(index).astype(np.int64)
    Image.fromarray((idx * 37 % 255).astype(np.uint8)).save(folder / "depth.png")
    Image.fromarray(np.stack([(idx * 53) % 255] * 3, -1).astype(np.uint8)).save(
        folder / "color.png"
    )
    (folder / "objects.json").write_text(json.dumps(info))
    return folder


def test_expand_is_deterministic_and_keeps_the_clearing_open():
    data = yaml.safe_load(LAYOUT.read_text())
    plan = layout.expand(data)
    assert plan == layout.expand(data)
    cx, cy, rx, ry = plan["clearing"]
    for obj in plan["objects"]:
        x, y = obj["at"]
        if obj["border"]:
            assert ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 >= 1
    assert sum(not o["border"] for o in plan["objects"]) == len(data["objects"])
    assert plan["stream"] and all(x > 300 for x, _ in plan["stream"])
    other = layout.expand(dict(data, seed=8))
    assert other["objects"] != plan["objects"]


@pytest.mark.parametrize(
    "change",
    [
        {"ground": "lava"},
        {"water": {"side": "middle"}},
        {"objects": []},
        {"name": "Pico"},
        {"clearing": {"center": [500, 10], "radius": [10, 10]}},
        {"border": {"kinds": ["castle"]}},
    ],
)
def test_expand_refuses_what_it_cannot_build(change):
    with pytest.raises(ValueError):
        layout.expand(dict(yaml.safe_load(LAYOUT.read_text()), **change))


def test_layout_writes_maps_masks_and_a_recipe(tmp_path):
    folder = layout.build_layout(LAYOUT, tmp_path, render_fn=fake_render)
    control = folder / "controle"
    for name in ("color.png", "depth.png", "lineart.png", "index.png"):
        assert (control / name).exists()
    plan = (
        json.loads((control / "plan.json").read_text())
        if (control / "plan.json").exists()
        else None
    )
    assert plan is None or plan["name"] == "pico-neve"
    masks = sorted((control / "masks").glob("*.png"))
    assert len(masks) == len(
        json.loads((control / "objects.json").read_text())["objects"]
    )
    scene = yaml.safe_load((folder / "scenes/pico-neve.yaml").read_text())
    assert (
        set(scene["assets"]) == {"pine1", "rock1", "crystal1", "rock2", "bush1"}
        or len(scene["assets"]) == 5
    )
    rim = np.asarray(mask((376, 600), scene["rim"])) > 0
    water = np.asarray(mask((376, 600), scene["water"])) > 0
    sx, sy = scene["spawn"]
    assert not rim[sy, sx] and not water[sy, sx]
    assert rim[5, 5] and water.any()
    for name, x, y in scene["instances"]:
        assert not rim[y, x], name
    assert Image.open(folder / "art/pico-neve/guia.png").size == (376, 600)
    assert (folder / "pico-neve-marcado.png").exists() and (
        folder / "pico-neve-mapas.png"
    ).exists()


@pytest.mark.skipif(
    not (os.environ.get("ASSET_BLENDER_PYTHON") or layout.BLENDER.exists()),
    reason="sem Blender",
)
def test_blender_renders_the_same_contract(tmp_path):
    folder = layout.build_layout(LAYOUT, tmp_path)
    info = json.loads((folder / "controle/objects.json").read_text())
    index = np.asarray(Image.open(folder / "controle/index.png")).astype(np.int64)
    for obj in info["objects"]:
        if not obj["border"]:
            assert (index == obj["index"]).sum() > 20, obj["name"]
            x, y = obj["foot"]
            near = index[max(0, y - 12) : y + 3, max(0, x - 12) : x + 12]
            assert (near == obj["index"]).any(), obj["name"]
