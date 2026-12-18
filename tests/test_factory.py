import json
from types import SimpleNamespace

import numpy as np
import pytest
import yaml
from fastapi.testclient import TestClient
from PIL import Image

import api
import asset_factory as af


def test_grid():
    cfg = {"grid": [3, 2], "cell": 5, "scale": 4, "palette": "reference", "mask": True}
    ref = Image.new("RGBA", (3, 2), "green")
    ref.putpixel((2, 1), (0, 0, 0, 0))
    native, canvas = af.prepare(ref, cfg)
    assert canvas.size == (16, 16)
    canvas.putpixel((2, 2), (255, 0, 0))
    out = af.snap(canvas, native, cfg)
    assert np.array_equal(np.array(out)[:, :, 3], np.array(ref)[:, :, 3])
    assert set(out.convert("RGB").get_flattened_data()) == {(0, 128, 0)}
    cfg.update(palette="none", mask=False)
    canvas.paste((190, 12, 33), (5, 0, 10, 5))
    assert af.snap(canvas, native, cfg).getpixel((1, 0)) == (190, 12, 33)


def test_replay(tmp_path, monkeypatch):
    ref = tmp_path / "ref.png"
    Image.new("RGBA", (4, 4), "blue").save(ref)
    cfg = yaml.safe_load((af.ROOT / "profiles/praca.yaml").read_text())
    cfg.update(
        reference="ref.png",
        workflow=str(af.ROOT / "workflows/img2img-v1.json"),
        grid=[4, 4],
        cell=4,
    )
    profile = tmp_path / "test.yaml"
    profile.write_text(yaml.safe_dump(cfg))
    monkeypatch.setattr(af, "versions", lambda cfg: {"model": "a"})
    monkeypatch.setattr(
        af,
        "request",
        lambda *args, **kwargs: SimpleNamespace(json=lambda: {"name": "ref.png"}),
    )

    def fake(graph, output):
        Image.new("RGB", (16, 16), "blue").save(output)
        return "job"

    monkeypatch.setattr(af, "infer", fake)
    folder = af.generate(profile, "oi", 8, 2, output=tmp_path)
    ref.unlink()
    copy = af.replay(folder, tmp_path)
    assert (copy / "sheet.png").is_file()
    for seed in (8, 9):
        dest = copy / str(seed)
        assert (
            json.loads((dest / "prompt.json").read_text())["7"]["inputs"]["seed"]
            == seed
        )
        native = np.array(Image.open(dest / "native.png"))
        assert np.array_equal(
            np.repeat(np.repeat(native, 6, 0), 6, 1),
            np.array(Image.open(dest / "export.png")),
        )
    monkeypatch.setattr(af, "versions", lambda cfg: {"model": "b"})
    with pytest.raises(ValueError, match="pesos"):
        af.replay(folder, tmp_path)
    (folder / "reference.png").write_bytes(b"x")
    with pytest.raises(ValueError, match="alterado"):
        af.replay(folder, tmp_path)


def test_api(tmp_path, monkeypatch):
    monkeypatch.setattr(api, "RUNS", tmp_path)
    client = TestClient(api.app)
    assert (
        client.post("/runs", json={"profile": "../x", "prompt": "x"}).status_code == 422
    )
    assert (
        client.post("/runs", json={"profile": "ausente", "prompt": "x"}).status_code
        == 404
    )
    with api.gpu:
        assert (
            client.post("/runs", json={"profile": "praca", "prompt": "x"}).status_code
            == 409
        )
    assert client.get("/runs/invalido/sheet.png").status_code == 404
