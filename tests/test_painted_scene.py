import json
import runpy
from pathlib import Path

import pytest
import yaml
from PIL import Image

build = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "scripts/painted_scene.py")
)["build"]

RECIPE = Path(__file__).resolve().parents[1] / "scenes/vulcao.yaml"


def test_volcano_replay_and_layers(tmp_path):
    source = build(RECIPE, tmp_path / "first")
    replay = build(RECIPE, tmp_path / "replay")
    assert (source / "bundle.json").read_bytes() == (
        replay / "bundle.json"
    ).read_bytes()
    plan = json.loads((source / "bundle.json").read_text())
    assert plan["size"] == [1024, 1536]
    assert len(plan["assets"]["firebush"]["parts"]) == 5
    with Image.open(source / "walkable.png") as floor:
        for name, x, y in plan["instances"]:
            if name == "glow":
                continue
            assert floor.getpixel((x, y))[0] == 255
            for part in plan["assets"][name]["parts"]:
                with Image.open(source / (part["file"] + ".png")) as tile:
                    assert tile.getchannel("A").getextrema() == (0, 255)


def test_empty_outline_has_a_message(tmp_path):
    spec = yaml.safe_load(RECIPE.read_text())
    spec["assets"]["basalt"]["outline"] = "1200,50 1400,50 1450,200"
    recipe = tmp_path / "invalid.yaml"
    recipe.write_text(yaml.safe_dump(spec))
    with pytest.raises(ValueError, match="contorno de basalt"):
        build(recipe, tmp_path / "invalid", RECIPE.parent / spec["guide"])


def test_peak_depth_and_contacts(tmp_path):
    dest = build(RECIPE.with_name("pico.yaml"), tmp_path)
    doc = json.loads((dest / "bundle.json").read_text())
    tree = doc["assets"]["frostpine"]
    assert [p["role"] for p in tree["parts"]] == ["fixed"] + ["leaf"] * 5
    with Image.open(dest / "walkable.png") as floor:
        assert all(
            floor.getpixel(tuple(c["approach"]))[0] == 255 for c in doc["contacts"]
        )
    with Image.open(dest / "rail.png") as rail:
        assert not rail.getpixel((55, 49))[3]
        assert rail.getpixel((12, 39))[3] == 255
    with (
        Image.open(dest / "terrain.png") as ground,
        Image.open(RECIPE.parents[1] / "art/pico/lago.png") as source,
    ):
        assert ground.getpixel((431, 1308))[:3] != source.getpixel((431, 1308))[:3]
        assert ground.getpixel((510, 732))[:3] == source.getpixel((510, 732))[:3]


def test_cave_passages_and_bank(tmp_path):
    dest = build(RECIPE.with_name("gruta.yaml"), tmp_path)
    doc = json.loads((dest / "bundle.json").read_text())
    with Image.open(dest / "walkable.png") as floor:
        for c in doc["contacts"]:
            assert floor.getpixel(tuple(c["approach"]))[0] == 255
            if c["role"] == "cavepool":
                assert floor.getpixel(tuple(c["point"]))[0] == 0
        for name, x, y in doc["instances"]:
            if name == "glow":
                continue
            assert floor.getpixel((x, y))[0] == 255
            assert abs(x - 512) > 180
            with Image.open(dest / (name + ".png")) as tile:
                assert tile.getchannel("A").getextrema() == (0, 255)


def test_quarry_lifts_and_approaches(tmp_path):
    dest = build(RECIPE.with_name("pedreira.yaml"), tmp_path)
    doc = json.loads((dest / "bundle.json").read_text())
    with Image.open(dest / "walkable.png") as floor:
        for c in doc["contacts"]:
            assert floor.getpixel(tuple(c["approach"]))[0] == 255
        for name, x, y in doc["instances"]:
            if name in ("benchstone", "cargo"):
                assert abs(512 - x) > 180
                assert floor.getpixel((x, y + 36))[0] == 255
    with (
        Image.open(dest / "terrain.png") as ground,
        Image.open(RECIPE.parents[1] / "art/pedreira/encosta.png") as source,
    ):
        for key, x, y in doc["instances"]:
            if key not in ("sling", "iron"):
                continue
            ax, ay = doc["assets"][key]["anchor"]
            with Image.open(dest / (key + ".png")) as tile:
                assert tile.getchannel("A").getextrema() == (0, 255)
                ground.paste(tile, (x - ax, y - ay), tile)
        assert ground.convert("RGB").tobytes() == source.convert("RGB").tobytes()


def test_marsh_bank_and_boat(tmp_path):
    dest = build(RECIPE.with_name("pantano.yaml"), tmp_path)
    doc = json.loads((dest / "bundle.json").read_text())
    reeds = doc["assets"]["reeds"]["parts"]
    assert reeds[0]["amplitude"] == 0
    assert len({p["period"] for p in reeds if p["amplitude"]}) == 4
    with Image.open(dest / "walkable.png") as floor:
        for contact in doc["contacts"]:
            assert floor.getpixel(tuple(contact["approach"]))[0] == 255
            if contact["role"] == "pond":
                assert floor.getpixel(tuple(contact["point"]))[0] == 0
    with (
        Image.open(dest / "terrain.png") as ground,
        Image.open(RECIPE.parents[1] / "art/pantano/brejo.png") as source,
        Image.open(dest / "skiff.png") as boat,
    ):
        _, x, y = next(i for i in doc["instances"] if i[0] == "skiff")
        ax, ay = doc["assets"]["skiff"]["anchor"]
        assert ground.getpixel((x, y))[:3] != source.getpixel((x, y))[:3]
        ground.paste(boat, (x - ax, y - ay), boat)
        assert ground.convert("RGB").tobytes() == source.convert("RGB").tobytes()


