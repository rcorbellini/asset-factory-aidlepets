import json

import numpy as np
import pytest
import yaml
from PIL import Image

import kitbash

PICO = yaml.safe_load((kitbash.ROOT / "layouts/pico-neve.yaml").read_text())


@pytest.fixture(scope="module")
def pico(tmp_path_factory):
    return kitbash.build_kit(PICO, tmp_path_factory.mktemp("kit"))


def test_kit_has_the_family_files_and_a_bundle(pico):
    for name in ("terrain", "rim", "flowers", "water", "walkable", "preview"):
        assert Image.open(pico / f"{name}.png").size == (kitbash.W, kitbash.H)
    scene = json.loads((pico / "scene.json").read_text())
    assert scene["layers"] == ["terrain", "rim", "flowers"]
    assert (
        scene["stream"]["frames"] == 16 and len(list(pico.glob("stream-*.png"))) == 16
    )
    for piece, x, y in scene["instances"]:
        spec = scene["assets"][piece]
        assert (pico / f"{piece}.png").exists()
        if "crown" in spec:
            crown = Image.open(pico / f"{piece}-crown.png")
            base = Image.open(pico / f"{piece}-base.png")
            assert crown.height == spec["crown"]
            assert (
                crown.height + base.height == Image.open(pico / f"{piece}.png").height
            )
    walk = np.asarray(Image.open(pico / "walkable.png")) > 0
    assert walk[tuple(scene["spawn"][::-1])]
    assert all(walk[y, x] for x, y in scene["route"])
    plan = json.loads((pico / "bundle/bundle.json").read_text())
    assert plan["collision"] == "walkable" and plan["stream"]["frames"]
    assert (pico / "pico-neve-comparacao.png").exists()


def test_snow_keeps_the_pixel_drawing():
    fir = kitbash.load("fir")
    snowy = kitbash.snow_tree(fir)
    # Mesma silhueta, sem pixel meio transparente novo.
    assert np.array_equal(snowy[..., 3], fir[..., 3])
    leaf = fir[..., 3] > 127
    colors = {tuple(c) for c in snowy[leaf][:, :3].astype(int)}
    assert tuple(kitbash.WHITE.astype(int)) in colors
    assert (
        len(colors) <= len(kitbash.TEAL) + 3 + 4
    )  # paleta fechada: folhas, neve e tronco


def test_terrain_is_snow_and_the_stream_is_ice(pico):
    terrain = np.asarray(Image.open(pico / "terrain.png").convert("RGB")).astype(int)
    center = terrain[300:340, 160:200].reshape(-1, 3)
    assert (center.mean(0) > 180).all() and center[:, 2].mean() >= center[:, 0].mean()
    water = np.asarray(Image.open(pico / "water.png").convert("RGBA")).astype(int)
    wet = water[..., 3] > 10
    assert water[wet][:, 1].mean() > water[wet][:, 0].mean()


def test_left_water_mirrors_the_stream_and_grass_keeps_colors(tmp_path):
    data = dict(PICO, name="lago", ground="grass", water={"side": "left"})
    folder = kitbash.build_kit(data, tmp_path)
    scene = json.loads((folder / "scene.json").read_text())
    assert scene["stream"]["origin"][0] < kitbash.W // 2
    assert scene["falls"][0] < kitbash.W // 2
    fir = np.asarray(Image.open(folder / "fir.png").convert("RGBA"))
    assert np.array_equal(fir, kitbash.load("fir").astype(np.uint8))


@pytest.mark.parametrize(
    "change",
    [
        {"ground": "sand"},
        {"water": {"side": "top"}},
        {"clearing": {"center": [5, 300], "radius": [130, 190]}},
        {"objects": [{"kind": "house", "at": [100, 100]}]},
        {"name": "Pico Neve"},
    ],
)
def test_kit_refuses_what_it_cannot_build(change):
    with pytest.raises(ValueError):
        kitbash.validate(dict(PICO, **change))
