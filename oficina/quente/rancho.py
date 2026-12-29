import sys,os,json,base64;sys.path.insert(0,'scripts')
from pathlib import Path
from playwright.sync_api import sync_playwright
from qa_shots import COOKIE, session
from qa_scene import put
R=Path(os.environ['R']);put(R/'qa','rancho')
def go(b,tag,pack,w=390,d=3,film=0):
    cx=b.new_context(viewport={'width':w,'height':900},device_scale_factor=d,locale='pt-BR')
    cx.add_cookies([{'name':COOKIE,'value':session(R/'qa','boss')[0],'url':'http://127.0.0.1:8771'}]);pg=cx.new_page();er=[]
    pg.on('pageerror',lambda e:er.append(str(e)))
    if pack:
        web=R/pack/'web'
        pg.route('**/petbundles.js*',lambda r:r.fulfill(body=(web/'petbundles.js').read_text(),content_type='text/javascript'))
        def f(r):
            p=web/'scenes/rancho'/r.request.url.split('/')[-1].split('?')[0]
            r.fulfill(body=p.read_bytes(),content_type='application/json' if p.suffix=='.json' else 'image/webp') if p.exists() else r.continue_()
        pg.route('**/scenes/rancho/*',f)
    pg.goto('http://127.0.0.1:8771/#/inicio/bichinho');pg.wait_for_timeout(9000)
    print(tag,pg.evaluate("()=>[petSceneDensity(document.querySelector('#pet-scene')),petXmas(),petNight(),[...PET.actors.values()].map(a=>[a.x|0,a.y|0,petRig.painted(a.sprite)])]"),er[:2])
    pg.locator('#pet-scene').screenshot(path=R/f'rn-{tag}.png')
    for k in range(film):
        open(R/f'film/{tag}-{k:03}.png','wb').write(base64.b64decode(pg.evaluate("()=>document.querySelector('#pet-scene').toDataURL()").split(',')[1]));pg.wait_for_timeout(90)
    cx.close()
(R/'film').mkdir(exist_ok=True)
if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome')
        for t,k in (('hoje',None),('dobro','pd'),('quente','pq')): go(b,t,k)
        b.close()