def test_glacier_floes_and_shore(tmp_path):
    dest = build(RECIPE.with_name("geleira.yaml"), tmp_path)
    doc = json.loads((dest / "bundle.json").read_text())
    with Image.open(dest / "walkable.png") as floor:
        for contact in doc["contacts"]:
            assert floor.getpixel(tuple(contact["approach"]))[0] == 255
            if contact["role"] == "frozenpond":
                assert floor.getpixel(tuple(contact["point"]))[0] == 0
        for name, x, y in doc["instances"]:
            assert abs(512 - x) > 180
            assert bool(floor.getpixel((x, y))[0]) == (name in {"granite", "prism"})
    with (
        Image.open(dest / "terrain.png") as ground,
        Image.open(RECIPE.parents[1] / "art/geleira/arco.png") as source,
    ):
        for key, x, y in doc["instances"]:
            if doc["assets"][key]["role"] != "float":
                continue
            ax, ay = doc["assets"][key]["anchor"]
            assert ground.getpixel((x, y))[:3] != source.getpixel((x, y))[:3]
            with Image.open(dest / (key + ".png")) as tile:
                ground.paste(tile, (x - ax, y - ay), tile)
        assert ground.convert("RGB").tobytes() == source.convert("RGB").tobytes()


def test_dunes_grid_and_reassembly(tmp_path):
    root = RECIPE.parents[1]
    study = runpy.run_path(str(root / "scripts/scene_study.py"))["study"]
    with Image.open(root / "art/dunas/guia.png") as guide:
        reference = study(guide)
    with Image.open(root / "art/dunas/estudo-2.png") as approved:
        assert reference.size == approved.size == (376, 600)
        assert reference.tobytes() == approved.convert("RGB").tobytes()
    palette = {color for _, color in reference.getcolors()}
    assert len(palette) == 64
    dest = build(RECIPE.with_name("dunas.yaml"), tmp_path)
    doc = json.loads((dest / "bundle.json").read_text())
    assert doc["size"] == [376, 600]
    with Image.open(dest / "walkable.png") as floor:
        for contact in doc["contacts"]:
            assert floor.getpixel(tuple(contact["approach"]))[0] == 255
            if contact["role"] == "pond":
                assert floor.getpixel(tuple(contact["point"]))[0] == 0
    with Image.open(dest / "terrain.png") as terrain:
        scene = terrain.convert("RGBA")
    assert {color for _, color in scene.convert("RGB").getcolors()} <= palette
    assert scene.convert("RGB").tobytes() != reference.tobytes()
    for key, x, y in doc["instances"]:
        obj = doc["assets"][key]
        ax, ay = obj["anchor"]
        for part in obj["parts"]:
            dx, dy = part["at"]
            with Image.open(dest / (part["file"] + ".png")) as tile:
                scene.alpha_composite(tile, (x - ax + dx, y - ay + dy))
    assert scene.convert("RGB").tobytes() == reference.tobytes()


def test_beach_approved_grid_and_tides(tmp_path):
    root = RECIPE.parents[1]
    recipe = RECIPE.with_name("praia-estudo-2.yaml")
    study = runpy.run_path(str(root / "scripts/scene_study.py"))["study"]
    with Image.open(root / "art/praia/guia-estudo-2.png") as source:
        approved = study(source)
    with Image.open(root / "art/praia/estudo-2.png") as base:
        assert base.tobytes() == approved.tobytes()
    dest = build(recipe, tmp_path)
    doc = json.loads((dest / "bundle.json").read_text())
    assert set(doc["assets"]) == {"palm", "boat", "shell", "star", "rock"}
    assert [p["role"] for p in doc["assets"]["palm"]["parts"]] == ["fixed"] + [
        "leaf"
    ] * 5
    with Image.open(dest / "terrain.png") as terrain:
        scene = terrain.convert("RGBA")
    stream = doc["stream"]
    assert stream["fps"] == 8 and len(stream["frames"]) == 16
    frames = []
    for name in stream["frames"]:
        with Image.open(dest / (name + ".png")) as tile:
            frames.append(tile.convert("RGBA"))
    assert len({im.tobytes() for im in frames}) == 16
    with Image.open(dest / "walkable.png") as floor:
        for contact in doc["contacts"]:
            x, y = contact["point"]
            assert not floor.getpixel((x, y))[0]
            assert frames[0].getpixel((x, y)) == (243, 223, 163, 255)
            edges = [
                im.getchannel("A").crop((x, 0, x + 1, im.height)).getbbox()[3]
                for im in frames
            ]
            assert min(edges) < edges[0] < max(edges)
            assert all(abs(v - edges[0]) <= 3 for v in edges)
            assert floor.getpixel((x, max(edges) + 2))[0] == 255
    scene.alpha_composite(frames[0], tuple(stream["at"]))
    for name, x, y in doc["instances"]:
        obj = doc["assets"][name]
        ax, ay = obj["anchor"]
        for part in obj["parts"]:
            dx, dy = part["at"]
            with Image.open(dest / (part["file"] + ".png")) as tile:
                scene.alpha_composite(tile, (x - ax + dx, y - ay + dy))
    # A sombra mais curta é a única diferença da montagem em repouso.
    from PIL import ImageChops

    diff = ImageChops.difference(scene.convert("RGB"), approved)
    x, y, r, b = diff.getbbox()
    assert x >= 31 and y >= 212 and r <= 116 and b <= 262
    assert scene.crop((99, 220, 115, 242)).getchannel("R").getextrema()[0] >= 240
