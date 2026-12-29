"""Desenha as camadas de um lugar por cima da pintura: mostra.py LUGAR saida.png"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path.home() / 'aidlepets-bosque/scripts'))
import cena_pintada as cp
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
def mostra(place, out, z=2, crop=None):
    art, layer, r = cp.load(place); g = layer == 1; walk = g & ~cp.grow(~g, r.get('gap', 3)); walk[:r.get('walk_from', 0)] = False
    im = art.astype(float); im[~g] *= .75
    im[walk] = im[walk] * .75 + np.array([120, 220, 140]) * .25
    rnd = np.random.default_rng(3); names = []
    def tint(ns, c, a=.5):
        m = np.isin(layer, ns); im[m] = im[m] * (1 - a) + np.array(c) * a; e = m & cp.grow(~m, 1); im[e] = c; return m
    for n, p in r['pieces'].items():
        c = np.array(__import__('colorsys').hsv_to_rgb(len(names) * .381 % 1, .75, 1)) * 255; tint(p['body'], c, .45)
        for i, k in enumerate(p.get('leaves', [])): tint([k], c * (.8 if i % 2 else 1), .22)
        names.append((n + ':' + p['role'], p['foot'], c))
    for k in r.get('edges', []): tint([k], (90, 255, 190), .15)
    for m in r.get('moves', []): tint(m['layers'], {'lava': (255, 240, 60), 'flame': (255, 255, 255)}.get(m['move'], (80, 200, 255)), .3)
    im = Image.fromarray(im.clip(0, 255).astype('uint8')).resize((376 * z, 600 * z), 0); d = ImageDraw.Draw(im, 'RGBA')
    def dot(p, c, s=4): d.ellipse((p[0]*z-s, p[1]*z-s, p[0]*z+s, p[1]*z+s), fill=c, outline=(0, 0, 0, 255))
    for w, s in zip(cp.routes(walk, r['spawns']['monsters']), r['spawns']['monsters']):
        d.line([(x*z, y*z) for x, y in w], fill=(255, 70, 70, 230), width=2); dot(w[0], (255, 40, 40, 255), 6); d.text((w[0][0]*z+7, w[0][1]*z-7), s['kind'], fill=(255, 200, 200, 255), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
    for p in r['spawns']['pets']: dot(p, (70, 140, 255, 255), 6)
    for o in list(r['pieces'].values()) + r['contacts']:
        a = o.get('approach'); f = o.get('foot') or o['point']
        if a: d.line([(a[0]*z, a[1]*z), (f[0]*z, f[1]*z)], fill=(255, 230, 80, 200), width=1); dot(a, (255, 230, 80, 255), 4)
    for o in r['contacts']: dot(o['point'], (80, 255, 255, 255), 4); d.text((o['point'][0]*z+6, o['point'][1]*z-6), o['role'], fill=(160, 255, 255, 255), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
    for n, f, c in names: d.text((f[0]*z-20, f[1]*z+2), n, fill=tuple(int(v) for v in c) + (255,), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
    if 'loot' in r:
        for k, c, wd, hg in (('crate', (255, 170, 60, 255), 20, 28), ('pile', (255, 170, 60, 255), 28 if r['loot'].get('narrow') else 46, 74)):
            x, y = r['loot'][k]; d.rectangle(((x - wd) * z, (y - hg) * z, (x + wd) * z, y * z), outline=c, width=2); d.text(((x - wd) * z, y * z), 'caixote' if k == 'crate' else 'arcas', fill=c, font=F, stroke_width=2, stroke_fill=(0, 0, 0))
    for k, ps in r.get('marks', {}).items():
        for p in ps: dot(p, (255, 120, 255, 255), 3)
    if crop: im = im.crop(tuple(v * z for v in crop))
    im.save(out)
if __name__ == '__main__': mostra(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2)
