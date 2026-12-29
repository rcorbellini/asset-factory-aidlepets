"""pecas8.py: as plantas do barquinho (o da Praia, com a vela) e da ilha no horizonte, em quatro tamanhos"""
from salas6 import *
O8 = 'planta/salas8/'
mar = load('r60/ilha-mar_81.png')
def save8(n, a): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(O8 + n + '.png'); print(n)
# o barco: 176 px de casco, o mastro na popa e a vela listrada, três vezes na mesma pintura
a = np.zeros((H, W, 3)); a[:] = hx('#3f8f9a'); a[:] = a + 6 * noise(60, 10, 3)[..., None]
def barco(cx, y, lamp):
    X, Y = xx - cx, yy - y
    top = -26 - 10 * (np.abs(X) / 84) ** 2.4; fundo = 14 - 30 * (np.abs(X) / 84) ** 3
    casco = (np.abs(X) < 84) & (Y > top) & (Y < fundo); put(a, ndi.binary_dilation(casco, iterations=4), '#1c1f45'); put(a, casco, '#7a4a34'); put(a, casco & (X < -20), '#8f5a3e'); put(a, casco & (Y > -4), '#5e3a34')
    dentro = casco & (Y < top + 12) & (np.abs(X) < 74); put(a, dentro, '#3a2438'); put(a, casco & (Y < top + 5), '#c08a5a'); put(a, casco & (np.abs(Y + 10) < 2), '#4a2c30'); put(a, casco & (np.abs(Y - 2) < 2), '#4a2c30')
    mastro = (np.abs(X + 40) < 5) & (Y < -28) & (Y > -132); put(a, ndi.binary_dilation(mastro, iterations=4), '#1c1f45'); put(a, mastro, '#a8764a')
    u = np.clip((Y + 126) / 82, 0, 1); vela = (Y > -126) & (Y < -44) & (X > -34) & (X < -34 + 62 * np.sin(np.pi * (.12 + .82 * u)) + 4); put(a, ndi.binary_dilation(vela, iterations=4), '#1c1f45'); put(a, vela, '#efe3cf'); put(a, vela & ((Y // 20).astype(int) % 2 == 0), '#c2473f'); put(a, vela & (X < -24), '#b9a4b4', .5)
    flag = (Y > -146) & (Y < -132) & (X > -40) & (X < -40 + 30 - np.abs(Y + 139) * 2.4); put(a, ndi.binary_dilation(flag, iterations=3), '#1c1f45'); put(a, flag, '#eebb52')
    if lamp: g = ((X - 58) / 9) ** 2 + ((Y + 48) / 12) ** 2 < 1; p = (np.abs(X - 58) < 3) & (Y > -40) & (Y < -28); put(a, p, '#4a2c30'); put(a, ndi.binary_dilation(g, iterations=4), '#1c1f45'); put(a, g, '#ffd27a')
    esp = (((X) / 112) ** 2 + ((Y - 14) / 13) ** 2 < 1 + .2 * noise(12, 8, cx)) & (Y > 4); put(a, esp & ~casco, '#cfe6ee')
barco(150, 250, 0); barco(480, 250, 0); barco(810, 250, 1); save8('barco', a)
# a ilha: a mesma, cada vez mais perto, na linha do horizonte
a = mar.copy(); hz = 48
def ilha(cx, k):
    w, h = 30 * k, 9 * k; areia = ((xx - cx) / w) ** 2 + ((yy - hz) / (2.2 * k + 3)) ** 2 < 1; mata = (((xx - cx) / (w * .72)) ** 2 + ((yy - hz) / h) ** 2 < 1 + .25 * noise(10, 8, cx)) & (yy < hz + 1)
    put(a, ((xx - cx) / (w * 1.25)) ** 2 + ((yy - hz - 3) / (2 * k + 4)) ** 2 < 1, '#8fd0d2'); put(a, areia, '#efdfbb'); put(a, ndi.binary_dilation(mata, iterations=2), '#1c2f55'); put(a, mata, '#3f7a62'); put(a, mata & (xx < cx) & (yy < hz - h * .4), '#6b9a68')
    for d, t in ((-.34, 1.75), (.1, 2.1), (.42, 1.6))[:k + 0 if k < 3 else 3]:
        x = cx + d * w; put(a, (np.abs(xx - x - (hz - yy) * .12) < max(1, k)) & (yy < hz) & (yy > hz - h * t), '#6a4638'); put(a, ndi.binary_dilation((np.abs((yy - hz + h * t) - .02 * k * 0 - np.abs(xx - x - h * t * .12) * .45) < 1 + k) & (np.abs(xx - x - h * t * .12) < 5 * k), iterations=1), '#2f6a58')
for cx, k in ((110, 1), (300, 2), (540, 3), (820, 4)): ilha(cx, k)
save8('ilhas', a)
