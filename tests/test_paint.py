import json
from pathlib import Path

import yaml
from PIL import Image
from test_layout import LAYOUT, fake_render

import asset_factory as af
import layout
import paint


def layout_folder(tmp_path):
    return layout.build_layout(LAYOUT, tmp_path, render_fn=fake_render)


def test_paint_sends_both_controls_and_the_brief(tmp_path):
    folder = layout_folder(tmp_path)
    seen = {}

    def fake_generate(profile, prompt, seed, count, output):
        cfg = yaml.safe_load(Path(profile).read_text())
        seen.update(cfg=cfg, prompt=prompt, seed=seed, count=count)
        for key in ("reference",):
            assert (Path(profile).parent / cfg[key]).exists()
        for spec in cfg["controls"].values():
            assert (Path(profile).parent / spec["image"]).exists()
        run = Path(output) / "run"
        for n in range(seed, seed + count):
            (run / str(n)).mkdir(parents=True)
            Image.new("RGB", (752, 1200), (200, 210, 220)).save(
                run / str(n) / "original.png"
            )
            Image.new("RGB", (376, 600), (200, 210, 220)).save(
                run / str(n) / "native.png"
            )
        Image.new("RGB", (10, 10)).save(run / "sheet.png")
        return run

    run = paint.paint_layout(folder, seed=5, count=2, generate=fake_generate)
    cfg = seen["cfg"]
    assert cfg["workflow"].endswith("controlnet-v1.json") and cfg["palette"] == "none"
    assert (
        cfg["controls"]["depth"]["model"] == paint.DEPTH
        and cfg["controls"]["lineart"]["model"] == paint.LINEART
    )
    assert (
        "alpine mountain clearing" in seen["prompt"] and "characters" in cfg["negative"]
    )
    # Os pinheiros entram no prompt como copas vistas de cima, e a pintura guarda as cores da estrutura.
    assert paint.KIND_WORDS["pine"] in seen["prompt"] and "stream" in seen["prompt"]
    assert cfg["denoise"] == paint.CHANGE["medio"] < 0.9
    assert (folder / "pico-neve-pinturas.png").exists()
    guide = paint.use_painting(folder, run, 6)
    assert Image.open(guide).size == (376, 600)
    profile = yaml.safe_load((folder / "profiles/pico-neve.yaml").read_text())
    assert profile["reference"] == "../art/pico-neve/pintura.png"
    scene = yaml.safe_load((folder / "scenes/pico-neve.yaml").read_text())
    assert (
        scene["piece_style"].startswith("hand painted game sprite") and scene["assets"]
    )


def test_workflow_uses_only_native_nodes_and_every_parameter_exists():
    graph = json.loads((af.ROOT / "workflows/controlnet-v1.json").read_text())
    native = {
        "CheckpointLoaderSimple",
        "LoraLoader",
        "LoadImage",
        "VAEEncode",
        "CLIPTextEncode",
        "ControlNetLoader",
        "ControlNetApplyAdvanced",
        "KSampler",
        "VAEDecode",
        "PreviewImage",
    }
    assert {node["class_type"] for node in graph.values()} <= native
    profile, _ = paint.settings("pico-neve", "snowy peak")
    params = dict(profile, seed=1, image="x", positive="p")
    for name, spec in profile["controls"].items():
        params |= {
            f"{name}_image": "x",
            f"{name}_model": spec["model"],
            f"{name}_strength": 1,
            f"{name}_end": 1,
        }
    rendered = af.render(graph, params)
    flat = json.dumps(rendered)
    assert '"$' not in flat
    assert rendered["7"]["inputs"]["positive"] == ["15", 0] and rendered["15"][
        "inputs"
    ]["positive"] == ["12", 0]


def test_generate_uploads_and_freezes_the_control_maps(tmp_path, monkeypatch):
    folder = layout_folder(tmp_path)
    profile, _ = paint.settings("pico-neve", "snowy peak")
    path = folder / "profiles/pico-neve-pintura.yaml"
    path.write_text(yaml.safe_dump(profile))
    uploads, graphs = [], []

    class Reply:
        def __init__(self, name):
            self.name = name

        def json(self):
            return {"name": self.name}

    def fake_request(method, route, **kwargs):
        name = kwargs["files"]["image"][0]
        uploads.append(name)
        return Reply(name)

    def fake_infer(graph, output):
        graphs.append(graph)
        Image.new("RGB", (752, 1200), (180, 190, 200)).save(output)
        return "job"

    monkeypatch.setattr(af, "versions", lambda cfg: {"fake": True})
    monkeypatch.setattr(af, "request", fake_request)
    monkeypatch.setattr(af, "infer", fake_infer)
    run = af.generate(path, "snowy peak", 3, 1, output=tmp_path / "out")
    assert len(uploads) == 3
    meta = json.loads((run / "manifest.json").read_text())
    assert {"control-depth.png", "control-lineart.png"} <= set(meta["hashes"])
    frozen = yaml.safe_load((run / "profile.yaml").read_text())
    assert frozen["controls"]["depth"]["image"] == "control-depth.png"
    assert Image.open(run / "control-depth.png").size == (752, 1200)
    node = graphs[0]["12"]["inputs"]
    assert (
        node["strength"] == 0.8
        and node["image"] == ["11", 0]
        and graphs[0]["11"]["inputs"]["image"] in uploads
    )
    assert Image.open(run / "3/native.png").size == (376, 600)
