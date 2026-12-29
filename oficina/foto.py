"""foto.py lugar[,lugar] [modos]: põe os dois bichinhos no lugar e fotografa a cena no servidor de teste (porta 8771)
modos: dia noite neve nevenoite tela pc 320 anda parado"""
import json, sys, time, subprocess, base64, sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright
S = Path('/tmp/claude-1000/s/905935378736/scratchpad'); O = S / 'foto'; O.mkdir(exist_ok=True); url = 'http://127.0.0.1:8771'
tk = json.loads((S / 'qa/tokens.json').read_text())['boss']; places = sys.argv[1].split(','); modos = sys.argv[2].split(',') if len(sys.argv) > 2 else ['dia', 'anda']
def poe(place):
    db = next((S / 'qa').rglob('cardline.db')); con = sqlite3.connect(db, timeout=20); now = time.time()
    for i, s in con.execute('SELECT id,state FROM pets').fetchall():
        st = json.loads(s); st.update(food=95, energy=95, joy=95, clean=95, health=100.0, place=place, at=now, trip=None)
        with con: con.execute('UPDATE pets SET state=?,place=?,updated_at=? WHERE id=?', (json.dumps(st), place, int(now), i))
    con.close()
def vira(r):
    if r.request.method != 'GET': return r.continue_()
    x = r.fetch().json(); x.update(natal=None); r.fulfill(json=x)
ANDA = """()=>{const {props,W,scene}=PET.layout,tick=PET.tick,R=Math.random,out=[];
 for(const [act,kinds] of Object.entries(PET_ACT_SPOTS)){if(!kinds)continue;const near=props.filter(o=>kinds.includes(o.kind)&&!o.decor);near.forEach((o,i)=>{
  const a={x:82,y:124,habits:{acts:{[act]:1}}},rolls=[0,.5,.5,(i+.5)/near.length];Math.random=()=>rolls.shift()??.5;petPlan(a,W);const P=a.plan;
  for(let n=0;n<650&&a.plan?.phase==='go';n++){PET.tick++;petStep(a,W,true)}
  out.push([a.plan?.phase==='do'&&Math.hypot(a.x-P.x,a.y-P.y)<3?'ok':'FALHOU',act,o.kind,[a.x+12,a.y+24].map(Math.round)+'']);petStep(a,W,false)})}
 PET.tick=tick;Math.random=R;return out}"""
M = {'dia': (390, 970, 17, 0), 'noite': (390, 970, 1, 0), 'neve': (390, 970, 17, 1), 'nevenoite': (390, 970, 1, 1), 'pc': (1200, 900, 17, 0), '320': (320, 900, 17, 0), 'tela': (390, 970, 17, 0), 'anda': (390, 970, 17, 0), 'parado': (390, 970, 17, 0)}
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    for place in places:
        poe(place)
        for m in modos:
            w, h, hora, neve = M[m]
            c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2 if w < 999 else 1, reduced_motion='reduce' if m == 'parado' else 'no-preference'); c.add_cookies([{'name': 'cardline_sessao', 'value': tk, 'url': url}])
            c.add_init_script("Date.prototype.getUTCHours=function(){return %d}" % hora); g = c.new_page(); er = []
            g.on('pageerror', lambda e: er.append(str(e))); g.on('console', lambda q: er.append(q.text) if q.type in ('error', 'warning') else None)
            if not neve: g.route('**/api/pet', vira)
            g.goto(url + '/#/inicio/bichinho')
            try: g.wait_for_function("k=>PET.layout?.key===k&&!!(PET.layout.scene||PET.layout.square)", arg=place, timeout=20000)
            except Exception as e: print(place, m, 'NÃO CARREGOU', er[:3]); c.close(); continue
            if m == 'anda':
                r = g.evaluate(ANDA); bad = [x for x in r if x[0] != 'ok']; print(place, 'interações', len(r), 'falhas', bad, 'erros', er)
            else:
                g.wait_for_timeout(6500 if m in ('dia', 'tela', 'pc') else 3500); f = O / f'{place}-{m}.png'
                (g if m in ('tela', 'pc', '320') else g.locator('#pet-scene')).screenshot(path=str(f)); print(f, er, g.evaluate("document.documentElement.scrollWidth-innerWidth"))
            c.close()
    b.close()
