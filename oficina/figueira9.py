"""figueira9.py: a figueira em cima do muro do pátio, com as raízes escorrendo pelas pedras (a lore das Ruínas)"""
from salas6 import *
import runpy, sys
src = open('salas6c.py').read(); i = src.index('def sala('); ns = dict(globals()); head = src[:src.index("only = sys.argv")]; exec(compile(head, 'salas6c', 'exec'), ns)
save0 = ns['save'] if 'save' in ns else save; ns['save'] = lambda n, a: ns.__setitem__('_a', a)
ns['sala']('figueira', 4, 'C-cd_92', 146, ('A-cd_92', 'C-cd_92'), lambda a: None)
a = ns['_a']; r = np.random.default_rng(3); cx = 484
shadow(a, 520, 252, 150, 12, .42)
fila = [(224, 250, 366, 612), (198, 224, 380, 604), (172, 198, 402, 580)]
for j, (ya, yb, x0, x1) in enumerate(fila):
    x = x0
    while x < x1:
        w = int(r.integers(36, 54)); w = min(w, x1 - x); 
        if w < 16: break
        m = poly((x + 1, ya + r.integers(0, 3)), (x + w - 2, ya + r.integers(0, 3)), (x + w - 2, yb - 1), (x + 1, yb - 1)); put(a, ndi.binary_dilation(m, iterations=2), '#2a2850'); t = ['#c9b9b6', '#bcaab0', '#d6c8bf'][r.integers(0, 3)]; put(a, m, t); put(a, m & (yy < ya + 7), '#e6d9cc'); put(a, m & (xx > x + w - 9), '#9a8aa2'); put(a, m & (yy > yb - 6), '#a897a8'); put(a, m & (noise(9, 7, 40 + x) > .95), '#7f9455'); x += w
def tubo(pts, r0, r1, cols=('#2a2145', '#8f7a78', '#c4ad9c', '#e4d3bd')):
    P = np.array(pts, float); t = np.linspace(0, 1, 90); n = len(P) - 1; best = np.full((H, W), 9.); side = np.zeros((H, W))
    from scipy.interpolate import CubicSpline
    u = np.linspace(0, 1, len(P)); fx, fy = CubicSpline(u, P[:, 0]), CubicSpline(u, P[:, 1])
    for q in t:
        rr = r0 + (r1 - r0) * q; x, y = fx(q), fy(q); d = np.hypot(xx - x, yy - y) / rr; k = d < best; best[k] = d[k]; side[k] = ((xx - x) / rr)[k]
    m = lo((best < 1)[::2, ::2]); put(a, ndi.binary_dilation(m, iterations=2), cols[0]); put(a, m, cols[2]); put(a, m & (side > .3), cols[1]); put(a, m & (side < -.35), cols[3])
for p, q0, q1 in ([[(470, 176), (440, 190), (424, 224), (404, 258)], 11, 5], [[(480, 178), (462, 206), (458, 232), (446, 262)], 12, 5], [[(494, 178), (504, 206), (500, 236), (514, 264)], 12, 5], [[(504, 176), (538, 190), (552, 222), (574, 256)], 11, 5], [[(488, 180), (484, 210), (478, 240), (484, 262)], 8, 4]): tubo(p, q0, q1)
tubo([(486, 190), (490, 160), (482, 130), (492, 100)], 23, 15); tubo([(488, 128), (456, 108), (430, 92)], 10, 6); tubo([(490, 124), (524, 104), (548, 88)], 10, 6)
copa = np.zeros((H, W), bool)
for x, y, rx, ry in ((484, 54, 92, 42), (416, 84, 58, 32), (552, 82, 60, 32), (448, 44, 56, 32), (526, 42, 56, 32), (488, 88, 66, 24)): copa |= ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 < 1 + .22 * noise(12, 10, x)
put(a, ndi.binary_dilation(copa, iterations=3), '#1a2046'); put(a, copa, '#2c4a54'); luz = noise(22, 14, 77) - (xx - 484) / 130 - (yy - 62) / 42
put(a, copa & (luz > .1), '#46705c'); put(a, copa & (luz > .9), '#6f9560'); put(a, copa & (luz > 1.7), '#9bb46e'); put(a, copa & ~ndi.binary_erosion(copa, iterations=2), '#1a2046')
for k in range(15):
    x, y = r.integers(380, 588), r.integers(34, 108)
    if copa[y, x]: put(a, ((xx - x) / 6) ** 2 + ((yy - y) / 7) ** 2 < 1, '#2a1a45'); put(a, ((xx - x) / 4) ** 2 + ((yy - y + 1) / 5) ** 2 < 1, '#8a4a80')
for x, y in ((430, 282), (462, 300), (520, 288), (556, 304), (598, 280), (398, 302)): put(a, ((xx - x) / 7) ** 2 + ((yy - y) / 6) ** 2 < 1, '#2a1a45'); put(a, ((xx - x) / 5) ** 2 + ((yy - y + 1) / 4) ** 2 < 1, '#8a4a80'); put(a, ((xx - x + 1) / 2) ** 2 + ((yy - y + 2) / 2) ** 2 < 1, '#c07fa8')
save('ruinas-figueira9', a)
