"""a cor do elemento: a região principal de cada espécie troca de rampa pela luz; o resto da pintura fica. A região sai da paleta curta: faixas de matiz (graus), saturação e brilho mínimos"""
import numpy as np
RAMPA = {
 'brasa': ('#2a0a18', '#7a1a26', '#b8322c', '#e2583a', '#f6924a', '#ffc878', '#fff2c8'), 'mare': ('#0e1c44', '#1e4484', '#2f76c4', '#4aa6e2', '#86d2f2', '#c8f0fa', '#ffffff'),
 'folha': ('#0c2a26', '#1a5236', '#2f8040', '#58ae4a', '#96d25e', '#d0ee94', '#f8ffd8'), 'raio': ('#3a2410', '#7c4e14', '#b8821a', '#e6b426', '#fbdc4e', '#fff2a0', '#fffbe0'),
 'sombra': ('#1a0e36', '#3c2270', '#6238a6', '#8e58d2', '#b98af0', '#dcc0ff', '#f6eaff'), 'rocha': ('#1c2230', '#3e4858', '#626f80', '#8a97a6', '#b2bdc8', '#d6dde4', '#f6f8fa'),
}
LUZ = np.array([.3, .59, .11])
def rgb(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)
def cor(el, L):
    """a cor da rampa na luz pedida (0 a 1)"""
    r = np.array([rgb(h) for h in RAMPA[el]]); l = r @ LUZ / 255; return np.array([np.interp(L, l, r[:, i]) for i in range(3)])
def hsv(c):
    c = np.asarray(c, float) / 255; mx, mn = c.max(), c.min(); d = mx - mn
    if d < 1e-6: return 0., 0., mx
    r, g, b = c; h = ((g - b) / d % 6 if mx == r else (b - r) / d + 2 if mx == g else (r - g) / d + 4) * 60; return h, d / mx, mx
def regiao(pal, faixas, smin=.25, vmin=.1):
    """as cores da paleta que são da região: [(h0, h1)], com h0 > h1 quando passa pelo vermelho"""
    out = []
    for c in pal:
        h, s, v = hsv(c)
        for f in faixas:
            h0, h1 = f[0], f[1]; sm = f[2] if len(f) > 2 else smin; vm = f[3] if len(f) > 3 else vmin; sM = f[4] if len(f) > 4 else 1.1
            if (h0 <= h <= h1 if h0 <= h1 else h >= h0 or h <= h1) and sm <= s <= sM and v >= vm: out.append(tuple(int(x) for x in c)); break
    return out
LIFT = {'raio': .09, 'rocha': .05}  # o amarelo escuro vira marrom, e o cinza escuro some no chão: os dois sobem um pouco
def pinta(q, reg, el, estica=1.0, sobe=0.0):
    """troca as cores da região pela rampa do elemento, na luz de cada uma"""
    if el is None or not reg: return q
    q = q.copy(); r = np.array(reg, float); L = r @ LUZ / 255; m0 = L.mean(); sobe += LIFT.get(el, 0); a = q[..., 3] > 0
    for c, l in zip(reg, L):
        n = cor(el, float(np.clip((l - m0) * estica + m0 + sobe, .05, .98))); q[a & (q[..., :3] == np.array(c, 'uint8')).all(-1), :3] = n.round()
    return q
