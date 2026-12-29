"""os dois fundos na grade da tela: o celeiro (128 × 104, a câmera sobe 8) e a barraca (128 × 96, com o balcão embaixo da máquina)"""
import sys; sys.path.insert(0, 'itens')
from icone import *
DEST = os.path.expanduser('~/aidlepets-bichinhos/docs/cenas/itens')
def grade(a, W=128, H=112, cores=56):
    c = encolhe(Image.fromarray(a), W, H); im = np.dstack([np.asarray(c).clip(0, 255).astype('uint8'), np.full((H, W), 255, 'uint8')]); paleta([im], cores, 5); return im
a = np.asarray(Image.open('r207/palco-ovo_1.png').convert('RGB')).copy(); print(a.shape); a[0:330, 572:632] = a[0:330, 500:560]  # a corda com o laço sai: a parede de tábuas deitadas continua
ovo = grade(a)[:104]; Image.fromarray(ovo).save(f'{DEST}/palco-ovo.png', optimize=True)
b = grade(np.asarray(Image.open('r207/palco-capsula_1.png').convert('RGB'))); cima = np.repeat(b[:1], 7, 0); cap = np.concatenate([cima, b])[:96]; Image.fromarray(cap).save(f'{DEST}/palco-capsula.png', optimize=True)
z = 5; t = Image.new('RGB', (128 * z * 2 + 10, 104 * z)); t.paste(Image.fromarray(ovo).convert('RGB').resize((128 * z, 104 * z), 0), (0, 0)); t.paste(Image.fromarray(cap).convert('RGB').resize((128 * z, 96 * z), 0), (128 * z + 10, 0)); t.save(sys.argv[1]); print(ovo.shape, cap.shape)
