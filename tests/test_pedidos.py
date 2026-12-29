"""A porta dos pedidos: os formulários, quem pode pedir e o que é recusado. Sem placa e sem rede."""

import json
import zipfile

import pytest
import yaml
from PIL import Image, ImageDraw

import pedidos as p
import tipos

URL = "https://github.com/user-attachments/assets/00000000-0000-0000-0000-000000000000"
FORMS = sorted((p.ROOT / ".github/ISSUE_TEMPLATE").glob("[0-9]*.yml"))


def corpo(**campos):
    return "\n\n".join(f"### {k}\n\n{v or '_No response_'}" for k, v in campos.items())


def item(**mais):
    return corpo(**{"O que é": "Comida", "Como é": "Uma maçã vermelha com uma folha", "Quantas propostas": "2", **mais})


def rotulos(form):
    return [b["attributes"]["label"] for b in form["body"] if b["type"] != "markdown"]


def opcoes(form, nome):
    return next(b for b in form["body"] if b["attributes"].get("label") == nome)["attributes"]["options"]


@pytest.mark.parametrize("arquivo", FORMS, ids=lambda f: f.stem)
def test_o_formulario_e_o_porteiro_falam_a_mesma_lingua(arquivo):
    form = yaml.safe_load(arquivo.read_text())
    titulo = form["title"].strip()
    assert titulo in p.TITULOS
    fluxo = (p.ROOT / ".github/workflows/pedido.yml").read_text()
    assert f"'{titulo}'" in fluxo
    campo = fluxo.split(f"'{titulo}'")[1].split("'### ")[1].split("'")[0]
    assert any(r.startswith(campo) for r in rotulos(form))  # o rótulo que o fluxo procura existe no formulário
    fonte = (p.ROOT / "pedidos.py").read_text()
    for r in rotulos(form):
        assert f'"{r}"' in fonte, r  # nenhum campo é ignorado


def test_as_listas_do_formulario_sao_as_dos_moldes():
    f = {a.stem[2:]: yaml.safe_load(a.read_text()) for a in FORMS}
    assert opcoes(f["pintura"], "O que é") == list(tipos.TIPOS)
    assert opcoes(f["pintura"], "De onde é") == list(tipos.TRACOS)
    assert opcoes(f["pintura"], "Cor do fundo")[1:] == list(tipos.FUNDOS)
    assert opcoes(f["cenario"], "Lugar") == [*tipos.LUGARES, tipos.NOVO]


def test_toda_referencia_existe():
    for k in tipos.TRACOS.values():
        assert (p.ROOT / "estilo" / f"{k}.png").exists()
    for k in tipos.LUGARES.values():
        assert Image.open(p.ROOT / "estilo" / "lugares" / f"{k}.webp").size == (752, 1200)


def test_le_os_tres():
    t = p.le("[Pintura] maçã", item(**{"Referência nossa": f'<img src="{URL}" />'}))
    assert (t["tipo"], t["traco"], t["sementes"], t["anexo"]) == ("Comida", "praca", [1, 2], URL)
    t = p.le("[Variar] maçã", corpo(**{"Pedido de onde ela veio": "#40", "Semente escolhida": "2", "O que muda": "agora mordida", "Primeira semente": "9"}))
    assert (t["pedido"], t["semente"], t["sementes"]) == (40, 2, [9, 10, 11, 12])
    t = p.le("[Cenário] rancho", corpo(**{"Lugar": "Rancho", "O que muda, ou como é": "outono, com folhas no chão"}))
    assert t["lugar"] == "rancho"
    assert p.le("[Cenário] x", corpo(**{"Lugar": tipos.NOVO, "O que muda, ou como é": "um farol na pedra"}))["lugar"] is None


