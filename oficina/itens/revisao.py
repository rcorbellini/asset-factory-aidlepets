"""as pranchas de docs/revisao-itens: em cada casa, à esquerda o desenho de antes e à direita o de agora, na mesma medida, em cima da cor da carta.
uso: revisao.py [pranchas...]"""
import sys, os, json; sys.path.insert(0, 'itens')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from icone import encaixa
R = os.path.expanduser('~/aidlepets-bichinhos'); D = f'{R}/docs/cenas/itens'; OUT = f'{R}/docs/revisao-itens'; A = '/tmp/claude-1000/s/877454578875/scratchpad/itens/antes/ic'
os.makedirs(OUT, exist_ok=True); REC = json.load(open(f'{D}/receita.json')); FOLHA = {}
sys.path.insert(0, R)
F = lambda n, b=True: ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if b else ""}.ttf', n)
PAPEL, TINTA, FRACO = '#fffaf0', '#0c1f27', '#5b6b70'; WIN = {'': '#7f8f80', 'comum': '#4c5f66', 'incomum': '#357a45', 'raro': '#35659c', 'epico': '#5f3790', 'lendario': '#94660f'}
def novo(k, gema=None, pequeno=False):
    for n, f in REC['folhas'].items():
        if k in f['chaves']:
            i = f['chaves'].index(k); l = f['lados'][pequeno]; sh = FOLHA.setdefault((n, pequeno), Image.open(f'{D}/{n}{"-p" if pequeno else ""}.png').convert('RGBA')); c = f['colunas']; im = sh.crop((i % c * l, i // c * l, i % c * l + l, i // c * l + l))
            return Image.fromarray(encaixa(np.asarray(im), gema)) if gema is not None else im
    raise KeyError(k)
def velho(k): p = f'{A}/{k}.png'; return Image.open(p).convert('RGBA') if os.path.exists(p) else None
def marca(im, el, n): m = novo(f'marca-{el}'); im = im.copy(); im.alpha_composite(m); return im
def cola(t, im, x, y, lado):  # no meio da casa, em número inteiro de vezes
    if im is None: return
    z = max(1, lado // max(im.size)); q = im.resize((im.width * z, im.height * z), 0); t.paste(q, (x + (lado - q.width) // 2, y + (lado - q.height) // 2), q)
def quebra(d, s, ft, w):
    out = ['']
    for p in s.split():
        if d.textlength((out[-1] + ' ' + p).strip(), font=ft) <= w: out[-1] = (out[-1] + ' ' + p).strip()
        else: out.append(p)
    return out
def pares(nome, itens, colunas, lado=96, texto=15, linhas=2):
    """itens: (chave, nome, raridade, gema). A casa tem as duas metades e o nome embaixo"""
    ft = F(texto); W = lado * 2 + 18; H = lado + 16 + linhas * (texto + 4) + 10; L = -(-len(itens) // colunas); t = Image.new('RGB', (colunas * W + 12, L * H + 44), PAPEL); d = ImageDraw.Draw(t); d.text((12, 10), 'Em cada casa: antes e agora', font=F(17), fill=FRACO)
    for i, (k, n, r, g) in enumerate(itens):
        x, y = i % colunas * W + 12, i // colunas * H + 40; cor = WIN[r or '']; d.rectangle((x, y, x + lado * 2 + 5, y + lado + 7), fill=TINTA); d.rectangle((x + 2, y + 2, x + 1 + lado, y + lado + 5), fill=cor); d.rectangle((x + lado + 4, y + 2, x + lado * 2 + 3, y + lado + 5), fill=cor)
        im = novo(k, g)
        cola(t, velho(k), x + 2, y + 4, lado); cola(t, marca(im, g, 0) if k.startswith('unico-') else im, x + lado + 4, y + 4, lado)
        for j, s in enumerate(quebra(d, n, ft, W - 8)[:linhas]): d.text((x + 2, y + lado + 12 + j * (texto + 4)), s, font=ft, fill=TINTA)
    salva(t, nome)
def salva(t, nome, q=None): p = f'{OUT}/{nome}.webp'; t.save(p, lossless=q is None, quality=q or 90, method=6); print(nome, t.size, os.path.getsize(p) // 1024, 'KB')
RAR = ['comum', 'incomum', 'raro', 'epico', 'lendario']; ROT = dict(zip(RAR, ['Comum', 'Incomum', 'Raro', 'Épico', 'Lendário'])); DONO = {'comum': 'couro', 'incomum': 'bronze', 'raro': 'prata', 'epico': 'cristal', 'lendario': 'ouro'}
TIPOS = [('elmo', 'Cabeça'), ('oculos', 'Olhos'), ('lenco', 'Pescoço'), ('amuleto', 'Peito'), ('luvas', 'Mãos'), ('botas', 'Pés')]
def materia(lado=96):  # a mesma peça nas cinco raridades
    M = {r: next(m for m in REC['materiais'].values() if f'elmo-0-{m}' in REC['folhas'][r]['chaves']) for r in RAR}; W = lado * 2 + 18; H = lado + 18; t = Image.new('RGB', (90 + 5 * W + 6, 72 + 6 * H), PAPEL); d = ImageDraw.Draw(t); d.text((12, 8), 'Em cada casa: antes e agora', font=F(17), fill=FRACO)
    for j, r in enumerate(RAR): d.text((90 + j * W, 38), ROT[r], font=F(20), fill=TINTA)
    for i, (k, n) in enumerate(TIPOS):
        d.text((8, 72 + i * H + lado // 2 - 8), n, font=F(15), fill=TINTA)
        for j, r in enumerate(RAR):
            x, y = 90 + j * W, 68 + i * H; ch = f'{k}-{0 if k == "luvas" else i % 3}-{M[r]}'; d.rectangle((x, y, x + lado * 2 + 5, y + lado + 7), fill=TINTA); d.rectangle((x + 2, y + 2, x + 1 + lado, y + lado + 5), fill=WIN[r]); d.rectangle((x + lado + 4, y + 2, x + lado * 2 + 3, y + lado + 5), fill=WIN[r]); cola(t, velho(ch), x + 2, y + 4, lado); cola(t, novo(ch, 'folha'), x + lado + 4, y + 4, lado)
    salva(t, 'materia')
def todas(lado=96):  # as dezoito formas nos onze materiais
    ms = [(r, m) for r in RAR for m in dict.fromkeys(REC['materiais'].values()) if f'elmo-0-{m}' in REC['folhas'][r]['chaves']]; el = ['folha', 'mare', 'brasa', 'raio', 'sombra', 'rocha']; W = lado + 4; t = Image.new('RGB', (86 + 18 * W, 10 + len(ms) * W), PAPEL); d = ImageDraw.Draw(t)
    for i, (r, m) in enumerate(ms):
        y = 6 + i * W; d.text((6, y + lado // 2 - 9), {'veludo': 'veludo'}.get(m, m).capitalize(), font=F(14), fill=TINTA)
        for j in range(18): k, s = TIPOS[j // 3][0], j % 3; x = 84 + j * W; d.rectangle((x, y, x + lado - 1, y + lado - 1), fill=WIN[r]); cola(t, novo(f'{k}-{s}-{m}', el[j // 3]), x, y, lado)
    salva(t, 'equipamento')
def pedra(lado=96):  # a mesma peça em cada elemento
    els = ['brasa', 'mare', 'folha', 'raio', 'sombra', 'rocha']; ps = [('elmo-0-couro', 'comum'), ('luvas-0-prata', 'raro'), ('amuleto-1-ouro', 'lendario'), ('unico-punhos_magma', 'lendario')]; W = lado + 6; t = Image.new('RGB', (12 + 6 * W, 40 + len(ps) * W), PAPEL); d = ImageDraw.Draw(t)
    for j, e in enumerate(els): d.text((12 + j * W, 12), {'brasa': 'Brasa', 'mare': 'Maré', 'folha': 'Folha', 'raio': 'Raio', 'sombra': 'Sombra', 'rocha': 'Rocha'}[e], font=F(16), fill=TINTA)
    for i, (k, r) in enumerate(ps):
        for j, e in enumerate(els): x, y = 10 + j * W, 36 + i * W; d.rectangle((x, y, x + lado - 1, y + lado - 1), fill=WIN[r]); im = novo(k, e); cola(t, marca(im, e, 0) if k.startswith('unico') else im, x, y, lado)
    salva(t, 'pedra')
def rotulos(): from cardline import petunique, petgear, petarms, pet, petranch, petshop, petsessions; return petunique, petgear, petarms, pet, petranch, petshop, petsessions
g = lambda v, n, d=None: v.get(n, d) if isinstance(v, dict) else getattr(v, n, d)
def unicos():
    u = rotulos()[0].UNIQUES; u = u if isinstance(u, dict) else {x['key']: x for x in u}; pares('unicos', [(f'unico-{k}', g(v, 'label') or g(v, 'name') or k, 'lendario', g(v, 'element')) for k, v in u.items()], 5)
def reliquias():
    r = rotulos()[1].RELICS; pares('reliquias', [(f'reliquia-{k}', r[k]['label'] if isinstance(r[k], dict) else (r[k][0] if isinstance(r[k], (tuple, list)) else str(r[k])), 'lendario', None) for k in r], 5)
def armas():
    r = rotulos()[2].ARMS; pares('armas', [(f'arma-{k}', g(v, 'label') or g(v, 'name') or k, 'lendario', None) for k, v in r.items()], 4)
def comidas():
    p, s = rotulos()[3], rotulos()[5]; it = [(f'comida-{k}', g(v, 'label') or k, g(v, 'rarity') or '', None) for k, v in p.ITEMS.items()] + [(f'comida-{k}', n, 'lendario', None) for k, n in ((s.ELIXIR, 'Elixir do avesso'), (s.MOLDE, 'Elixir do molde'), (s.ESQUECER, 'Elixir do esquecimento'))]
    pares('comidas', [(k, n, {'rara': 'raro', 'epica': 'epico', 'lendaria': 'lendario'}.get(r, r), e) for k, n, r, e in it], 5)
def conta():
    pares('conta', [('berrante', 'Berrante de laço', 'lendario', None), ('berrante_reforco', 'Berrante de reforço', 'lendario', None), ('berrante_comando', 'Berrante de comando', 'lendario', None), ('berrante_rancho', 'Berrante do rancho', 'lendario', None), ('trombeta', 'Trombeta do Desafiante', 'lendario', None), ('trombeta_filhos', 'Trombeta dos Filhos', 'lendario', None), ('trombeta_chefes', 'Trombeta da Hora', 'lendario', None)] + [(f'bau-{n}', f'Baú de {n} lugares', '', None) for n in (60, 80, 100, 120, 140)], 4)
def achados():
    pares('achados', [('achado-capsula', 'Cápsula', '', 'mare'), ('achado-explorador', 'Chapéu de explorador', '', None), ('achado-pegadas', 'Pegadas', '', None), ('achado-cristal', 'Cristal de memória', '', None), ('achado-po', 'Pó de forja', '', None), ('achado-pedra', 'Pedra de proteção', '', None), ('achado-frag', 'Fragmento de relíquia', '', None), ('achado-moeda', 'Moeda', '', None), ('achado-ovo', 'Ovo', '', None), ('caixote-0', 'Caixote fechado', '', None), ('caixote-1', 'Caixote a meio', '', None), ('caixote-2', 'Caixote cheio', '', None), ('trouxa', 'Trouxa da expedição', '', None), ('taca', 'Taça da Arena', '', None), ('medalha', 'Medalha da liga', '', None)], 4)
def rancho():
    r = rotulos()[4].ITEMS; pares('rancho', [(f'rancho-{k}', g(v, 'label') or k, g(v, 'rarity') or '', None) for k, v in r.items()], 4, lado=128)
def ladrao(): pares('ladrao', [('bau-ladrao', 'Fechado', '', None), ('bau-ladrao-aberto', 'Aberto', '', None)], 2, lado=128)
P = dict(ladrao=ladrao, materia=materia, todas=todas, pedra=pedra, unicos=unicos, reliquias=reliquias, armas=armas, comidas=comidas, conta=conta, achados=achados, rancho=rancho)
if __name__ == '__main__':
    for n in sys.argv[1:] or P: P[n]()
