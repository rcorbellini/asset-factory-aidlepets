"""A bancada: da pintura às camadas. Cada lugar é um arquivo em lugares/<lugar>.py que usa a classe Lugar."""
import sys, json, heapq, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path.home() / 'aidlepets-bosque/scripts'))
from reduz import reduz
from sam import Sam
import cena_pintada as cp
W, H = 376, 600
DOCS = Path.home() / 'aidlepets-bosque/docs/cenas'
TMP = Path('/tmp/claude-1000/s/905935378736/scratchpad')
def poly(*p):
    im = Image.new('1', (W, H)); ImageDraw.Draw(im).polygon(p, fill=1); return np.array(im)
def box(a, b, c, d): return poly((a, b), (c, b), (c, d), (a, d))
def grow(m, n=1): return cp.grow(m, n)
def shrink(m, n=1): return ~cp.grow(~m, n)
def comps(mask):
    """componentes ligados: lista de máscaras, da maior para a menor"""
    lab = np.zeros(mask.shape, int); n = 0; out = []
    for y, x in np.argwhere(mask):
        if lab[y, x]: continue
        n += 1; st = [(y, x)]; lab[y, x] = n; c = 0
        while st:
            v, u = st.pop(); c += 1
            for b, a in ((v-1, u), (v+1, u), (v, u-1), (v, u+1)):
                if 0 <= b < H and 0 <= a < W and mask[b, a] and not lab[b, a]: lab[b, a] = n; st.append((b, a))
        out.append((c, n))
    return [(c, lab == k) for c, k in sorted(out, reverse=True)]
def keep(mask, size=0, at=None):
    """só os pedaços grandes, ou só o que contém o ponto"""
    r = np.zeros_like(mask)
    for c, m in comps(mask):
        if (at and m[at[1], at[0]]) or (not at and c >= size): r |= m
    return r
def fillholes(mask, size=60):
    r = mask.copy()
    for c, m in comps(~mask):
        if c < size: r |= m
    return r
def tufts(art, mask, n):
    """reparte a folhagem em n cachos: as sementes se afastam e a divisa cai nas frestas escuras"""
    ys, xs = np.nonzero(mask)
    if n <= 1 or len(ys) < 40: return [mask]
    P = np.stack([ys, xs], 1).astype(float); C = [P[np.argmin(P[:, 0] + P[:, 1])]]
    while len(C) < n: C.append(P[np.argmax(np.min([((P - c) ** 2).sum(1) for c in C], 0))])
    C = np.array(C)
    for _ in range(12):
        o = np.argmin([((P - c) ** 2).sum(1) for c in C], 0); C = np.array([P[o == i].mean(0) if (o == i).any() else C[i] for i in range(n)])
    L = art.astype(int).sum(2); lo, mi = np.percentile(L[mask], [18, 40]); cost = np.where(L <= lo, 14, np.where(L <= mi, 4, 1))
    own = np.full(mask.shape, -1); q = []
    for i, c in enumerate(C):
        k = np.argmin(((P - c) ** 2).sum(1)); heapq.heappush(q, (0, int(ys[k]), int(xs[k]), i))
    while q:
        d, y, x, i = heapq.heappop(q)
        if own[y, x] >= 0: continue
        own[y, x] = i
        for v, u in ((y-1, x), (y+1, x), (y, x-1), (y, x+1)):
            if 0 <= v < H and 0 <= u < W and mask[v, u] and own[v, u] < 0: heapq.heappush(q, (d + int(cost[v, u]), v, u, i))
    r = [own == i for i in range(n)]
    left = mask & (own < 0)
    if left.any(): r[0] = r[0] | left if len(comps(left)) and False else r[0]
    return [m for m in r if m.sum() > 12]
