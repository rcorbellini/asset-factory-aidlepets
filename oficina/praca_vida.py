"""praca_vida.py: roda as intenções da Praça no servidor de teste e fotografa cada uma no momento do contato"""
import json, sys, base64, io
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
ks = sys.argv[1:]; sys.argv = ['foto.py', 'praca', '']; src = (Path.home() / 'gerador-cenarios/foto.py').read_text().split("with sync_playwright()")[0]; exec(src)
VIVE = """kind=>{
 clearInterval(PET.timer);PET.timer=setInterval(()=>{},1e6);const D=PET.def,d=D.data;const other=[...PET.actors.keys()].find(k=>k!=='me');const mine=d.team.find(f=>f.mine)||{mine:true,pet:11,slot:0,awake:true};
 const since=1e6+Math.floor(Math.random()*1e6);let now=15.5;petDefTime=()=>now;PET.pose=null;PET.fx=null;PET.busy=false;
 Object.assign(d,{since,round:200,replay_pace:1,trophy:[],siege:false,boss:null,place:'praca',team:[{...mine,awake:true,trophy:null,slot:kind==='folha'?2:0},{...(d.team.find(f=>!f.mine)||mine),mine:false,pet:other,awake:true,trophy:null,slot:1}],
  intent_offer:{round:since,kind,actor:mine.pet,partner:kind==='oferecer'?other:null}});d.replay={...d.replay,time:15,tracks:(window.__tr??=d.replay.tracks.filter(t=>!t.event&&!t.boss).slice(0,3).map(t=>({...t,end:Math.min(t.end??15,15)}))),hunter_paths:null,free:false};S.pet.pet.asleep=false;S.pet.pet.scene.boss=null;
 PET_DRAW_ERR.clear();const oe=console.error;window.__pilha=[];console.error=e=>{window.__pilha.push(String(e.stack||e).slice(0,500));oe(e)};if(kind==='folha'){const[x,y]=petSquare.post(PET.layout.W,{slot:2},false),a=PET.actors.get('me');a.x=x;a.y=y}const step=petIntent.step,fases=[],shots={};let last=null;petIntent.step=f=>{const m=step(f);last=m.get('me')||null;return m};
 for(let i=0;i<900;i++){now+=.125;PET.tick++;petFrame();if(last){const p=last.intent.phase;if(fases.at(-1)!==p)fases.push(p);const q=last.intent.progress;
   if((p==='reach'&&q>=.6||p==='enjoy'&&q>=.3||p==='share'&&q>=.4||p==='watch'&&q>.4||p==='carry'&&q>.5)&&!shots[p])shots[p]=1&&document.querySelector('#pet-scene').toDataURL()}else if(fases.length)break}
 petIntent.step=step;const tree=PET.layout.props.find(o=>o.kind==='fruittree');return{kind,fases,shots,no_pe:tree.fruits.filter(f=>f.visible).length,erros:window.__pilha}}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); poe('praca'); c = b.new_context(viewport={'width': 390, 'height': 970}, device_scale_factor=2); c.add_cookies([{'name': 'cardline_sessao', 'value': tk, 'url': url}])
    c.add_init_script("Date.prototype.getUTCHours=function(){return 17}"); g = c.new_page(); er = []; g.on('pageerror', lambda e: er.append(str(e))); g.route('**/api/pet', vira)
    g.goto(url + '/#/inicio/bichinho'); g.wait_for_function("()=>PET.layout?.key==='praca'&&!!PET.layout.scene&&!!PET.def&&PET.actors.size>1", timeout=20000); ims = []; g.wait_for_timeout(5000)
    for k in (ks or ['beber', 'folha']):
        r = g.evaluate(VIVE, k); print(k, r['fases'], 'fotos', list(r['shots']), 'laranjas no pé', r['no_pe'], r['erros'], er)
        for n, d in r['shots'].items(): ims.append(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB').resize((376, 600), 0))
    if ims:
        o = Image.new('RGB', (380 * min(5, len(ims)), 604 * -(-len(ims) // 5)))
        for i, im in enumerate(ims): o.paste(im, (i % 5 * 380, i // 5 * 604))
        o.save(O / 'praca-vida.png')
    b.close()
