import sys, glob, os
from PIL import Image, ImageDraw
fs = sys.argv[2].split(',') if len(sys.argv) > 2 else sorted(os.path.basename(f)[:-4] for f in glob.glob('mon/ref/*.png'))
n = 8; q = Image.new('RGB', (n * 194, -(-len(fs) // n) * 162), (20, 20, 24)); d = ImageDraw.Draw(q)
for j, f in enumerate(fs): x, y = j % n * 194, j // n * 162; q.paste(Image.open(f'mon/ref/{f}.png').resize((192, 160), Image.LANCZOS), (x, y)); d.text((x + 3, y + 2), f, fill=(20, 20, 40))
q.save(sys.argv[1]); print(q.size)
