"""A fila de pedidos do GitHub. Só lê os campos do formulário: nada que vem de uma issue vira código, comando ou caminho.

O temporizador (`scripts/instalar-fila.sh`) roda este arquivo, que pega um pedido, pinta, publica a entrega e responde na issue."""

import hashlib
import io
import json
import re
import subprocess
import zipfile
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from PIL import Image, ImageOps

import tipos

REPO = "rcorbellini/asset-factory-aidlepets"
OWNER = 151217
ROOT = Path(__file__).resolve().parent
ENTREGAS = ROOT / "entregas"
LIMITE = 8 * 1024 * 1024
ESPERA = 2.5 * 3600  # a placa é uma só: o pedido espera quem estiver pintando
TITULOS = {"[Pintura]": "pintura", "[Variar]": "variar", "[Cenário]": "cenario"}
ANEXO = re.compile(r"https://github\.com/user-attachments/assets/[0-9a-fA-F-]{36}(?=[\s)\"'<>]|$)")
DESTINOS = {
    "github.com",
    "private-user-images.githubusercontent.com",
    "github-production-user-asset-6210df.s3.amazonaws.com",
    "objects.githubusercontent.com",
}


class Recusa(ValueError):
    """O pedido tem algo a corrigir. O texto vai para a issue."""


def campos(corpo):
    out = {}
    for item in re.split(r"(?m)^### ", corpo.replace("\r", ""))[1:]:
        nome, _, valor = item.partition("\n")
        nome, valor = nome.strip(), valor.strip()
        if nome in out:
            raise Recusa("Confira o formulário: há um campo repetido.")
        out[nome] = "" if valor == "_No response_" else valor
    return out


def _texto(c, nome, minimo=10):
    texto = " ".join(c.get(nome, "").split())
    if not minimo <= len(texto) <= 2000:
        raise Recusa(f"Confira o campo “{nome}”: de {minimo} a 2000 letras.")
    return texto


def _escolha(c, nome, opcoes, padrao=None):
    valor = c.get(nome) or padrao
    if valor not in opcoes:
        raise Recusa(f"Confira o campo “{nome}”: escolha uma opção da lista.")
    return valor


def _sementes(c):
    quantas = int(_escolha(c, "Quantas propostas", ("1", "2", "3", "4"), "4"))
    primeira = c.get("Primeira semente") or "1"
    if not re.fullmatch("[0-9]{1,9}", primeira):
        raise Recusa("Confira a primeira semente: só números.")
    return list(range(int(primeira), int(primeira) + quantas))


def _anexo(c, nome):
    texto = c.get(nome, "")
    achados = ANEXO.findall(texto)
    if texto and len(achados) != 1:
        raise Recusa(f"Confira o campo “{nome}”: arraste uma imagem só para dentro dele.")
    return achados[0] if achados else None


def le(titulo, corpo):
    """do formulário ao trabalho, só com os campos que a pintura usa"""
    modo = next((m for t, m in TITULOS.items() if titulo.startswith(t)), None)
    c = campos(corpo)
    if modo == "pintura":
        return {
            "modo": modo,
            "tipo": _escolha(c, "O que é", tipos.TIPOS),
            "texto": _texto(c, "Como é"),
            "traco": tipos.TRACOS[_escolha(c, "De onde é", tipos.TRACOS, "Praça")],
            "fundo": _escolha(c, "Cor do fundo", ("Automática", *tipos.FUNDOS), "Automática"),
            "anexo": _anexo(c, "Referência nossa"),
            "sementes": _sementes(c),
        }
    if modo == "variar":
        numero, semente = c.get("Pedido de onde ela veio", "").lstrip("#"), c.get("Semente escolhida", "")
        anexo = _anexo(c, "Ou uma imagem nossa")
        if bool(numero or semente) == bool(anexo):
            raise Recusa("Diga de onde a pintura parte: o pedido e a semente, ou uma imagem. Um dos dois.")
        if not anexo and not (re.fullmatch("[0-9]{1,7}", numero) and re.fullmatch("[0-9]{1,9}", semente)):
            raise Recusa("Confira o pedido e a semente: só números, como 40 e 2.")
        return {
            "modo": modo,
            "pedido": None if anexo else int(numero),
            "semente": None if anexo else int(semente),
            "anexo": anexo,
            "texto": _texto(c, "O que muda", 4),
            "sementes": _sementes(c),
        }
    if modo == "cenario":
        lugar = _escolha(c, "Lugar", (*tipos.LUGARES, tipos.NOVO))
        return {"modo": modo, "lugar": tipos.LUGARES.get(lugar), "texto": _texto(c, "O que muda, ou como é"), "sementes": _sementes(c)}
    raise Recusa("Use um dos formulários de pedido.")


