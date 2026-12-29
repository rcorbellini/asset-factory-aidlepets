"""planta_bancas.py: as quatro bancas antigas, nos dez níveis, sem quem atende: a planta da pintura (células de 72x72, 5x2)"""
import json, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
S = Path('/tmp/claude-1000/s/905935378736/scratchpad'); O = Path.home() / 'gerador-cenarios/planta/bancas'; O.mkdir(exist_ok=True, parents=True); url = 'http://127.0.0.1:8771'
tk = json.loads((S / 'qa/tokens.json').read_text())['boss']
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); c = b.new_context(viewport={'width': 390, 'height': 844}); c.add_cookies([{'name': 'cardline_sessao', 'value': tk, 'url': url}])
    g = c.new_page(); g.goto(url + '/#/inicio/bichinho'); g.wait_for_function("typeof PET!=='undefined'&&!!PET.layout", timeout=20000)
    r = g.evaluate("""()=>{const out={};
      for(const key of Object.keys(PET_STALLS)){const cv=document.createElement('canvas');cv.width=360;cv.height=144;const c=cv.getContext('2d');c.fillStyle='#c9c3d6';c.fillRect(0,0,360,144);
        for(let lv=1;lv<=10;lv++){const x=36+(lv-1)%5*72,y=66+Math.floor((lv-1)/5)*72;for(const p of ['back','front','sign'])c.drawImage(petStallLayer(key,lv,p),x-32,y-56);petStallLive(c,x,y,key,lv,null)}
        out[key]=cv.toDataURL()} return out}""")
    for k, d in r.items(): (O / f'{k}.png').write_bytes(base64.b64decode(d.split(',')[1]))
    b.close()
