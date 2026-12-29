"""tom_quente: a mesma pintura sob uma luz quente. A sombra azul vira a sombra da cor da coisa, e o que é azul de verdade (a água, a flor) fica. uso: tom_quente.py ENTRADA SAIDA [forca]"""
import sys
import numpy as np
from PIL import Image
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.array([[.2104542553, .793617785, -.0040720468], [1.9779984951, -2.428592205, .4505937099], [.0259040371, .7827717662, -.808675766]])
def lab(x): x = x / 255.; x = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); return np.cbrt(x @ M1.T) @ M2.T
def rgb(z): x = ((z @ np.linalg.inv(M2).T) ** 3) @ np.linalg.inv(M1).T; x = np.clip(x, 0, 1); return np.clip(np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055) * 255 + .5, 0, 255).astype('uint8')
def s(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def quente(art, k=1.):
    z = lab(np.asarray(art, float)); L, a, b = z[..., 0], z[..., 1], z[..., 2]; C = np.hypot(a, b)
    azul = s(-b, -.005, .03)                      # quanto puxa para o azul
    vivo = s(C, .075, .105)                       # a água e a hortênsia: o azul é delas
    teal = s(-a, .045, .075) * s(-b, .0, .02)     # a água funda
    puxa = k * (1 - np.maximum(vivo, teal) * .85)
    b = b + puxa * (.018 + .042 * azul)           # tudo ganha sol, e a sombra azul ganha mais
    a = a + puxa * azul * (-.012 * s(L, .35, .6) + .006 * (1 - s(L, .2, .4)))  # no gramado, verde; no traço, marrom
    L = L + k * .018 * s(L, .45, .8)
    m = 1 + .10 * k * s(b, .0, .05)
    return rgb(np.stack([L, a * m, b * m], -1))
if __name__ == '__main__': Image.fromarray(quente(Image.open(sys.argv[1]).convert('RGB'), float(sys.argv[3]) if len(sys.argv) > 3 else 1.)).save(sys.argv[2])
