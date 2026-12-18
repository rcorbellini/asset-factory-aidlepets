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
    assert (
        yaml.safe_load((ops.ROOT / ".github/ISSUE_TEMPLATE/asset.yml").read_text())[
            "body"
        ][1]["attributes"]["label"]
        == "Entrega"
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
    with zipfile.ZipFile(ops.package(folder, ops.parse(BODY), tmp_path)) as z:
        assert sorted(z.namelist()) == ["manifest.json", "pedido.json"]
        assert b"privado" not in z.read("manifest.json")
