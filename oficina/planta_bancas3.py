"""planta_bancas3.py: as coisas de cada banca, uma por célula de 40x40, do desenho antigo"""
import json, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
S = Path('/tmp/claude-1000/s/905935378736/scratchpad'); O = Path.home() / 'gerador-cenarios/planta/bancas'; url = 'http://127.0.0.1:8771'
tk = json.loads((S / 'qa/tokens.json').read_text())['boss']
JS = """()=>{const out={},BG='#c9c3d6',G=PET_STALL_GOODS,mk=(w,h,bg)=>{const cv=document.createElement('canvas');cv.width=w;cv.height=h;const c=cv.getContext('2d');if(bg){c.fillStyle=bg;c.fillRect(0,0,w,h)}return[cv,c]};
 const dif=(key,lv,box)=>{const [a,ca]=mk(64,60),[b,cb]=mk(64,60);G[key](ca,32,56,45,lv);if(lv>1)G[key](cb,32,56,45,lv-1);const A=ca.getImageData(0,0,64,60),B=cb.getImageData(0,0,64,60);
   for(let i=0;i<64*60;i++){const x=i%64,y=i/64|0;if([0,1,2,3].every(k=>A.data[4*i+k]===B.data[4*i+k])||(box&&(x<box[0]||x>=box[2]||y<box[1]||y>=box[3])))A.data[4*i+3]=0}ca.putImageData(A,0,0);return a};
 const pot=(bloom)=>{const [a,c]=mk(64,60);const vx=30,top=50;petPx(c,PET_STALL_INK,vx,top-2,3,3);petPx(c,'#c0603a',vx,top-1,3,2);petPx(c,'#e08a5a',vx,top-1,1,1);petPx(c,'#2e7a3a',vx+1,top-3,1,1);petPx(c,bloom[0],vx,top-5,3,2);petPx(c,bloom[1],vx+1,top-5,1,1);return a};
 const f=fn=>{const [a,c]=mk(64,60);fn(c);return a},sign=(key,lv)=>f(c=>petStallSign(c,32,56,key,lv)),crate=fr=>f(c=>petStallCrate(c,28,50,fr));
 const rug=key=>f(c=>{const k=PET_STALLS[key];petPx(c,k.ramp[1],21,48,22,3);petPx(c,k.ramp[2],22,48,20,2);for(let i=0;i<22;i+=2)petPx(c,k.cloth[1],21+i,51,1,1)});
 const itens={
  quitanda:[dif('quitanda',1),crate(['#e0344d','#c0283a','#f08a8a']),crate(['#f2c14e','#c8902e','#fff0a0']),crate(['#4ab05a','#2e7a3a','#a0e090']),crate(['#e0344d','#a8241e','#ff9a8a']),
    dif('quitanda',5,[0,0,31,60]),dif('quitanda',8,[36,0,60,60]),dif('quitanda',9),dif('quitanda',10),pot(['#e0344d','#f2c14e']),sign('quitanda',1),sign('quitanda',5),sign('quitanda',10),rug('quitanda')],
  boticario:[dif('boticario',1),dif('boticario',2),dif('boticario',3),dif('boticario',5),dif('boticario',6),dif('boticario',7),dif('boticario',10),pot(['#4ab05a','#7ac25a']),sign('boticario',1),sign('boticario',5),sign('boticario',10),rug('boticario')],
  atelie:[dif('atelie',1,[0,0,31,60]),dif('atelie',1,[31,0,64,60]),dif('atelie',2),dif('atelie',4),dif('atelie',5,[30,0,45,46]),...[[80,0],[100,0],[120,0],[140,0],[140,1]].map(([s,g])=>f(c=>petStallChest(c,28,50,s,!!g))),
    f(c=>petStallMannequin(c,32,50,6)),f(c=>petStallMannequin(c,32,50,8)),f(c=>petStallMannequin(c,32,50,10)),dif('atelie',7,[40,30,60,48]),pot(['#e8798c','#f4f1e6']),sign('atelie',1),sign('atelie',5),sign('atelie',10),rug('atelie')],
  ferreiro:[dif('ferreiro',1,[0,0,31,60]),dif('ferreiro',1,[31,0,42,60]),dif('ferreiro',1,[44,0,64,60]),dif('ferreiro',2,[0,0,31,60]),dif('ferreiro',3,[42,0,64,60]),dif('ferreiro',4,[20,20,48,40]),dif('ferreiro',5),dif('ferreiro',6,[50,0,64,60]),dif('ferreiro',7,[32,0,50,60]),
    dif('ferreiro',8,[0,0,31,60]),f(c=>{c.drawImage(dif('ferreiro',8,[0,0,31,60]),0,0);c.drawImage(dif('ferreiro',9,[0,0,31,60]),0,0)}),dif('ferreiro',10,[0,0,22,60]),sign('ferreiro',1),sign('ferreiro',5),sign('ferreiro',10),rug('ferreiro')]};
 for(const [key,list] of Object.entries(itens)){const rows=Math.ceil(list.length/5),[cv,c]=mk(200,40*rows,BG);list.forEach((a,n)=>{const [x,y,w,h]=petOpaqueBox(a);const gx=n%5*40+20,gy=(n/5|0)*40+(h>28?37:20+h/2);c.drawImage(a,x,y,w,h,Math.round(gx-w/2),Math.round(gy-h),w,h)});out['coisas-'+key]=cv.toDataURL()}
 return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); c = b.new_context(viewport={'width': 390, 'height': 844}); c.add_cookies([{'name': 'cardline_sessao', 'value': tk, 'url': url}])
    g = c.new_page(); g.goto(url + '/#/inicio/bichinho'); g.wait_for_function("typeof PET!=='undefined'&&!!PET.layout", timeout=20000)
    for k, d in g.evaluate(JS).items(): (O / f'{k}.png').write_bytes(base64.b64decode(d.split(',')[1]))
    b.close()
