"""põe as coisas do rancho na pintura do lugar, no tamanho da cena, para ver a proporção. uso: prova_rancho.py SAIDA chave_semente:tam:x:y ..."""
import sys; sys.path.insert(0, 'itens')
from icone import *
fundo = Image.open(os.path.expanduser('~/aidlepets-bichinhos/docs/cenas/rancho/' + ('pintura.png' if os.path.exists(os.path.expanduser('~/aidlepets-bichinhos/docs/cenas/rancho/pintura.png')) else 'scene.png'))).convert('RGBA')
for t in sys.argv[2:]:
    k, tam, x, y = t.split(':'); tam = int(tam); im = icone(f'r202/{k}.png' if '/' not in k else k, 64, pedra=False, folga=(64 - tam) / 2, cores=40, pe=2, sombra=True); q = Image.fromarray(im); fundo.alpha_composite(q, (int(float(x) * 376) - 32, int(y) * 2 - 62))
fundo = fundo.crop((0, 120, 376, 460)); fundo.resize((fundo.width * 3, fundo.height * 3), Image.NEAREST).convert('RGB').save(sys.argv[1]); print(fundo.size)
