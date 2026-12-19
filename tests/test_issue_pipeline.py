"""Os pedidos que levam a pipeline de cenários para a fila: Instalar, Cenário 3D e Escolher pintura."""

import json

import pytest
import yaml
from PIL import Image

import issue_ops as ops
import layout
import paint


def labels(name):
    form = yaml.safe_load((ops.ROOT / ".github/ISSUE_TEMPLATE" / name).read_text())
    fields = [x for x in form["body"] if x["type"] != "markdown"]
    return form, fields


def body(**values):
    return "".join(f"### {k}\n\n{v or '_No response_'}\n\n" for k, v in values.items())


def scene_body(**changes):
    values = {
        "Nome do layout": "lago-teste",
        "Layout pronto": ops.READY,
        "Acabamento": "Pintura com IA: Blender e ControlNets na GPU",
        "Chão": "Grama",
        "Bordas": "Pinheiro, Arbusto",
        "Densidade das bordas": "Normal",
        "Clareira": "Média",
        "Água": "À direita",
        "Objetos na clareira": "pinheiro\nrocha 2\ncristal 130 470 0.8",
        "Descrição": "green forest clearing, mossy rocks. No text",
        "Quanto repintar": "Pouco: mantém as cores da estrutura",
        "Seed": "813",
        "Pinturas": "3",
    }
    values.update(changes)
    return body(**values)


def test_templates_match_the_parsers_and_the_queue():
    workflow = (ops.ROOT / ".github/workflows/pedido.yml").read_text()
    install, fields = labels("6-instalar.yml")
    assert install["title"].startswith("[Instalar]")
    assert [f["attributes"]["label"] for f in fields] == ["O que instalar"]
    assert tuple(fields[0]["attributes"]["options"]) == ops.INSTALLS
    scene, fields = labels("7-cenario-3d.yml")
    by_label = {f["attributes"]["label"]: f["attributes"] for f in fields}
    assert scene["title"].strip() in ops.PREFIXES
    assert list(by_label) == [
        "Nome do layout",
        "Layout pronto",
        "Acabamento",
        "Chão",
        "Bordas",
        "Densidade das bordas",
        "Clareira",
        "Água",
        "Objetos na clareira",
        "Descrição",
        "Quanto repintar",
        "Seed",
        "Pinturas",
    ]
    ready = by_label["Layout pronto"]["options"]
    assert ready[0] == ops.READY
    assert sorted(ready[1:]) == sorted(
        p.stem for p in (ops.ROOT / "layouts").glob("*.yaml")
    )
    assert set(by_label["Chão"]["options"]) == set(ops.GROUND_NAMES)
    assert set(ops.GROUND_NAMES.values()) == set(layout.GROUNDS)
    assert {x.lower() for x in by_label["Bordas"]["options"]} <= set(ops.KIND_NAMES)
    assert set(by_label["Água"]["options"]) == set(ops.WATERS)
    assert set(by_label["Clareira"]["options"]) == set(ops.CLEARINGS)
    assert set(by_label["Densidade das bordas"]["options"]) == set(ops.DENSITIES)
    assert list(by_label["Quanto repintar"]["options"]) == list(ops.REPAINTS)
    assert list(by_label["Acabamento"]["options"]) == list(ops.FINISHES)
    assert set(ops.REPAINTS.values()) == set(paint.CHANGE)
    pick, fields = labels("8-escolher-pintura.yml")
    assert pick["title"].strip() in ops.PREFIXES
    assert [f["attributes"]["label"] for f in fields] == [
        "Pedido da pintura",
        "Pintura escolhida",
        "Seed",
    ]
    for prefix, marker in (
        ("[Instalar]", "O que instalar"),
        ("[Cenário 3D]", "Nome do layout"),
        ("[Escolher pintura]", "Pintura escolhida"),
    ):
        assert prefix in ops.PREFIXES
        assert (
            f"'{prefix}') && contains(github.event.issue.body, '### {marker}')"
            in workflow
        )


def test_install_form():
    assert ops.parse(body(**{"O que instalar": ops.INSTALLS[0]}))["mode"] == "instalar"
    with pytest.raises(ValueError):
        ops.parse(body(**{"O que instalar": "bash -c rm"}))


def test_scene_form_builds_a_valid_layout():
    job = ops.parse(scene_body())
    assert job["mode"] == "cenario-3d" and job["count"] == 3 and job["seed"] == 813
    assert job["repaint"] == "pouco"
    assert ops.parse(scene_body(**{"Quanto repintar": ""}))["repaint"] == "medio"
    data = job["layout"]
    assert data["ground"] == "grass" and data["border"]["kinds"] == ["pine", "bush"]
    assert data["water"]["side"] == "right" and data["brief"].endswith("No text")
    plan = layout.expand(data)
    inner = [o for o in plan["objects"] if not o["border"]]
    assert [o["kind"] for o in inner] == ["crystal", "pine", "rock", "rock"]
    cx, cy, rx, ry = plan["clearing"]
    for o in inner:
        x, y = o["at"]
        assert ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1
        assert not layout.near(plan["stream"], x, y, 30)
    assert ops.parse(scene_body()) == job  # a mesma seed dá o mesmo layout


