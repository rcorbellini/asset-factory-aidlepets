"""regua.py SAIDA itens...  (item = arquivo:celula) mostra células de 144x144 em 4x com régua no pé (72,132)"""
import sys
from PIL import Image, ImageDraw
def main(out, esc, cols=4, z=4, cell=144, pe=(72, 132), dx=(22, 122), dy=(34, 144)):
    w, h = (dx[1]-dx[0])*z, (dy[1]-dy[0])*z; rows = -(-len(esc)//cols)
    cv = Image.new('RGB', (cols*(w+40), rows*(h+16)), '#8b88a6'); d = ImageDraw.Draw(cv)
    for i, s in enumerate(esc):
        n, c = s.rsplit(':', 1); c = int(c); im = Image.open(f'corte/{n}.png'); per = im.width // cell
        x0, y0 = c % per * cell, c // per * cell; q = im.crop((x0+dx[0], y0+dy[0], x0+dx[1], y0+dy[1])).resize((w, h), Image.NEAREST)
        ox, oy = i % cols * (w+40) + 40, i // cols * (h+16) + 16; cv.paste(q, (ox, oy), q); d.text((ox, oy-14), s, fill='#fff')
        for k in range(0, 101, 10):
            Y = oy + (pe[1]-dy[0]-k)*z; d.line((ox-10, Y, ox-2, Y), fill='#fff')
            if k % 20 == 0: d.text((ox-36, Y-6), str(k), fill='#fff')
        for k in range(-50, 51, 10): X = ox + (pe[0]-dx[0]+k)*z; d.line((X, oy+h-(12 if k % 50 == 0 else 6), X, oy+h), fill='#ffee88')
    cv.save(out); print(cv.size)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
