"""cada desenho da folha ampliado com a régua (de 8 em 8), para medir os `pontos`. uso: grade.py SAIDA folha zoom colunas chaves..."""
import sys, os, json
from PIL import Image, ImageDraw
D = os.path.expanduser('~/aidlepets-bichinhos/docs/cenas/itens'); R = json.load(open(f'{D}/receita.json'))
def casa(folha, k):
    f = R['folhas'][folha]; n = f['lados'][0]; i = f['chaves'].index(k); sh = Image.open(f'{D}/{folha}.png').convert('RGBA'); c = f['colunas']; return sh.crop((i % c * n, i // c * n, i % c * n + n, i // c * n + n))
def peca(k): x, y, w, h = R['pecas'][k][:4]; return Image.open(f'{D}/pecas.png').convert('RGBA').crop((x, y, x + w, y + h))
if __name__ == '__main__':
    saida, folha, z, cols, *ks = sys.argv[1:]; z, cols = int(z), int(cols); ims = [(k, peca(k) if folha == 'pecas' else casa(folha, k)) for k in ks]
    n = max(max(i.size) for _, i in ims); W = n * z + 26; t = Image.new('RGB', (cols * W, -(-len(ims) // cols) * (W + 4)), '#20243a'); d = ImageDraw.Draw(t)
    for i, (k, im) in enumerate(ims):
        x, y = i % cols * W + 20, i // cols * (W + 4) + 14; d.rectangle((x, y, x + im.width * z, y + im.height * z), fill='#8fa08c'); q = im.resize((im.width * z, im.height * z), 0); t.paste(q, (x, y), q); d.text((x + im.width * z - 90, y + 2), k, fill='#fff')
        for v in range(0, im.width + 1, 8): d.line((x + v * z, y, x + v * z, y + im.height * z), fill='#4a5a78' if v % 16 else '#2a3a68'); d.text((x + v * z - 5, y - 12), str(v), fill='#dfe6ff')
        for v in range(0, im.height + 1, 8): d.line((x, y + v * z, x + im.width * z, y + v * z), fill='#4a5a78' if v % 16 else '#2a3a68'); d.text((x - 18, y + v * z - 6), str(v), fill='#dfe6ff')
    t.save(saida); print(t.size)