def baixa(url):
    """só o anexo do próprio GitHub, com limite de peso e de tamanho"""
    if not ANEXO.fullmatch(url):
        raise Recusa("Confira a imagem: ela precisa estar anexada na issue.")
    for _ in range(4):
        with requests.get(url, stream=True, allow_redirects=False, timeout=(8, 25)) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers["Location"])
                p = urlparse(url)
                if p.scheme != "https" or p.netloc not in DESTINOS:
                    raise Recusa("Confira a imagem: o anexo levou a um endereço inesperado.")
                continue
            r.raise_for_status()
            buf = io.BytesIO()
            for parte in r.iter_content(65536):
                if buf.tell() + len(parte) > LIMITE:
                    raise Recusa("Use uma imagem menor que 8 MB.")
                buf.write(parte)
            with Image.open(buf, formats=["PNG", "JPEG", "WEBP"]) as im:
                if im.width * im.height > 12_000_000 or getattr(im, "is_animated", False):
                    raise Recusa("Use uma imagem parada, de até 12 megapixels.")
                return ImageOps.exif_transpose(im).convert("RGBA")
    raise Recusa("Confira o anexo: não consegui abrir a imagem.")


def _lisa(im):
    """a imagem transparente ganha um fundo liso, para o pintor não ver preto"""
    im = im.convert("RGBA")
    fundo = Image.new("RGBA", im.size, "#d9d4e4")
    fundo.alpha_composite(im)
    return fundo.convert("RGB")


def _medida(im, area=640 * 640):
    """o tamanho da pintura, em passos de 32, na proporção da imagem"""
    k = (area / (im.width * im.height)) ** 0.5
    return tuple(max(256, min(1536, round(v * k / 32) * 32)) for v in im.size)


def _partida(t, entregas):
    """a pintura de onde a variação parte, e se ela é um ícone (sem fundo para tirar), e o tipo dela"""
    if t["anexo"]:
        im = _lisa(baixa(t["anexo"]))
        return im.resize(_medida(im), Image.LANCZOS), None
    achadas = sorted((entregas / str(t["pedido"])).glob(f"*/pinturas/arte_{t['semente']}.png"), key=lambda p: p.stat().st_mtime)
    if not achadas:
        raise Recusa(f"Não achei a semente {t['semente']} no pedido #{t['pedido']}. Confira os dois números na folha dele.")
    origem = json.loads((achadas[-1].parents[1] / "trabalho.json").read_text())
    return Image.open(achadas[-1]).convert("RGB"), origem.get("tipo") or ("Cenário" if origem["modo"] == "cenario" else None)


def monta(t, pasta, entregas=ENTREGAS):
    """o pedido do pintor: o texto, a medida e as referências, todas nossas"""
    refs = pasta / "refs"
    refs.mkdir(parents=True, exist_ok=True)
    if t["modo"] == "cenario":
        p = tipos.cenario(t["texto"], novo=not t["lugar"])
        p["refs"] = [str(ROOT / "estilo" / "lugares" / f"{t['lugar'] or 'bosque'}.webp")]
        t["tipo"] = "Cenário"
    elif t["modo"] == "variar":
        im, t["tipo"] = _partida(t, entregas)
        im.save(refs / "partida.png")
        p = tipos.varia(t["texto"], *im.size, icone=t["tipo"] in ("Ícone de talento", "Cenário"))
        p["refs"] = [str(refs / "partida.png")]
    else:
        p = tipos.pintura(t["tipo"], t["texto"], t["fundo"])
        p["refs"] = [str(ROOT / "estilo" / f"{t['traco']}.png")]
        if t["anexo"]:
            im = _lisa(baixa(t["anexo"]))
            im.resize(_medida(im, 512 * 512), Image.LANCZOS).save(refs / "nossa.png")
            p["refs"].append(str(refs / "nossa.png"))
            p["p"] = "The subject is the one shown in image 2, redrawn. " + p["p"]
    (pasta / "pedido.json").write_text(json.dumps({"arte": p}, ensure_ascii=False, indent=1))
    return p


def pinta(t, pasta):
    """uma pintura de cada vez na placa: a fila é a mesma das sessões"""
    saida = pasta / "pinturas"
    with open(pasta / "pintor.log", "w") as log:
        subprocess.run(
            ["bash", str(ROOT / "oficina" / "fila.sh"), "g4.py", str(pasta / "pedido.json"), str(saida), ",".join(map(str, t["sementes"]))],
            check=True,
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=ESPERA,
        )
    return [saida / f"arte_{s}.png" for s in t["sementes"]]


