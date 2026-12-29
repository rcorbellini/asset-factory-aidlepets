import sys,os;sys.path.insert(0,'scripts')
from pathlib import Path
R=Path(os.environ['R']);web=R/'bq'/'web'
import playwright.sync_api as P, runpy
def add(o):
    o.route('**/petbundles.js*',lambda r:r.fulfill(body=(web/'petbundles.js').read_text(),content_type='text/javascript'))
    def f(r):
        p=web/'scenes/bosque'/r.request.url.split('/')[-1].split('?')[0]
        r.fulfill(body=p.read_bytes(),content_type='application/json' if p.suffix=='.json' else 'image/webp') if p.exists() else r.continue_()
    o.route('**/scenes/bosque/*',f);return o
c0,p0=P.Browser.new_context,P.Browser.new_page
P.Browser.new_context=lambda s,*a,**k:add(c0(s,*a,**k));P.Browser.new_page=lambda s,*a,**k:add(p0(s,*a,**k))
sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')
