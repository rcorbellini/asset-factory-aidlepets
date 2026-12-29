"""planta_salas.py: tira do servidor de teste (8771) o desenho antigo do mapa e das 29 salas da expedição, sem o bichinho, para servir de planta da pintura"""
import json, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
S = Path('/tmp/claude-1000/s/905935378736/scratchpad'); O = Path.home() / 'gerador-cenarios/planta'; url = 'http://127.0.0.1:8771'
tk = json.loads((S / 'qa/tokens.json').read_text())['boss']
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); c = b.new_context(viewport={'width': 390, 'height': 844}); c.add_cookies([{'name': 'cardline_sessao', 'value': tk, 'url': url}])
    g = c.new_page(); g.goto(url + '/#/inicio/bichinho'); g.wait_for_function("typeof PET!=='undefined'&&!!PET.layout", timeout=20000)
    put = lambda f, d: (O / f).write_bytes(base64.b64decode(d.split(',')[1]))
    r = g.evaluate("""()=>{S.pet.natal=null;PET_H=108;const out={};
      for(const W of [162,192]){out['mapa/vale-'+W]=petMapPaint(W).toDataURL();out['mapa/fronteira-'+W]=petMap2Paint(W).toDataURL()}
      for(const [to,types] of Object.entries(PET_TRIP_TYPES)) types.forEach((ty)=>{const sea=PET_TRIP_SEA.has(ty)?2:0;out['salas/'+to+'-'+ty]=petTripStill(to,ty,0,240,sea).toDataURL()});
      return out}""")
    for k, d in r.items(): put(k + '.png', d)
    print(len(r)); b.close()
