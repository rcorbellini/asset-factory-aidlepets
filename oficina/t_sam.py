import time, numpy as np
from PIL import Image
from sam import Sam
t = time.time(); s = Sam('r6/vulcao_e_61.png', 'cpu')
im = np.array(Image.open('r6/vulcao_e_61.png').convert('RGB').resize((376, 600), Image.NEAREST)).astype(int)
sh = [((95, 265), (250, 80, 80)), ((40, 125), (80, 250, 80)), ((85, 32), (80, 80, 250)), ((188, 300), (250, 250, 80))]
for (x, y), c in sh:
    m = s.mask([(x, y)]); print(x, y, m.sum(), round(time.time() - t, 1)); im[m] = (im[m] + np.array(c)) // 2
Image.fromarray(im.astype('uint8')).resize((752, 1200), 0).save('/tmp/claude-1000/s/905935378736/scratchpad/zz.png')
