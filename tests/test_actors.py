import json
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient
from PIL import Image

import api
from actors import build_actor
from asset_factory import replay

recipe = Path("actors/crab.yaml")


def test_actor(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "RUNS", tmp_path)
    client = TestClient(api.app)
    response = client.post("/actors/crab").json()
    plan = response["manifest"]
    cast = plan["clips"]["cast"]
    assert cast[0]["anchors"]["launch"] == [17, 7]
    assert cast[2]["start"] == 5
    assert "bubble" not in cast[0]["at"] and "bubble" in cast[1]["at"]
    folder = tmp_path / response["run"]
    assert Image.open(folder / "sheet.png").height == 24
    assert client.get(f"/runs/{folder.name}/preview.gif").status_code == 200
    assert json.loads((replay(folder, tmp_path) / "manifest.json").read_text()) == plan
    assert client.post("/actors/absent").status_code == 404


@pytest.mark.parametrize("size", [24, 32, 48, 80])
def test_actor_png(tmp_path, size):
    data = yaml.safe_load(recipe.read_text())
    data["size"] = [size, size]
    data["parts"]["shell"] = {"png": "shell.png", "at": [4, 7]}
    Image.new("RGBA", (15, 10), "red").save(tmp_path / "shell.png")
    path = tmp_path / "in.yaml"
    path.write_text(yaml.safe_dump(data))
    folder = build_actor(path, tmp_path)
    assert (folder / "part-shell.png").exists()
    data["parts"]["shell"]["at"] = [size, 7]
    path.write_text(yaml.safe_dump(data))
    with pytest.raises(ValueError, match="grade"):
        build_actor(path, tmp_path)


def test_swaps_and_telegraph(tmp_path):
    folder = build_actor(recipe, tmp_path)
    plan = json.loads((folder / "manifest.json").read_text())
    hit = plan["clips"]["attack"][1]
    assert "claw" not in hit["at"] and hit["anchors"]["launch"] == [22, 12]
    assert "warning" in plan["clips"]["cast"][0]["at"]
    assert "splash" in plan["clips"]["cast"][2]["at"]
    data = yaml.safe_load(recipe.read_text())
    del data["clips"]["attack"][1]["anchors"]
    path = tmp_path / "broken.yaml"
    path.write_text(yaml.safe_dump(data))
    with pytest.raises(ValueError, match="âncora"):
        build_actor(path, tmp_path)
