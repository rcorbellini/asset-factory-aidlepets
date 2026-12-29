"""a folha de um chefão com a régua a partir do pé, para marcar os pontos. uso: regua.py CHAVE poses SAIDA [zoom]"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
k, ps, out = sys.argv[1:4]; z = int(sys.argv[4]) if len(sys.argv) > 4 else 4
ORDEM = [['a', 'e', 'b', 'c', 'd', 'r'], ['f', 'fe', 'fb', 'fc', 'fd', 'x']]
im = Image.open(f'chf/jogo/{k}.png'); j = json.load(open(f'chf/jogo/{k}.json')); (W, H), (px, py) = j['celula'], j['pe']; ps = ps.split(','); cols = min(3, len(ps)); lin = -(-len(ps) // cols)
cv = Image.new('RGB', (cols * W * z, lin * H * z), (88, 104, 82)); ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13); d = ImageDraw.Draw(cv, 'RGBA')
for n, p in enumerate(ps):
    r = next(i for i, l in enumerate(ORDEM) if p in l); c = ORDEM[r].index(p); q = im.crop((c * W, r * H, (c + 1) * W, (r + 1) * H)).resize((W * z, H * z), 0); ox, oy = n % cols * W * z, n // cols * H * z; cv.paste(q, (ox, oy), q)
    for x in range(-(px // 10) * 10, W - px, 10): X = ox + (px + x) * z; d.line((X, oy, X, oy + H * z), fill=(255, 255, 255, 120 if x % 50 == 0 else 34)); (x % 20 == 0) and d.text((X + 1, oy + H * z - 16), str(x), font=ft, fill=(255, 255, 120))
    for y in range(-(py // 10) * 10, H - py, 10): Y = oy + (py + y) * z; d.line((ox, Y, ox + W * z, Y), fill=(255, 255, 255, 120 if y % 50 == 0 else 34)); (y % 20 == 0) and d.text((ox + 2, Y - 14), str(y), font=ft, fill=(255, 255, 120))
    d.text((ox + 40, oy + 4), f'{k} {p}', font=ft, fill=(255, 255, 255)); d.rectangle((ox, oy, ox + W * z - 1, oy + H * z - 1), outline=(0, 0, 0))
cv.save(out); print(cv.size)
