import sys,os;sys.path.insert(0,os.environ['R']);from rancho import *
app=open('cardline/web/app.js').read();k="const petNight = () => {";assert app.count(k)==1
app=app.replace(k,"const petNight = () => { if (window.NOITE != null) return window.NOITE;")
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    for tag,pack in (('q','pq'),('f','pd')):
        cx=b.new_context(viewport={'width':390,'height':900},device_scale_factor=3,locale='pt-BR')
        cx.add_cookies([{'name':COOKIE,'value':session(R/'qa','boss')[0],'url':'http://127.0.0.1:8771'}]);pg=cx.new_page();pg.on('pageerror',lambda e:print('ERRO',e))
        web=R/pack/'web'
        pg.route('**/app.js*',lambda r:r.fulfill(body=app,content_type='text/javascript'))
        pg.route('**/petbundles.js*',lambda r:r.fulfill(body=(web/'petbundles.js').read_text(),content_type='text/javascript'))
        def f(r):
            q=web/'scenes/rancho'/r.request.url.split('/')[-1].split('?')[0]
            r.fulfill(body=q.read_bytes(),content_type='application/json' if q.suffix=='.json' else 'image/webp') if q.exists() else r.continue_()
        pg.route('**/scenes/rancho/*',f)
        pg.goto('http://127.0.0.1:8771/#/inicio/bichinho');pg.wait_for_timeout(8000)
        for n,w,noite in (('sol','sol',0),('nublado','nublado',0),('chuva','chuva',0),('noite','sol',1)):
            u=pg.evaluate("([w,n])=>{window.NOITE=!!n;S.pet.pet.scene.weather.key=w;petDraw();return document.querySelector('#pet-scene').toDataURL()}",[w,noite])
            open(R/f'cl-{tag}-{n}.png','wb').write(base64.b64decode(u.split(',')[1]))
        cx.close()
    b.close()