def entrega(t, pasta, pinturas):
    """a folha com as propostas e o pacote: a pintura inteira, a recortada e a do tamanho do jogo"""
    import acabamento as ac

    _, _, _, _, lado, tira = tipos.TIPOS.get(t["tipo"], (None, 0, 0, 0, None, t["tipo"] is None))
    chao = Image.open(ROOT / "estilo" / "lugares" / "praca.webp").convert("RGB").resize((376, 600), Image.BOX).crop((100, 280, 260, 440))
    itens, avisos = [], []
    with zipfile.ZipFile(pasta / "pinturas.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.write(pasta / "pedido.json", "pedido.json")
        for s, f in zip(t["sementes"], pinturas):
            z.write(f, f"pintura-{s}.png")
            peca = None
            try:
                if tira:
                    ac.recorta(f).save(pasta / f"recortada-{s}.png")
                    z.write(pasta / f"recortada-{s}.png", f"recortada-{s}.png")
                if lado:
                    peca = Image.open(f).convert("RGB").resize((lado, lado), Image.BOX) if not tira else Image.fromarray(ac.do_jogo(f, lado))
                    peca.save(pasta / f"no-jogo-{s}.png")
                    z.write(pasta / f"no-jogo-{s}.png", f"no-jogo-{s}.png")
            except (ValueError, IndexError):  # o fundo não saiu liso: a pintura vai assim mesmo
                peca = None
                avisos.append(f"Na semente {s} não consegui separar o fundo: ela foi só inteira.")
            itens.append((s, Image.open(f), peca))
    ac.folha(itens, chao).save(pasta / "propostas.png")
    return avisos


def gera(numero, t):
    marca = hashlib.sha256(json.dumps(t, sort_keys=True).encode()).hexdigest()[:10]
    pasta = ENTREGAS / str(numero) / marca
    pasta.mkdir(parents=True, exist_ok=True)
    monta(t, pasta)
    (pasta / "trabalho.json").write_text(json.dumps(t, ensure_ascii=False, indent=1))
    return pasta, entrega(t, pasta, pinta(t, pasta))


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True, timeout=150).stdout.strip()


def api(path, *args):
    return gh("api", f"repos/{REPO}/{path}", *args)


def permitido(issue):
    return (
        issue.get("user", {}).get("id") == OWNER
        and issue.get("state") == "open"
        and "pull_request" not in issue
        and issue.get("title", "").startswith(tuple(TITULOS))
    )


def resposta(numero, t, base, avisos):
    linhas = [f"**Pronto.** [Baixar as pinturas]({base}/pinturas.zip)", f"![As propostas]({base}/propostas.png)"]
    if t["tipo"] in tipos.TIPOS and tipos.TIPOS[t["tipo"]][4]:
        linhas.append("Embaixo de cada pintura está a peça no tamanho do jogo, no chão da Praça, três vezes maior.")
    linhas += avisos
    linhas.append(
        f"**Gostou de uma?** Para mudar um detalhe ou pedir outra pose, abra um [Variar](https://github.com/{REPO}/issues/new?template=2-variar.yml) "
        f"com o pedido {numero} e a semente dela. Para levar ao jogo, peça a uma sessão do aidlepets: “leva a semente N do pedido #{numero}”."
    )
    return "\n\n".join(linhas)


def processa(issue):
    numero = int(issue["number"])
    path = f"issues/{numero}"
    etiquetas = {x["name"] for x in issue["labels"]}
    if not permitido(issue) or not etiquetas & {"asset-fila", "asset-gerando"}:
        return
    print(f"Pedido #{numero}", flush=True)

    def poe(nome):
        api(path + "/labels", "-X", "POST", "-f", "labels[]=" + nome)

    def tira(nome):
        api(path + "/labels/" + nome, "-X", "DELETE")

    def comenta(texto):
        api(path + "/comments", "-f", "body=" + texto)

    if "asset-gerando" not in etiquetas:
        poe("asset-gerando")
    for nome in etiquetas & {"asset-fila", "asset-pronto", "asset-erro"}:
        tira(nome)
    try:
        t = le(issue["title"], issue["body"] or "")
        pasta, avisos = gera(numero, t)
        agora = json.loads(api(path))
        if not permitido(agora) or agora["body"] != issue["body"]:
            raise Recusa("O pedido mudou enquanto eu pintava, então não entreguei.")
        tag = f"pedido-{numero}-{pasta.name}"
        if subprocess.run(["gh", "release", "view", tag, "--repo", REPO], check=False, capture_output=True, timeout=60).returncode:
            gh("release", "create", tag, str(pasta / "pinturas.zip"), str(pasta / "propostas.png"), "--repo", REPO, "--target", "main",
               "--latest=false", "--title", f"Pedido #{numero}", "--notes", f"Entrega do pedido #{numero}.")  # fmt: skip
        comenta(resposta(numero, t, f"https://github.com/{REPO}/releases/download/{tag}", avisos))
        poe("asset-pronto")
    except Recusa as e:
        comenta(f"Não pintei. {e}\n\nCorrija o pedido, feche e reabra a issue para tentar de novo.")
        poe("asset-erro")
    except (OSError, subprocess.SubprocessError, KeyError, ValueError, Image.DecompressionBombError) as e:
        print(f"Falha no #{numero}: {type(e).__name__}: {e}", flush=True)
        comenta("Não consegui terminar por um problema no PC da pintura. Feche e reabra a issue para tentar de novo. Se repetir, peça a uma sessão para olhar.")
        poe("asset-erro")
    tira("asset-gerando")


def main():
    for etiqueta in ("asset-gerando", "asset-fila"):
        for issue in json.loads(api(f"issues?state=open&labels={etiqueta}&sort=created&direction=asc&per_page=100&creator=rcorbellini")):
            if permitido(issue):
                processa(issue)
                return


if __name__ == "__main__":
    main()
