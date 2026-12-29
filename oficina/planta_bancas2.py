"""planta_bancas2.py: a estrutura de cada banca (sem as coisas), as coisas de cada nível separadas e quem atende, do desenho antigo, para a pintura"""
import json, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
S = Path('/tmp/claude-1000/s/905935378736/scratchpad'); O = Path.home() / 'gerador-cenarios/planta/bancas'; url = 'http://127.0.0.1:8771'
tk = json.loads((S / 'qa/tokens.json').read_text())['boss']
JS = """()=>{const out={},BG='#c9c3d6',mk=(w,h,bg)=>{const cv=document.createElement('canvas');cv.width=w;cv.height=h;const c=cv.getContext('2d');if(bg){c.fillStyle=bg;c.fillRect(0,0,w,h)}return[cv,c]};
 const goods={...PET_STALL_GOODS},geo=petStallGeo;
 // a estrutura: sem as coisas do balcão, sem o tapete e os vasos, sem a placa
 for(const key of Object.keys(PET_STALLS)){const [cv,c]=mk(288,144,BG);PET_STALL_GOODS[key]=()=>{};petStallGeo=lv=>({...geo(lv),rug:false});
  [1,3,4,6,7,9,10].forEach((lv,i)=>{const x=36+i%4*72,y=66+(i>>2)*72;petStallBack(c,x,y,key,lv);petStallFront(c,x,y,key,lv)});
  petStallGeo=geo;PET_STALL_GOODS[key]=goods[key];out['estrutura-'+key]=cv.toDataURL()}
 // as coisas: o que cada nível acrescenta (a diferença para o nível de antes), em células de 32
 for(const key of Object.keys(PET_STALLS)){const [cv,c]=mk(5*32,3*32,BG);let n=0;
  for(let lv=1;lv<=10;lv++){const [a,ca]=mk(64,60),[b,cb]=mk(64,60);goods[key](ca,32,56,45,lv);if(lv>1)goods[key](cb,32,56,45,lv-1);
   const A=ca.getImageData(0,0,64,60),B=cb.getImageData(0,0,64,60);let x0=64,y0=60,x1=0,y1=0,any=0;for(let i=0;i<64*60;i++){const same=[0,1,2,3].every(k=>A.data[4*i+k]===B.data[4*i+k]);if(same||!A.data[4*i+3]){A.data[4*i+3]=0;continue}any++;x0=Math.min(x0,i%64);x1=Math.max(x1,i%64);y0=Math.min(y0,i/64|0);y1=Math.max(y1,i/64|0)}
   if(!any)continue;ca.putImageData(A,0,0);const gx=n%5*32+16,gy=(n/5|0)*32+28;c.drawImage(a,x0,y0,x1-x0+1,y1-y0+1,Math.round(gx-(x1-x0+1)/2),gy-(y1-y0+1),x1-x0+1,y1-y0+1);n++;out['n-'+key]=(out['n-'+key]||'')+lv+' '}
  out['coisas-'+key]=cv.toDataURL()}
 // quem atende: parado, piscando, com um braço para cima e na festa
 {const [cv,c]=mk(4*32,4*36,BG);Object.keys(PET_STALLS).forEach((key,j)=>{[[4,null],[60-key.length*7%30,null],[4,'reach'],[4,'cheer']].forEach(([t,p],i)=>petStallVendor(c,16+i*32,36+j*36,key,t,p))});out.gente=cv.toDataURL()}
 return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); c = b.new_context(viewport={'width': 390, 'height': 844}); c.add_cookies([{'name': 'cardline_sessao', 'value': tk, 'url': url}])
    g = c.new_page(); g.goto(url + '/#/inicio/bichinho'); g.wait_for_function("typeof PET!=='undefined'&&!!PET.layout", timeout=20000)
    for k, d in g.evaluate(JS).items():
        if d.startswith('data:'): (O / f'{k}.png').write_bytes(base64.b64decode(d.split(',')[1]))
        else: print(k, d)
    b.close()
