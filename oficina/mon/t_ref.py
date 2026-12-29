import sys; sys.path.insert(0, '.')
from mon.ref import referencia, caixas
from PIL import Image
T = [('r83/gosma_82.png', 1), ('r83/morcego_83.png', 0), ('r83/besouro_83.png', 1), ('r83/fantasma_82.png', 0), ('r83/cogumelo_83.png', 2), ('r83/cogumelinho_82.png', 3), ('r83/lesma_82.png', 1), ('r81/joaninha_82.png', 0), ('r81/caranguejo_82.png', 1), ('r81/magmazinho_81.png', 2)]
q = Image.new('RGB', (5 * 388, 2 * 324), (20, 20, 24))
for j, (f, i) in enumerate(T): r, t = referencia(f, i); q.paste(r, (j % 5 * 388, j // 5 * 324)); print(f, i, t, caixas(Image.open(f).convert('RGB')))
q.resize((q.width // 2, q.height // 2), Image.LANCZOS).save('/tmp/claude-1000/s/905935378736/scratchpad/fum/ref.png')
