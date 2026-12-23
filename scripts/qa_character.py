"""Confere o pacote no petLayers local, em um navegador sem acesso a contas ou rede."""

import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(kit, renderer):
    manifest = json.loads((kit / "manifest.json").read_text())
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))

        def serve(route):
            if route.request.url == "http://qa.local/":
                route.fulfill(
                    content_type="text/html",
                    body="<canvas width=96 height=96></canvas>",
                )
            elif route.request.url.startswith("http://qa.local/pets/teste/"):
                route.fulfill(path=kit / Path(route.request.url).name)
            else:
                route.abort()

        page.route("**/*", serve)
        page.goto("http://qa.local/")
        page.add_script_tag(
            content="const PET_S=24, calmMotion=()=>false;" + renderer.read_text()
        )
        page.evaluate("""() => {
          const sprite={modular:{model:'teste',gear:{}}}, ctx=document.querySelector('canvas').getContext('2d');
          window.frame=([pose,ms,flip])=>{
            ctx.clearRect(0,0,96,96);
            if(!petLayers.draw(ctx,sprite,pose,ms,36,36,flip,0,true))return false;
            return ctx.getImageData(0,0,96,96).data.some(v=>v!==0);
          };
          window.points=()=>['pick','drink'].map(k=>petLayers.contactOffset(sprite,k,false))
            .concat([false,true].map(f=>petLayers.projectile(sprite,2,0,0,f)));
        }""")
        count = 0
        for name, seq in manifest["animations"].items():
            page.wait_for_function(
                "args=>frame(args)", arg=[name, 0, False], timeout=10000
            )
            for i in range(len(seq["frames"])):
                for flip in (False, True):
                    assert page.evaluate(
                        "args=>frame(args)", [name, i * seq["frameDurationMs"], flip]
                    ), (name, i, flip)
                    count += 1
        points = page.evaluate("points()")
        assert not errors, errors
        assert (
            all(points)
            and points[2][0] == -points[3][0]
            and points[2][1] == points[3][1]
        ), points
        print(count, "quadros conferidos. Contatos e saídas", points)
        browser.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kit", type=Path)
    p.add_argument("renderer", type=Path)
    opt = p.parse_args()
    check(opt.kit, opt.renderer)
