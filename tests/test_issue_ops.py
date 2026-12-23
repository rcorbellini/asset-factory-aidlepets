import io
import json
import zipfile

import pytest
import yaml
from PIL import Image

import issue_ops as ops

BODY = """### Entrega

Imagem

### Perfil

Praia

### Descrição

pink seashell

### Referência

_No response_

### Seed

813

### Candidatos

1
"""
URL = "https://github.com/user-attachments/assets/00000000-0000-0000-0000-000000000000"


def test_form():
    assert ops.parse(BODY)["seed"] == 813
    assert (
        ops.parse(
            BODY.replace("_No response_", f'<img src="{URL}" />').replace(
                "pink seashell", ""
            )
        )["url"]
        == URL
    )
    assert ops.parse(BODY.replace("_No response_", f"![Image]({URL})"))["url"] == URL
    assert ops.parse(BODY)["mode"] == "peca"


def labels(name):
    form = yaml.safe_load((ops.ROOT / ".github/ISSUE_TEMPLATE" / name).read_text())
    return form, [
        x["attributes"]["label"] for x in form["body"] if x["type"] != "markdown"
    ]


def test_each_template_matches_its_parser():
    character, fields = labels("1-personagem.yml")
    assert character["title"].strip() in ops.PREFIXES
    assert fields == [
        "Animação",
        "Nome da espécie",
        "Fase",
        "Corpo",
        "Elemento",
        "Referência",
        "Recorte",
    ]
    scene, fields = labels("2-cenario.yml")
    assert scene["title"].strip() in ops.PREFIXES and fields == [
        "Cenário",
        "Terreno",
        "Seed",
    ]
    piece, fields = labels("4-peca.yml")
    assert piece["title"].strip() in ops.PREFIXES
    assert fields == [
        "Tipo de peça",
        "Estilo",
        "Descrição",
        "Referência",
        "Seed",
        "Candidatos",
    ]
    kinds = next(x for x in piece["body"] if x.get("id") == "kind")["attributes"][
        "options"
    ]
    assert [ops.PIECES[k] for k in kinds] == list(ops.spec.PIECES)
    bodies = next(x for x in character["body"] if x.get("id") == "body")["attributes"][
        "options"
    ]
    assert tuple(ops.BODIES[b] for b in bodies) == ops.spec.BODIES
    elements = next(x for x in character["body"] if x.get("id") == "element")[
        "attributes"
    ]["options"]
    assert tuple(ops.ELEMENTS[e] for e in elements) == ops.spec.ELEMENTS


CHARACTER = f"""### Nome da espécie

golem-de-brasa

### Fase

Adulto

### Corpo

Golem

### Elemento

Brasa

### Referência

![golem]({URL})

### Recorte

730, 35, 975, 272
"""


def test_character_form():
    job = ops.parse(CHARACTER)
    assert job == {
        "mode": "personagem",
        "name": "golem-de-brasa",
        "stage": "adulto",
        "body": "golem",
        "element": "brasa",
        "crop": (730, 35, 975, 272),
        "url": URL,
        "seed": 0,
        "count": 1,
    }
    assert (
        ops.parse(CHARACTER.replace("730, 35, 975, 272", "_No response_"))["crop"]
        is None
    )


@pytest.mark.parametrize(
    "body",
    [
        CHARACTER.replace(f"![golem]({URL})", "_No response_"),
        CHARACTER.replace("golem-de-brasa", "Golem de Brasa"),
        CHARACTER.replace("Golem\n", "Dragão\n"),
        CHARACTER.replace("730, 35, 975, 272", "730, 35"),
    ],
)
def test_invalid_character_form(body):
    with pytest.raises(ValueError):
        ops.parse(body)


def test_scene_and_piece_forms():
    scene = ops.parse(
        "### Cenário\n\nBosque\n\n### Terreno\n\n_No response_\n\n### Seed\n\n722\n"
    )
    assert (scene["mode"], scene["profile"], scene["seed"]) == (
        "cenario",
        "bosque",
        722,
    )
    piece = ops.parse(
        "### Tipo de peça\n\nComida (12×12)\n\n### Estilo\n\nPraia\n\n### Descrição\n\na red apple\n\n"
        "### Referência\n\n_No response_\n\n### Seed\n\n9\n\n### Candidatos\n\n2\n"
    )
    assert (piece["mode"], piece["kind"], piece["count"]) == ("peca", "comida", 2)
    with pytest.raises(ValueError):
        ops.parse(
            "### Tipo de peça\n\nEspada\n\n### Estilo\n\nPraia\n\n### Descrição\n\nx\n"
        )


