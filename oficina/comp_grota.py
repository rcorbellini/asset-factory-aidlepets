import json, numpy as np
from PIL import Image
from sam import Sam
a = np.array(Image.open('r26/trilha-grota_72.png').convert('RGB')); b = np.array(Image.open('r26/trilha-riacho_72.png').convert('RGB')); d = np.array(Image.open('r26/trilha-grota_71.png').convert('RGB'))
yy, xx = np.mgrid[0:432, 0:960]
m = (xx > 588) & (yy < 312) & ~((xx > 690) & (xx < 800) & (yy > 284)); a[m] = b[m]
q = (xx > 690) & (xx < 800) & (yy > 284) & (yy < 312) & (((xx - 740) / 41) ** 2 + ((yy - 318) / 31) ** 2 > 1); a[q] = b[q]  # só a copa da arvorezinha por cima da trilha
a[312:340, 612:692] = a[372:400, 588:668]  # a raiz do tronco torto some
# o galho morto da 71: a máscara do SAM trabalha em 376 x 600, então os pontos vão nessa grade
s = Sam('r26/trilha-grota_71.png', 'cpu'); P = lambda x, y: (x * 376 / 960, y * 600 / 432)
k = s.mask([P(575, 200), P(560, 130), P(505, 98)], neg=[P(450, 200), P(640, 200)]); k = np.array(Image.fromarray(k.astype('uint8') * 255).resize((960, 432), Image.NEAREST)) > 0
k &= (xx > 450) & (xx < 610) & (yy > 60) & (yy < 260); print(k.sum(), np.nonzero(k)[1].min(), np.nonzero(k)[1].max(), np.nonzero(k)[0].min(), np.nonzero(k)[0].max())
a[k] = d[k]
Image.fromarray(a).save('planta/salas5/trilha-grota.png')
O = json.load(open('p26.json'))
json.dump({'trilha-grota': {'cru': 1, 'w': 960, 'h': 432, 'n': 6, 'refs': ['planta/salas5/trilha-grota.png', 'r26/trilha-oco_72.png'], 'p': O['trilha-grota']['p']}}, open('p64.json', 'w'), ensure_ascii=False)
print(O['trilha-grota']['p'][330:])
