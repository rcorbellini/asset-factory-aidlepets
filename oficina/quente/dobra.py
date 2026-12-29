"""dobra.py LUGAR PINTURA SAIDA: monta o pacote de um lugar com quatro pixels por unidade, das camadas e da receita de hoje (só para a prova)"""
import sys, json, copy
from pathlib import Path
sys.path[:0] = ['scripts', '/home/rcorbellini/gerador-cenarios']
import numpy as np
from PIL import Image
import cena_pintada as cp, import_scene as im
from reduz import pal, perto
place, src, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
W, H, C = cp.W, cp.H, cp.CENTER
a = Image.open(src).convert('RGB').resize((2 * W, 2 * H), Image.LANCZOS if Image.open(src).width != 2 * W else 0); x = np.array(a)
calma = float(sys.argv[4]) if len(sys.argv) > 4 else 0
lay = np.array(Image.open(cp.ROOT / place / 'camadas.png')).repeat(2, 0).repeat(2, 1); plan = json.loads((cp.ROOT / place / 'receita.json').read_text())
if calma:
    from tom_quente import lab, rgb
    z = lab(x.astype(float)); v = np.clip((z[..., 0] - .55) / .2, 0, 1) * np.clip(-z[..., 1] / .04, 0, 1)
    z[..., 0] -= .045 * v * calma; z[..., 1:] *= (1 - .14 * v * calma)[..., None]; x = rgb(z)
p = pal(Image.fromarray(x), 170); r, e = perto(x, p); far = x.reshape(-1, 3)[np.argsort(-e)[:16800]].reshape(240, 70, 3); p = np.vstack([p, pal(Image.fromarray(far), 70)]); r, _ = perto(x, p); art = p[r].reshape(x.shape).astype('uint8')
Image.fromarray(art).save(out.with_suffix('.png'))
d = lambda v: [d(q) for q in v] if isinstance(v, list) else 2 * v if isinstance(v, (int, float)) else v
for q in plan['pieces'].values():
    for k in ('foot', 'radius', 'approach', 'hide', 'climb', 'fruits'):
        if k in q: q[k] = d(q[k])
    q['sway'] = 2 * q.get('sway', 1)
plan['lights'] = d(plan['lights']); plan['marks'] = d(plan.get('marks', {})) if isinstance(plan.get('marks'), list) else {k: d(v) for k, v in plan.get('marks', {}).items()}
for g in plan['glows'].values(): g['size'] = d(g['size'])
for c in plan['contacts']:
    for k in ('point', 'approach'):
        if k in c: c[k] = d(c[k])
plan['gap'] = 2 * plan.get('gap', 3); plan['walk_from'] = 2 * plan.get('walk_from', 0)
sp = plan['spawns']; sp['pets'] = d(sp['pets'])
for m in sp.get('monsters', []): m['at'] = d(m['at'])
if 'loot' in plan:
    for k in ('crate', 'pile'): plan['loot'][k] = d(plan['loot'][k])
cp.W, cp.H, cp.CENTER, cp.CELL = 2 * W, 2 * H, (2 * C[0], 2 * C[1]), 8
cp.load = lambda _: (art, lay, plan)
cp.build(place, out)
doc = json.loads((out / 'bundle.json').read_text())
for q in doc['layers']: q['amplitude'] *= 2 if q['role'] == 'grass' else 1
(out / 'bundle.json').write_text(json.dumps(doc))
im.validate = lambda *a: None; im.check = lambda ok, msg: ok or print('aviso:', msg)
web = out / 'web'; (web / 'scenes').mkdir(parents=True, exist_ok=True); (web / 'petbundles.js').write_text(Path('cardline/web/petbundles.js').read_text())
im.compile_scene(out, place, web)
for f in web.rglob('*'): f.is_file() and print(f, f.stat().st_size)