def test_scene_form_defaults_and_ready_layouts():
    job = ops.parse(
        scene_body(
            **{"Bordas": "", "Objetos na clareira": "", "Descrição": "", "Pinturas": ""}
        )
    )
    assert job["count"] == 3 and job["layout"]["border"]["kinds"] == ["pine", "rock"]
    assert "brief" not in job["layout"]
    ready = ops.parse(
        scene_body(
            **{
                "Layout pronto": "pico-neve",
                "Nome do layout": "pico-2",
                "Descrição": "",
            }
        )
    )
    source = yaml.safe_load((ops.ROOT / "layouts/pico-neve.yaml").read_text())
    assert (
        ready["layout"]["name"] == "pico-2"
        and ready["layout"]["seed"] == source["seed"]
    )
    assert (
        ready["layout"]["objects"] == source["objects"]
        and ready["layout"]["brief"] == source["brief"]
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"Nome do layout": "Pico Neve"},
        {"Layout pronto": "../segredo"},
        {"Chão": "Lava"},
        {"Bordas": "Pinheiro, Casa"},
        {"Objetos na clareira": "casa 2"},
        {"Objetos na clareira": "rocha 999 10"},
        {"Objetos na clareira": "rocha 9"},
        {"Objetos na clareira": "rocha; rm -rf /"},
        {"Pinturas": "9"},
        {"Seed": "abc"},
        {"Descrição": "x" * 4001},
        {"Quanto repintar": "Tudo"},
    ],
)
def test_invalid_scene_form(changes):
    with pytest.raises(ValueError):
        ops.parse(scene_body(**changes))


def test_pick_form():
    job = ops.parse(
        body(**{"Pedido da pintura": "#18", "Pintura escolhida": "814", "Seed": ""})
    )
    assert job == {
        "mode": "escolher-pintura",
        "issue": 18,
        "chosen": 814,
        "seed": 813,
        "count": 1,
        "url": None,
    }
    with pytest.raises(ValueError):
        ops.parse(body(**{"Pedido da pintura": "../x", "Pintura escolhida": "814"}))


class Shell:
    def __init__(self, fail=None):
        self.calls, self.fail = [], fail

    def __call__(self, args, **kwargs):
        self.calls.append(" ".join(args))
        if self.fail and self.fail in args:
            raise ops.subprocess.CalledProcessError(1, args)
        out = "4.2.0" if "-c" in args else ""
        return ops.subprocess.CompletedProcess(args, 0, out, "")


def test_install_runs_only_the_fixed_commands(monkeypatch, tmp_path):
    monkeypatch.setattr(ops, "_uv", lambda: "uv")
    monkeypatch.setattr(ops, "ROOT", tmp_path)
    (tmp_path / "runtime").mkdir()
    (tmp_path / "runtime/controlnet.lock").write_text("abc depth.safetensors 123\n")
    shell = Shell()
    message = ops.install_extras(run=shell)
    assert shell.calls == [
        "uv venv --allow-existing runtime/blender --python 3.11",
        "uv pip install --python runtime/blender/bin/python --require-hashes -r blender.lock",
        "runtime/blender/bin/python -c import bpy; print(bpy.app.version_string)",
        "bash scripts/controlnet.sh",
    ]
    assert "Blender 4.2.0" in message and "abc depth.safetensors 123" in message
    (tmp_path / "controlnet.lock").write_text("x")
    assert "versionado" in ops.install_extras(run=Shell())


def test_install_says_where_it_stopped(monkeypatch):
    monkeypatch.setattr(ops, "_uv", lambda: "uv")
    with pytest.raises(
        ops.UpdateRefused, match="baixar os ControlNets.*conferir o Blender"
    ):
        ops.install_extras(run=Shell(fail="scripts/controlnet.sh"))


def test_scene_order_needs_the_install(monkeypatch, tmp_path):
    monkeypatch.setattr(ops, "ROOT", tmp_path)
    monkeypatch.setenv("ASSET_BLENDER_PYTHON", str(tmp_path / "sem-blender"))
    job = ops.parse(scene_body())
    with pytest.raises(
        ValueError, match="Para o Cenário 3D falta o Blender e os ControlNets"
    ):
        ops.generate(job, tmp_path)