@pytest.mark.parametrize(
    "body",
    [
        BODY.replace("pink seashell", ""),
        BODY.replace("813", "-1"),
        BODY.replace("Praia", "../bosque"),
        BODY.replace("_No response_", "http://localhost:8188/"),
        BODY.replace("_No response_", URL + ".other"),
        BODY + "\n### Seed\n7",
    ],
)
def test_invalid_form(body):
    with pytest.raises(ValueError):
        ops.parse(body)


def test_access():
    issue = {"user": {"id": ops.OWNER}, "state": "open", "title": "[Asset] teste"}
    assert ops.allowed(issue)
    for prefix in ("[Personagem] golem", "[Cenário] praia", "[Peça] concha"):
        assert ops.allowed(dict(issue, title=prefix))
    assert not ops.allowed(dict(issue, title="Ideia solta"))
    assert not ops.allowed(dict(issue, user={"id": 123}))
    assert not ops.allowed(dict(issue, pull_request={}))
    assert not ops.allowed(dict(issue, state="closed"))


def test_download(monkeypatch):
    data = io.BytesIO()
    Image.new("RGBA", (12, 12), "blue").save(data, "PNG")

    class Reply:
        is_redirect = False

        def __init__(self):
            self.headers = {"Location": "http://127.0.0.1/"}

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def raise_for_status(self):
            pass

        def iter_content(self, size):
            yield data.getvalue()

    monkeypatch.setattr(ops.requests, "get", lambda *args, **kwargs: Reply())
    assert ops.download(URL).size == (12, 12)
    Reply.is_redirect = True
    with pytest.raises(ValueError):
        ops.download(URL)


def test_archive(tmp_path):
    folder = tmp_path / "job"
    folder.mkdir()
    (folder / "sources").mkdir()
    (folder / "sources" / "private.png").write_bytes(b"123")
    (folder / "manifest.json").write_text(
        json.dumps({"environment": {"system": {"argv": ["privado"]}}})
    )
    kit = folder / "kit"
    kit.mkdir()
    original = '{"nome":"Mineração"}\n'.encode()
    (kit / "manifest.json").write_bytes(original)
    with zipfile.ZipFile(ops.package(folder, ops.parse(BODY), tmp_path)) as z:
        assert z.read("kit/manifest.json") == original
        assert sorted(z.namelist()) == [
            "kit/manifest.json",
            "manifest.json",
            "pedido.json",
        ]
        assert b"privado" not in z.read("manifest.json")


def test_decoder_and_latent():
    graph = json.loads((ops.ROOT / "workflows/text2img-v1.json").read_text())
    assert graph["8"]["inputs"] == {"samples": ["7", 0], "vae": ["1", 2]}
    assert graph["4"]["class_type"] == "EmptyLatentImage"
    assert graph["7"]["inputs"]["latent_image"] == ["4", 0]


def test_cutout_keeps_enclosed_background():
    image = Image.new("RGB", (24, 24), "white")
    image.paste("black", (5, 5, 19, 19))
    image.paste("white", (7, 7, 17, 17))
    result = ops.cutout(image)
    assert result.getpixel((0, 0))[3] == 0
    assert result.getpixel((10, 10))[3] == 255
    image.paste("red", (0, 0, 24, 2))
    assert ops.cutout(image) is None


class Shell:
    """Finge o git, o uv e o systemctl. Guarda cada comando na ordem."""

    def __init__(self, branch="main", dirty="", old="a" * 40, new="b" * 40, fail=()):
        self.calls = []
        self.out = {
            "--abbrev-ref": branch,
            "--porcelain": dirty,
            "HEAD": old,
            "origin/main": new,
        }
        self.fail = fail

    def __call__(self, args, **kwargs):
        self.calls.append(args)
        if any(word in args for word in self.fail):
            raise ops.subprocess.CalledProcessError(1, args)
        key = next((a for a in args if a in self.out), None)
        out = self.out[key] if key else ("- bbbbbbb Muda algo" if "log" in args else "")
        return ops.subprocess.CompletedProcess(args, 0, out, "")


def test_update_form_and_template():
    form, fields = labels("5-atualizar.yml")
    assert form["title"].startswith("[Atualizar]") and fields == ["Commit esperado"]
    assert ops.parse("### Commit esperado\n\n_No response_\n")["mode"] == "atualizar"
    assert ops.parse("### Commit esperado\n\nDE79F1C\n")["expected"] == "de79f1c"
    with pytest.raises(ValueError):
        ops.parse("### Commit esperado\n\nmain; rm -rf /\n")


def test_update_moves_forward_and_restarts_the_timer(monkeypatch):
    monkeypatch.setattr(ops, "_uv", lambda: "uv")
    shell = Shell()
    message = ops.update_factory("bbbbbbb", run=shell)
    assert "atualizada" in message and "bbbbbbb Muda algo" in message
    flat = [" ".join(c) for c in shell.calls]
    assert flat.index("git merge --ff-only --quiet " + "b" * 40) < flat.index(
        "uv sync --frozen"
    )
    assert flat[-1] == "systemctl --user restart asset-factory.timer"
    assert not any("reset" in c for c in flat)


