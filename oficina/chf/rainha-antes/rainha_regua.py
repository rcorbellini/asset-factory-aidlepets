"""a régua das quatro poses do pescoço de um filho (ou do corpo), a partir do pé. uso: rainha_regua.py FILHO|corpo SAIDA [zoom] [colunas]"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
k, out = sys.argv[1:3]; z = int(sys.argv[3]) if len(sys.argv) > 3 else 3; R = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes'); r = json.load(open(f'{R}/receita.json'))['rainha']; e = r['corpo'] if k == 'corpo' else r['filhos'][k]
im = Image.open(f'{R}/rainha/{k}.png'); (W, H), (px, py) = e['celula'], e['pe']; n = im.width // W * (im.height // H); cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4; lin = -(-n // cols); cv = Image.new('RGB', (cols * W * z, lin * H * z), (88, 104, 82)); d = ImageDraw.Draw(cv, 'RGBA'); ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
for i in range(n):
    c, l = i % (im.width // W), i // (im.width // W); q = im.crop((c * W, l * H, (c + 1) * W, (l + 1) * H)).resize((W * z, H * z), 0); ox, oy = i % cols * W * z, i // cols * H * z; cv.paste(q, (ox, oy), q)
    for x in range(-(px // 10) * 10, W - px, 10): X = ox + (px + x) * z; d.line((X, oy, X, oy + H * z), fill=(255, 255, 255, 120 if x % 50 == 0 else 30)); (x % 20 == 0) and d.text((X + 1, oy + H * z - 15), str(x), font=ft, fill=(255, 255, 120))
    for y in range(-(py // 10) * 10, H - py, 10): Y = oy + (py + y) * z; d.line((ox, Y, ox + W * z, Y), fill=(255, 255, 255, 120 if y % 50 == 0 else 30)); (y % 20 == 0) and d.text((ox + 2, Y - 13), str(y), font=ft, fill=(255, 255, 120))
    d.rectangle((ox, oy, ox + W * z - 1, oy + H * z - 1), outline=(0, 0, 0))
cv.save(out); print(cv.size, 'célula', W, H, 'pé', px, py)