@pytest.mark.parametrize(
    "titulo, texto",
    [
        ("[Pintura] x", item(**{"O que é": "../../etc"})),
        ("[Pintura] x", item(**{"Como é": "curto"})),
        ("[Pintura] x", item(**{"Como é": "a" * 2001})),
        ("[Pintura] x", item(**{"Quantas propostas": "9"})),
        ("[Pintura] x", item(**{"Primeira semente": "1; rm -rf ~"})),
        ("[Pintura] x", item(**{"Referência nossa": "http://localhost:8001/"})),
        ("[Pintura] x", item(**{"Referência nossa": URL + ".outro"})),
        ("[Pintura] x", item() + "\n\n### Como é\n\nde novo, repetido"),
        ("[Cenário] x", corpo(**{"Lugar": "Marte", "O que muda, ou como é": "poeira vermelha"})),
        ("[Variar] x", corpo(**{"O que muda": "agora ela pula"})),
        ("[Variar] x", corpo(**{"Pedido de onde ela veio": "../4", "Semente escolhida": "2", "O que muda": "agora pula"})),
        ("[Variar] x", corpo(**{"Pedido de onde ela veio": "4", "Semente escolhida": "2", "Ou uma imagem nossa": URL, "O que muda": "agora pula"})),
        ("[Outro] x", item()),
    ],
)
def test_recusa_dizendo_o_que_corrigir(titulo, texto):
    with pytest.raises(p.Recusa):
        p.le(titulo, texto)


def test_so_o_dono_pede():
    issue = {"user": {"id": p.OWNER}, "state": "open", "title": "[Pintura] maçã"}
    assert p.permitido(issue)
    for mais in ({"user": {"id": 1}}, {"state": "closed"}, {"title": "[Personagem] x"}, {"pull_request": {}}):
        assert not p.permitido(issue | mais)


def pintura_falsa(path, cor="#c22a22"):
    im = Image.new("RGB", (512, 512), "#e8d2c0")
    ImageDraw.Draw(im).ellipse((110, 110, 400, 400), fill=cor, outline="#301010", width=10)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


@pytest.fixture
def fabrica(tmp_path, monkeypatch):
    """o pedido inteiro sem a placa: o pintor entrega uma bola, e o GitHub anota o que recebeu"""
    chamadas = []

    def pinta(t, pasta):
        saida = [pasta / "pinturas" / f"arte_{s}.png" for s in t["sementes"]]
        for f in saida:
            pintura_falsa(f)
        return saida

    monkeypatch.setattr(p, "ENTREGAS", tmp_path)
    monkeypatch.setattr(p.monta, "__defaults__", (tmp_path,))
    monkeypatch.setattr(p, "pinta", pinta)
    monkeypatch.setattr(p, "gh", lambda *a: chamadas.append(a) or "")
    monkeypatch.setattr(p.subprocess, "run", lambda *a, **k: type("R", (), {"returncode": 1})())
    return tmp_path, chamadas


def test_do_pedido_a_entrega(fabrica, monkeypatch):
    pasta, chamadas = fabrica
    issue = {"number": 40, "user": {"id": p.OWNER}, "state": "open", "title": "[Pintura] maçã", "body": item(), "labels": [{"name": "asset-fila"}]}
    feito = []
    monkeypatch.setattr(p, "api", lambda path, *a: feito.append((path, a)) or json.dumps(issue))
    p.processa(issue)
    texto = " ".join(str(x) for x in feito)
    assert "**Pronto.**" in texto and "labels[]=asset-pronto" in texto and "asset-erro" not in texto
    assert ("release", "create") == chamadas[0][:2]
    entrega = next((pasta / "40").iterdir())
    nomes = zipfile.ZipFile(entrega / "pinturas.zip").namelist()
    assert {"pintura-1.png", "recortada-2.png", "no-jogo-1.png", "pedido.json"} <= set(nomes)
    assert Image.open(entrega / "no-jogo-1.png").size == (48, 48)
    canto = Image.open(entrega / "recortada-1.png")
    assert canto.getpixel((5, 5))[3] == 0 and canto.getpixel((250, 250))[3] == 255  # o fundo saiu e a coisa ficou
    # a variação parte da pintura entregue, e guarda o tipo dela
    v = p.le("[Variar] maçã", corpo(**{"Pedido de onde ela veio": "40", "Semente escolhida": "2", "O que muda": "agora mordida", "Quantas propostas": "1"}))
    onde, _ = p.gera(41, v)
    assert v["tipo"] == "Comida" and (onde / "no-jogo-1.png").exists()
    with pytest.raises(p.Recusa):
        p.gera(42, dict(v, semente=7))


def test_o_pedido_que_mudou_no_meio_nao_sai(fabrica, monkeypatch):
    issue = {"number": 43, "user": {"id": p.OWNER}, "state": "open", "title": "[Pintura] maçã", "body": item(), "labels": [{"name": "asset-fila"}]}
    feito = []
    monkeypatch.setattr(p, "api", lambda path, *a: feito.append(a) or json.dumps(issue | {"body": "outro"}))
    p.processa(issue)
    assert not fabrica[1] and "asset-erro" in str(feito)