@pytest.mark.parametrize(
    "shell, expected",
    [
        (Shell(branch="outra"), ""),
        (Shell(dirty=" M issue_ops.py"), ""),
        (Shell(), "cccccc"),
        (Shell(fail=("--is-ancestor",)), ""),
    ],
)
def test_update_refuses_before_touching_the_checkout(monkeypatch, shell, expected):
    monkeypatch.setattr(ops, "_uv", lambda: "uv")
    with pytest.raises(ops.UpdateRefused):
        ops.update_factory(expected, run=shell)
    assert not any("merge" in c and "--ff-only" in c for c in shell.calls)
    assert not any("systemctl" in c for c in shell.calls)


def test_update_rolls_back_when_the_tests_fail(monkeypatch):
    monkeypatch.setattr(ops, "_uv", lambda: "uv")
    shell = Shell(fail=("pytest",))
    with pytest.raises(ops.UpdateRefused, match="voltou"):
        ops.update_factory(run=shell)
    flat = [" ".join(c) for c in shell.calls]
    assert "git reset --hard --quiet " + "a" * 40 in flat
    assert not any("systemctl" in c for c in flat)


def test_update_says_when_nothing_changed(monkeypatch):
    monkeypatch.setattr(ops, "_uv", lambda: "uv")
    assert "Já estava" in ops.update_factory(run=Shell(new="a" * 40))


def test_new_scene_form():
    form, fields = labels("3-cenario-novo.yml")
    assert form["title"].strip() in ops.PREFIXES and fields == [
        "Nome do cenário",
        "Descrição",
        "Referência",
        "Quanto mudar",
        "Seed",
    ]
    options = next(x for x in form["body"] if x.get("id") == "change")["attributes"][
        "options"
    ]
    assert [ops.CHANGES[o] for o in options] == [0.0, 0.35, 0.55, 0.75]
    body = (
        "### Nome do cenário\n\npico-neve\n\n### Estilo\n\nsnowy mountain peak with pines\n\n"
        f"### Referência\n\n![pico]({URL})\n\n### Seed\n\n813\n"
    )
    job = ops.parse(body)
    assert (job["mode"], job["name"], job["url"]) == ("cenario-novo", "pico-neve", URL)
    assert job["change"] == 0.55
    brief = (
        "Create a snowy alpine clearing. " * 60
        + "\n\nOutput requirements:\n\n- No characters.\n"
    )
    new = (
        f"### Nome do cenário\n\npico-neve\n\n### Descrição\n\n{brief}\n\n### Referência\n\n![pico]({URL})\n\n"
        "### Quanto mudar\n\nMuito: usa a referência só como composição\n\n### Seed\n\n9\n"
    )
    job = ops.parse(new)
    assert job["change"] == 0.75 and len(job["style"]) > 1500
    for bad in (
        body.replace("pico-neve", "praia"),
        body.replace(f"![pico]({URL})", "_No response_"),
        body.replace("snowy mountain peak with pines", "neve"),
    ):
        with pytest.raises(ValueError):
            ops.parse(bad)


def test_mino_form():
    body = (
        CHARACTER.replace("Golem", "Bolota")
        .replace("Brasa", "Rocha")
        .replace("Adulto", "Veterano")
    )
    body += "\n### Animação\n\nRedesenhar como Mino"
    assert ops.parse(body)["rig"] == "mino"
    with pytest.raises(ValueError, match="Rocha"):
        ops.parse(body.replace("Rocha", "Maré"))
    with pytest.raises(ValueError, match="inteira"):
        ops.parse(body.replace("Redesenhar como Mino", "Prancha articulada"))


def test_breu_form():
    body = (
        CHARACTER.replace("Brasa", "Sombra") + "\n### Animação\n\nRedesenhar como Breu"
    )
    assert ops.parse(body)["rig"] == "breu"
    for old, new in [("Sombra", "Brasa"), ("Golem", "Bolota"), ("Adulto", "Veterano")]:
        with pytest.raises(ValueError, match="Breu"):
            ops.parse(body.replace(old, new))


def test_sprout_form():
    body = (
        CHARACTER.replace("Brasa", "Folha").replace("Golem", "Bolota")
        + "\n### Animação\n\nRedesenhar como Brotinho"
    )
    assert ops.parse(body)["rig"] == "brotinho"
    for old, new in [("Folha", "Brasa"), ("Bolota", "Golem"), ("Adulto", "Veterano")]:
        with pytest.raises(ValueError, match="Brotinho"):
            ops.parse(body.replace(old, new))