class Lugar:
    def __init__(self, place, src, k1=170, k2=70, dev=None):
        self.place = place; self.src = src; self.sam = Sam(src, dev)
        f = Path('cache') / f'{place}-{self.sam.key}-{k1}-{k2}.png'
        if not f.exists(): reduz(Image.open(src), k1=k1, k2=k2).save(f)
        self.art = np.array(Image.open(f).convert('RGB')); self.layer = np.zeros((H, W), 'uint8'); self.n = 1
        self.r = {'gap': 3, 'pieces': {}, 'edges': [], 'moves': [], 'lights': [], 'glows': {}, 'contacts': [], 'marks': {}, 'spawns': {'monsters': [], 'pets': []}}
        self.want = []
    def s(self, *pts, neg=(), box=None, pick=None): return self.sam.mask(pts, neg, box, pick)
    def new(self, mask):
        self.n += 1; self.layer[mask] = self.n; return self.n
    def fix(self, mask, colour):  # retoque da pintura
        self.art[mask] = colour
    def ground(self, mask, holes=60, bits=60, block=None):
        if block is not None: mask = mask & ~block
        self.layer[self.layer == 1] = 0; m = keep(fillholes(mask, holes), bits)
        if block is not None: m &= ~block
        self.layer[m] = 1; return m
    def light(self):
        a = self.art.astype(int); return (a[..., 0] * 3 + a[..., 1] * 6 + a[..., 2]) // 10
    def piece(self, name, role, foot, radius, mask, crown=None, leaves=0, sway=1, near=None, climb=None, fruits=None, picks=None, extra=None):
        """corpo e cachos. `crown` é a folhagem dentro da máscara; `near` é perto de onde os pés param."""
        mask = keep(mask, 30); p = {'role': role, 'foot': list(foot), 'radius': list(radius)}
        tips = tufts(self.art, crown & mask, leaves) if crown is not None and leaves else []
        moving = np.logical_or.reduce(tips) if tips else np.zeros_like(mask)
        body = mask & ~moving
        if body.sum() < 6: body = mask & moving & (np.arange(H)[:, None] >= np.nonzero(mask)[0].max() - 2); tips = [t & ~body for t in tips]
        p['body'] = [self.new(body)]
        if tips: p['leaves'] = [self.new(t) for t in tips]; p['sway'] = sway
        if climb: p['climb'] = climb
        if fruits: p['fruits'] = [list(f) for f in fruits]
        if picks: p['picks'] = [self.new(f) for f in picks]
        if extra: p.update(extra)
        self.r['pieces'][name] = p
        if near: self.want.append((p, near))
        return p
    def edge(self, mask, n=1):
        for t in tufts(self.art, mask & (self.layer == 0), n): self.r['edges'].append(self.new(t))
    def move(self, kind, mask, piece=None, split=False, **spec):
        parts = [m for c, m in comps(mask) if c >= 8] if split else [mask]
        for m in parts:
            if m.sum() < 8: print('VAZIO', kind); continue
            d = {'move': kind, 'layers': [self.new(m)], **spec}
            if piece: d['piece'] = piece
            self.r['moves'].append(d)
    def glow(self, kind, size, color, *pts, light=None):
        hexa = {'lamp': ('#ffb45a', 22), 'window': ('#ffc46a', 18), 'fire': ('#ff9a3c', 20), 'lava': ('#ff6a2a', 30)}.get(kind) or ('#%02x%02x%02x' % tuple(color), 16)
        self.r['glows'][kind] = {'size': list(size), 'color': list(color), 'light': list(light or hexa)}; self.r['lights'] += [[*p, kind] for p in pts]
    def contact(self, role, point, near):
        c = {'role': role, 'point': list(point)}; self.r['contacts'].append(c); self.want.append((c, near))
    def walk(self):
        g = self.layer == 1; w = g & ~grow(~g, self.r['gap']); w[:self.r.get('walk_from', 0)] = False; return w
    def free(self):
        """onde os pés param de verdade: as células que o passeio da página considera livres, ligadas ao meio"""
        w = self.walk(); yy, xx = np.mgrid[0:H, 0:W]
        for p in self.r['pieces'].values():
            if p['role'] in ('float', 'hoist', 'tool', 'ground'): continue
            (x, y), (a, b) = p['foot'], p['radius']; w &= ((xx - x) / (a + 5)) ** 2 + ((yy - y) / (b + 4)) ** 2 > 1
        c = np.zeros((150, 94), bool)
        for j in range(22, 139):
            for i in range(6, 88): c[j, i] = w[j*4:j*4+4, i*4:i*4+4].mean() > .8
        st = [(75, 47)]; seen = np.zeros_like(c)
        while st:
            j, i = st.pop()
            if not (0 <= j < 150 and 0 <= i < 94) or seen[j, i] or not c[j, i]: continue
            seen[j, i] = True; st += [(j+1, i), (j-1, i), (j, i+1), (j, i-1)]
        return seen
    def snap(self, near, cells=None):
        c = np.argwhere(self.free() if cells is None else cells); k = np.argmin((c[:, 1] * 4 + 2 - near[0]) ** 2 + (c[:, 0] * 4 + 2 - near[1]) ** 2)
        return [int(c[k][1] * 4 + 2), int(c[k][0] * 4 + 2)]
    def ring(self, kinds, n=16, out=16, fixed=None, lo=70):
        """os pontos de nascimento: o fim do chão livre em cada lado, um pouco para dentro da moldura"""
        w = self.walk(); w = keep(w, at=(188, 300)); fixed = fixed or {}; spots = []
        for k in range(n):
            a = k * 2 * np.pi / n; dx, dy = np.cos(a) * 180, np.sin(a) * 224; L = np.hypot(dx, dy); dx, dy = dx / L, dy / L; last = 0
            for t in range(0, 330):
                x, y = round(188 + dx * t), round(300 + dy * t)
                if 0 <= x < W and 0 <= y < H and w[y, x]: last = t
            x, y = 188 + dx * (last + out), 300 + dy * (last + out)
            at = [int(np.clip(round(x), 5, W - 6)), int(np.clip(round(y), lo, H - 6))]
            if k in fixed: at = list(fixed[k][:2])
            kind = fixed[k][2] if k in fixed and len(fixed[k]) > 2 else kinds[k] if isinstance(kinds, (list, tuple)) else kinds
            spots.append({'at': at, 'kind': kind})
        self.r['spawns']['monsters'] = spots
    def homes(self, *pts):
        c = self.free(); self.r['spawns']['pets'] = [self.snap(p, c) for p in pts]
    def spots(self, c):
        """o caixote à esquerda e as arcas à direita: na beira do chão livre, fora das rotas, dos contatos e das pílulas da tela"""
        w = self.walk(); ways = cp.routes(w, self.r['spawns']['monsters']); P = []
        for q in ways:
            for (a, b), (x, y) in zip(q, q[1:]):
                n = max(1, int(np.hypot(x - a, y - b) // 6)); P += [(a + (x - a) * i / n, b + (y - b) * i / n) for i in range(n + 1)]
        P = np.array(P or [(188, 300)]); K = np.array([d['approach'] for d, _ in self.want] or [(188, 300)])
        def pick(side, wd, hg, other=None):
            best = None
            for j, i in np.argwhere(c):
                x, y = i * 4 + 2, j * 4 + 2
                if (x - 188) * side < 60 or not 150 <= y <= 470 or not w[y - 8:y + 1, max(0, x - wd // 2):x + wd // 2].all(): continue
                lane = np.min(np.maximum(abs(P[:, 0] - x) / (wd / 2 + 9), abs(P[:, 1] - (y - hg / 3)) / (hg / 2 + 5))); near = np.min(np.hypot(K[:, 0] - x, K[:, 1] - y))
                over = (self.layer[max(0, y - hg):y, max(0, x - wd // 2):x + wd // 2] != 1).mean()
                sc = min(lane, 1.3) * 100 - over * 160 + min(near, 40) + abs(x - 188) * .25 - abs(y - 300) * .05
                if best is None or sc > best[0]: best = (sc, [int(x), int(y)], lane)
            return best
        a, b = pick(-1, 40, 28), pick(1, 92, 60); t = pick(1, 56, 70)
        if b is None or (t and t[2] > b[2] + .2): b = t; n = True
        else: n = False
        print('caixote', a, 'arcas', b, 'torre' if n else '')
        return {'crate': a[1], 'pile': b[1], **({'narrow': True} if n else {})}
    def save(self):
        c = self.free()
        for d, near in self.want:
            d['approach'] = q = self.snap(near, c); far = np.hypot(q[0] - near[0], q[1] - near[1])
            if far > 24: print('LONGE', d.get('role'), d.get('foot') or d.get('point'), 'queria', near, 'ficou', q)
        for p in self.r['pieces'].values():  # atrás da peça, onde ele se esconde
            if p['role'] not in ('bush', 'tree', 'pine', 'berrybush', 'boulder', 'crate', 'haystack'): continue
            (x, y), (a, b) = p['foot'], p['radius']; q = [(abs(i*4+2-x) + abs(j*4+2-(y-b-8)), i, j) for j, i in np.argwhere(c) if abs(i*4+2-x) <= a + 2 and y - b - 26 <= j*4+2 <= y - b - 3]
            if q: _, i, j = min(q); p['hide'] = [int(i*4+2), int(j*4+2)]
        if not self.r['spawns']['pets']: self.homes((130, 250), (246, 250), (110, 330), (266, 330), (150, 390), (226, 390), (188, 220), (188, 420))
        if 'loot' not in self.r and self.place not in ('rancho', 'feira', 'campo', 'arena'): self.r['loot'] = self.spots(c)
        f = DOCS / self.place; f.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.art).quantize(256, method=Image.Quantize.MEDIANCUT).convert('RGB') if False else None
        Image.fromarray(self.art).save(f / 'pintura.png', optimize=True)
        im = Image.fromarray(self.layer, 'P'); rnd = np.random.default_rng(7); pal = rnd.integers(60, 250, (256, 3)); pal[0] = (24, 20, 34); pal[1] = (214, 206, 170)
        im.putpalette(pal.astype('uint8').tobytes()); im.save(f / 'camadas.png', optimize=True)
        for k in ('edges', 'moves', 'marks'):
            if not self.r[k]: self.r.pop(k)
        (f / 'receita.json').write_text(dump(self.r)); print(self.place, 'camadas', self.n, {k: (p['foot'], p.get('approach')) for k, p in self.r['pieces'].items()})
def dump(r):
    """JSON com um item por linha: dá para editar à mão e comparar no git"""
    j = lambda v: json.dumps(v, ensure_ascii=False)
    out = []
    for k, v in r.items():
        if isinstance(v, dict) and v and all(isinstance(q, (dict, list)) for q in v.values()):
            out.append(f' "{k}": {{\n' + ',\n'.join(f'  "{a}": ' + (j(b) if not (isinstance(b, list) and b and isinstance(b[0], dict)) else '[\n' + ',\n'.join('   ' + j(q) for q in b) + '\n  ]') for a, b in v.items()) + '\n }')
        elif isinstance(v, list) and v and isinstance(v[0], (dict, list)): out.append(f' "{k}": [\n' + ',\n'.join('  ' + j(q) for q in v) + '\n ]')
        else: out.append(f' "{k}": {j(v)}')
    return '{\n' + ',\n'.join(out) + '\n}\n'
def grade(src, out, crop=None, z=2, step=20):
    """a pintura com a régua em pixels da arte (376 x 600)"""
    im = Image.open(src).convert('RGB'); im = im.resize((W * 2, H * 2), 0) if im.width == 376 else im.resize((W * 2, H * 2), Image.BOX) if im.width != 752 else im
    x0, y0, x1, y1 = crop or (0, 0, W, H); im = im.crop((x0 * 2, y0 * 2, x1 * 2, y1 * 2)).resize(((x1 - x0) * z, (y1 - y0) * z), 0 if z >= 2 else 4); d = ImageDraw.Draw(im, 'RGBA')
    for x in range(-(-x0 // step) * step, x1, step):
        d.line(((x - x0) * z, 0, (x - x0) * z, im.height), fill=(255, 255, 255, 60 if x % 100 else 150)); d.text(((x - x0) * z + 2, 1), str(x), fill=(255, 255, 120, 255))
    for y in range(-(-y0 // step) * step, y1, step):
        d.line((0, (y - y0) * z, im.width, (y - y0) * z), fill=(255, 255, 255, 60 if y % 100 else 150)); d.text((1, (y - y0) * z + 1), str(y), fill=(120, 255, 255, 255))
    im.save(out)
def clone(l, m, dx, dy):
    """tapa um pedaço da pintura com o chão ao lado"""
    y, x = np.nonzero(m); l.art[y, x] = l.art[np.clip(y + dy, 0, H - 1), np.clip(x + dx, 0, W - 1)]
def disc(x, y, r, s=None):
    yy, xx = np.mgrid[0:H, 0:W]; return ((xx - x) / r) ** 2 + ((yy - y) / (s or r)) ** 2 <= 1
def lantern(l, x, y, warm=(255, 186, 92), rings=((36, 25, .10), (25, 18, .13), (17, 12, .16)), shade=(8, 4)):
    """o lampião do Bosque na névoa, com o pé em (x, y): a poça de luz em degraus no chão, a sombra de contato e a peça"""
    b = DOCS.parent / 'cenas/bosque'; src = np.array(Image.open(b / 'pintura.png').convert('RGB')); lay = np.array(Image.open(b / 'camadas.png'))
    p = json.loads((b / 'receita.json').read_text())['pieces']['lamp']; ys, xs = np.nonzero(np.isin(lay, p['body'])); fx, fy = p['foot']
    a = l.art.astype(float)
    for rx, ry, k in rings: m = disc(x, y - 3, rx, ry); a[m] = a[m] * (1 - k) + np.array(warm) * k
    m = disc(x, y, *shade); a[m] = a[m] * .84
    l.art[:] = a.round().astype('uint8'); out = np.zeros((H, W), bool)
    for v, u in zip(ys, xs): l.art[v - fy + y, u - fx + x] = src[v, u]; out[v - fy + y, u - fx + x] = True
    return out
