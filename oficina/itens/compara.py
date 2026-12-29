"""os candidatos de um único ao lado dos vizinhos do mesmo espaço, em 48 e em 24, no fundo do lendário. uso: compara.py SAIDA zoom chave=arq,arq… (arq pode levar opções: arq#{"cheia":true})"""
import sys, json; sys.path.insert(0, 'itens')
from icone import *
REPO = '/home/rcorbellini/aidlepets-unicos/docs/cenas/itens'
VIZ = {'luvas': ('punhos_magma', 'bracadeiras_golem', 'luvas_tremor'), 'oculos': ('monoculo_fundo', 'olho_tempestade', 'oculos_grifo', 'viseira_abismo'), 'elmo': ('coroa_cinzas', 'elmo_montanha', 'gorro_geleira'), 'amuleto': ('raiz_antiga', 'medalha_eclipse', 'colar_lascas'),
       'lenco': ('capa_kraken', 'veu_lua', 'cachecol_musgo'), 'botas': ('sandalias_vento', 'grevas_trovao', 'botas_carapaca', 'sandalias_mare')}
TIPO = {'pincas_escorpiao': 'luvas', 'chapeu_cogumelo': 'elmo', 'dente_devorador': 'amuleto', 'luvas_gosma': 'luvas', 'olhos_famintos': 'oculos', 'coleira_fome': 'lenco', 'manta_mamute': 'lenco', 'patas_grifo': 'botas', 'casca_tartaruga': 'luvas', 'oculos_obsidiana': 'oculos'}
R = json.load(open(f'{REPO}/receita.json'))['folhas']['unicos']; F = {48: Image.open(f'{REPO}/unicos.png').convert('RGBA'), 24: Image.open(f'{REPO}/unicos-p.png').convert('RGBA')}
def velho(k, l): i = R['chaves'].index('unico-' + k); return F[l].crop((i % R['colunas'] * l, i // R['colunas'] * l, i % R['colunas'] * l + l, i // R['colunas'] * l + l))
def novo(f, l):
    f, _, o = f.partition('#'); o = json.loads(o) if o else {}; tira = None
    if o.pop('tira', None) is not None: pass
    g = 3 if l == 48 else 1; return Image.fromarray(icone(f, l, pedra=False, folga=g, cores=30 if l == 48 else 18, **o))
def main():
    z = int(sys.argv[2]); linhas = [a.partition('=')[::2] for a in sys.argv[3:]]; W = max(len(fs.split(',r')) + len(VIZ[TIPO[k]]) for k, fs in linhas); w, h = (48 + 24 + 4) * z + 6, 48 * z + 16; T = Image.new('RGB', (W * w, len(linhas) * h), '#12131f'); d = ImageDraw.Draw(T)
    for j, (k, fs) in enumerate(linhas):
        fs = [('' if i == 0 else 'r') + f for i, f in enumerate(fs.split(',r'))]
        for i, c in enumerate([*fs, *VIZ[TIPO[k]]]):
            x, y = i * w, j * h; novo_ = i < len(fs); d.rectangle((x, y, x + w - 6, y + 48 * z), fill='#d99a28' if novo_ else '#b57a1c'); a, b = (novo(c, 48), novo(c, 24)) if novo_ else (velho(c, 48), velho(c, 24))
            a, b = a.resize((48 * z, 48 * z), 0), b.resize((24 * z, 24 * z), 0); T.paste(a, (x, y), a); T.paste(b, (x + 50 * z, y), b); c1 = b.resize((24, 24), 0); T.paste(c1, (x + 50 * z, y + 30 * z), c1); d.text((x + 2, y + 48 * z + 2), c[:40], fill='#fff')
    T.save(sys.argv[1]); print(T.size)
if __name__ == "__main__": main()
