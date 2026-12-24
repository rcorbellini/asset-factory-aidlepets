import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageChops

import api
import modular
from scene_player import World, play

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/bosque"


def test_independent_parts():
    world = World(EXAMPLE)
    assert len(world.objects) == 7
    assert world.image("terrain").getchannel("A").getextrema() == (255, 255)
    for name, obj in world.objects.items():
        piece = world.image(name)
        assert piece.getchannel("A").getextrema() == (0, 255)
        if "crown" in obj:
            combined = Image.new("RGBA", piece.size)
            combined.paste(world.image(name + "-base"), (0, obj["crown"]))
            combined.paste(world.image(name + "-crown"))
            assert combined.tobytes() == piece.tobytes()
    first = world.image("stream-00")
    second = world.image("stream-08")
    assert first.tobytes() != second.tobytes()
    assert first.getchannel("A").tobytes() == second.getchannel("A").tobytes()


def test_depth_and_collision():
    world = World(EXAMPLE)
    assert world.blocked(76, 279)
    assert world.blocked(346, 95)
    assert world.blocked(124, 170)
    world.x, world.y = 76, 264
    assert not world.blocked(world.x, world.y)
    behind = world.frame()
    world.move(0, 50, 1)
    assert world.y < 279
    world.x, world.y = 76, 301
    front = world.frame()
    world.instances = [o for o in world.instances if o != ["pine", 76, 279]]
    clear_front = world.frame()
    world.y = 264
    clear_back = world.frame()
    assert ImageChops.difference(behind, clear_back).crop((68, 235, 85, 255)).getbbox()
    assert (
        not ImageChops.difference(front, clear_front).crop((69, 270, 83, 281)).getbbox()
    )


def test_route_and_harvest():
    import itertools

    world = World(EXAMPLE)
    assert not world.harvest()
    for start, end in itertools.pairwise(world.data["route"]):
        if start == end:
            assert world.harvest() and not world.harvest()
            world.move(0, 0, 6)
            assert world.harvest()
        world.move(end[0] - start[0], end[1] - start[1], 0.2)
        assert (world.x, world.y) == pytest.approx(end)


def test_scene_api(monkeypatch, tmp_path):
    client = TestClient(api.app)
    monkeypatch.setattr(api, "RUNS", tmp_path)
    assert client.post("/scenes", json={"profile": "../bad"}).status_code == 422
    assert client.post("/scenes", json={"profile": "ausente"}).status_code == 404

    def fake(recipe, seed, output):
        assert recipe.name == "bosque.yaml" and seed == 722
        (output / "manifest.json").write_text(json.dumps({"kind": "scene"}))
        return output

    monkeypatch.setattr(modular, "build_scene", fake)
    assert (
        client.post("/scenes", json={"profile": "bosque"}).json()["manifest"]["kind"]
        == "scene"
    )


def test_play(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    import pygame

    events = iter([[], [pygame.event.Event(pygame.QUIT)]])
    monkeypatch.setattr(pygame.event, "get", lambda: next(events))
    play(EXAMPLE)
    assert not pygame.display.get_init()


def test_beach():
    import itertools

    world = World(EXAMPLE.parent / "praia")
    assert world.blocked(180, 50)
    assert world.blocked(27, 246)
    assert not world.blocked(188, 300)
    assert world.image("stream-00").tobytes() != world.image("stream-08").tobytes()
    for start, end in itertools.pairwise(world.data["route"]):
        world.move(end[0] - start[0], end[1] - start[1], 0.2)
        assert (world.x, world.y) == pytest.approx(end)


def test_shore_has_dry_footing_and_water_at_the_muzzle():
    import yaml

    recipe = yaml.safe_load((EXAMPLE.parents[1] / "scenes/bosque.yaml").read_text())
    pond = next(c for c in recipe["contacts"] if c["role"] == "pond")
    world = World(EXAMPLE)
    assert world.instances == recipe["instances"]
    assert not world.blocked(*pond["approach"])
    assert world.image("water").getpixel(tuple(pond["approach"]))[3] == 0
    assert world.image("water").getpixel(tuple(pond["point"]))[3] == 255
    assert world.blocked(*pond["point"])