def test_scene_order_and_pick(monkeypatch, tmp_path):
    import contextlib

    blender = tmp_path / "python"
    blender.write_text("")
    monkeypatch.setenv("ASSET_BLENDER_PYTHON", str(blender))
    models = tmp_path / "runtime/ComfyUI/models/controlnet"
    models.mkdir(parents=True)
    for name in (paint.DEPTH, paint.LINEART):
        (models / name).write_text("")
    monkeypatch.setattr(ops, "ROOT", tmp_path)
    monkeypatch.setattr(ops, "comfy", contextlib.nullcontext)
    assert ops.missing_extras() == []

    def fake_build(path, output):
        data = yaml.safe_load(path.read_text())
        folder = output / "layout-20261219-000000-abcd1234"
        for sub in ("controle", f"art/{data['name']}", "profiles", "scenes"):
            (folder / sub).mkdir(parents=True)
        for extra in ("mapas", "marcado"):
            Image.new("RGB", (4, 4)).save(folder / f"{data['name']}-{extra}.png")
        return folder

    def fake_paint(folder, brief, seed, count, change):
        assert change == paint.CHANGE["pouco"]
        run = folder / "pinturas" / "20261219-000001"
        run.mkdir(parents=True)
        return run

    monkeypatch.setattr(layout, "build_layout", fake_build)
    monkeypatch.setattr(paint, "paint_layout", fake_paint)
    job = ops.parse(scene_body()) | {"issue": 18}
    folder, preview, extras, note = ops.generate(job, tmp_path)
    assert preview == "lago-teste-pinturas.png"
    assert extras == ["lago-teste-mapas.png", "lago-teste-marcado.png"]
    assert "813, 814, 815" in note and "#18" in note
    assert (
        json.loads((tmp_path / "runs/pedidos/18.json").read_text())["folder"]
        == folder.name
    )

    chosen = []
    monkeypatch.setattr(
        paint, "use_painting", lambda f, r, s: chosen.append((f, r.name, s))
    )

    def fake_bundle(f, seed, output):
        out = output / "cena-1"
        out.mkdir()
        return out

    monkeypatch.setattr(paint, "build", fake_bundle)
    pick = ops.parse(
        body(**{"Pedido da pintura": "18", "Pintura escolhida": "814", "Seed": "9"})
    )
    bundle, preview, extras, note = ops.generate(pick, tmp_path)
    assert chosen == [(folder, "20261219-000001", 814)] and preview == "preview.png"
    assert (bundle / "estrutura/lago-teste-mapas.png").exists()
    assert (bundle / "estrutura/scenes").is_dir()
    with pytest.raises(ValueError, match="Não achei a pintura do pedido #19"):
        ops.generate(pick | {"issue": 19}, tmp_path)


def test_delivery_comment_shows_every_image(monkeypatch, tmp_path):
    folder = tmp_path / "layout-x"
    folder.mkdir()
    for name in ("p.png", "m.png"):
        Image.new("RGB", (4, 4)).save(folder / name)
    monkeypatch.setattr(
        ops, "generate", lambda job, stage: (folder, "p.png", ["m.png"], "Nota.")
    )
    calls = []

    def gh(*args):
        calls.append(args)
        if args[0] == "api" and args[1].endswith("issues/18") and len(args) == 2:
            return json.dumps(issue)
        return ""

    monkeypatch.setattr(ops, "gh", gh)
    issue = {
        "number": 18,
        "user": {"id": ops.OWNER},
        "state": "open",
        "title": "[Cenário 3D] lago",
        "labels": [{"name": "asset-fila"}],
        "body": scene_body(),
    }
    ops.process(issue)
    release = next(c for c in calls if c[0] == "release")
    assert str(folder / "m.png") in release
    text = next(c[-1] for c in calls if c[-1].startswith("body=**Geração"))
    assert "Nota." in text and "![m.png](" in text


def test_scene_form_with_family_pieces(monkeypatch, tmp_path):
    kit = scene_body(
        **{
            "Acabamento": "",
            "Layout pronto": "pico-neve",
            "Nome do layout": "pico-kit",
        }
    )
    job = ops.parse(kit)
    assert job["finish"] == "pecas"
    with pytest.raises(ValueError, match="neve ou de grama"):
        ops.parse(scene_body(Acabamento="", Chão="Areia", Água="Sem água"))
    with pytest.raises(ValueError, match="Confira o acabamento"):
        ops.parse(scene_body(Acabamento="Outro"))
    monkeypatch.setattr(ops, "ROOT", tmp_path)
    # Sem Blender e sem ControlNets: a montagem não precisa deles.
    monkeypatch.setenv("ASSET_BLENDER_PYTHON", str(tmp_path / "sem-blender"))
    folder, preview, extras, note = ops.generate(job | {"issue": 30}, tmp_path)
    assert preview == "pico-kit-comparacao.png" and (folder / preview).exists()
    assert extras == ["preview.png"] and (folder / "bundle/bundle.json").exists()
    assert "Bosque" in note
