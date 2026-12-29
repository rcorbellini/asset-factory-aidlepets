"""o que cada chefão leva para o jogo: como anda, a base no chão, os pontos de cada pose (a partir do pé, em pixels da pintura) e a cor da fúria. uso: ficha_jogo.py CHAVES (copia a folha e escreve a receita)"""
import sys, os, json, colorsys, shutil; sys.path[:0] = ['chf', 'mon', '.']
import numpy as np
from PIL import Image
REPO = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes')
F = {
 'dragao': dict(anda='anda', base=36, pontos=dict(
   boca=dict(a=(72, -80), e=(86, -80), b=(67, -103), c=(76, -70), d=(77, -53)), narina=dict(a=(75, -89), e=(91, -90), b=(63, -115), c=(90, -86), d=(88, -58)),
   coracao=dict(a=(37, -50), e=(42, -51), b=(37, -52), c=(42, -52), d=(38, -46)), dorso=dict(a=[(-52, -96), (0, -78), (24, -92)], d=[(-50, -72), (-5, -84), (40, -95)]), reliquia=dict(r=(1, -50)))),
 'golem': dict(anda='anda', base=34, pontos=dict(
   nucleo=dict(a=(17, -75), e=(16, -78), b=(10, -70), c=(11, -76), d=(17, -62)), punho=dict(a=(-36, -4), b=(-32, -150), c=(-38, -4)), ombro=dict(a=[(-40, -130), (30, -118), (-60, -112)], b=[(-44, -100), (28, -100), (0, -92)]), reliquia=dict(r=(3, -72)))),
 'ent': dict(anda='anda', base=34, pontos=dict(
   bengala=dict(a=(22, -14), e=(23, -14), b=(38, -130), c=(56, -10), d=(24, -12)), boca=dict(a=(24, -57), e=(26, -57), b=(34, -57), c=(38, -66), d=(24, -55)),
   copa=dict(a=[(-32, -108), (10, -116), (46, -92)]), reliquia=dict(r=(-5, -46)))),
 'mamute': dict(anda='anda', base=42, pontos=dict(
   pata=dict(a=(-14, -4), e=(24, -4), b=(64, -50), c=(4, -4)), tromba=dict(a=(46, -46), e=(48, -14), b=(25, -150), c=(56, -24), d=(46, -10)), boca=dict(a=(34, -72), e=(44, -72), b=(46, -110), c=(44, -68), d=(42, -46)),
   dorso=dict(a=[(-40, -118), (-10, -126), (20, -132)], b=[(-20, -114), (6, -138), (-40, -94)]), reliquia=dict(r=(8, -80)))),
 'reigosma': dict(anda='ondula', base=32, pontos=dict(  # a bolsa pequena, atrás, e a grande, no alto: o meio e o raio
   bolsa=dict(a=[(-43, -61, 11), (-32, -90, 19)], e=[(-40, -57, 10), (-30, -84, 18)], b=[(-43, -61, 11), (-31, -90, 19)], c=[(-39, -56, 10), (-29, -81, 17)], d=[(-40, -62, 10), (-31, -88, 18)], f=[(-43, -66, 9), (-27, -92, 18)]),
   boca=dict(a=(34, -38), e=(42, -35), b=(37, -34), c=(56, -42), d=(35, -30)), dorso=dict(a=[(-8, -84), (18, -94), (44, -80)], c=[(-10, -78), (30, -94), (52, -86)]), alto=dict(a=(15, -96)), reliquia=dict(r=(0, -18)))),
 'sombra': dict(anda='ondula', base=0, pontos=dict(  # a poça preta é dela: sem outra sombra por baixo
   boca=dict(a=(37, -78), e=(45, -72), b=(26, -88), fb=(40, -77), c=(38, -67), d=(34, -74)), alto=dict(a=[(24, -112), (4, -100), (-10, -84)], e=[(30, -104), (6, -90), (-14, -74)], b=[(20, -112), (0, -96), (-28, -128), (50, -128)], fb=[(30, -112), (0, -100), (-28, -128), (50, -128)], c=[(28, -108), (4, -98), (-20, -78)]),
   olhos=dict(a=[(26, -91, 5), (39, -93, 3), (48, -88, 3)], e=[(39, -85, 5), (52, -81, 3)], b=[(15, -95, 5), (24, -100, 3), (32, -97, 3)], c=[(28, -88, 5), (40, -90, 3), (50, -85, 3)], d=[(28, -87, 4), (44, -84, 3)], f=[(30, -90, 4), (48, -88, 3)], fb=[(30, -90, 4), (48, -88, 3)]),
   rasgo=dict(a=[(-16, -76), (-23, -57), (-30, -34), (11, -44), (9, -23)]), reliquia=dict(r=(10, -12)))),
 'saporei': dict(anda='anda', base=32, pontos=dict(
   boca=dict(a=(46, -73), e=(46, -70), b=(40, -80), fb=(46, -73), c=(32, -66), d=(70, -44)), papada=dict(a=[(23, -59, 22)], e=[(24, -62, 21)], b=[(25, -64, 24)], fb=[(23, -59, 22)], c=[(20, -56, 18)], d=[(44, -32, 18)]), dorso=dict(a=[(-44, -68), (-22, -84)]), reliquia=dict(r=(8, -27)))),
 'devoradorrei': dict(anda='ondula', base=36, pontos=dict(
   lanterna=dict(a=(66, -77), e=(74, -76), b=(64, -114), c=(75, -100), d=(78, -31)), boca=dict(a=(26, -43), e=(48, -43), b=(41, -93), c=(54, -71), d=(36, -27)),
   olhos=dict(a=[(12, -79, 4)], e=[(33, -76, 4)], b=[(16, -110, 4)], c=[(28, -98, 4)], d=[(24, -51, 4)]), dorso=dict(a=[(-24, -100), (0, -94)]), reliquia=dict(r=(-19, -28)))),
 'kraken': dict(anda='ondula', base=0, pontos=dict(
   sifao=dict(a=(32, -62), e=(36, -62), b=(33, -62), c=(30, -64), d=(32, -58)), manto=dict(a=(0, -86), c=(-2, -84)), poca=dict(a=[(-62, -9), (48, -7), (-4, -4), (20, -6), (-34, -6)]), reliquia=dict(r=(9, -24)))),
}
F.update(
 grifo=dict(anda='voa', base=40, pontos=dict(  # `ponta` é a da asa de lá, virada para o alvo, e `fundo`, a da asa de cá
   boca=dict(a=(56, -68), e=(59, -68), b=(44, -92), c=(64, -60), d=(56, -24)), ponta=dict(a=(69, -135), b=(57, -147), d=(88, -33)), fundo=dict(a=(-78, -139), e=(-88, -146), b=(-88, -145), c=(-88, -148), d=(-90, -24)),
   cauda=dict(a=(-66, -62), e=(-70, -62), b=(-60, -58), c=(-70, -64), d=(-20, -70)), dorso=dict(a=[(-20, -92), (-44, -106), (56, -112)], d=[(-20, -72), (14, -68)]), reliquia=dict(r=(0, -58)))),
 avetrovao=dict(anda='voa', base=40, pontos=dict(
   boca=dict(a=(46, -58), e=(47, -60), b=(45, -73), c=(60, -52), d=(44, -56)), crista=dict(a=(10, -114), c=(18, -114), d=(28, -112)), ponta=dict(a=(77, -129), e=(93, -74), b=(82, -132), c=(-72, -158), d=(88, -16)),
   fundo=dict(a=(-82, -137), e=(-68, -158), b=(-72, -151), c=(-84, -144), d=(-90, -6)), dorso=dict(a=[(-20, -92), (-50, -100), (44, -100)], e=[(-20, -92), (-50, -104), (62, -54)], d=[(-30, -70), (50, -40)]), reliquia=dict(r=(0, -64)))),
 escorpiao=dict(anda='anda', base=38, pontos=dict(  # a bolsa de veneno: o meio e o raio
   ferrao=dict(a=(60, -97), e=(59, -101), b=(27, -105), c=(108, -28), d=(11, -96)), bolsa=dict(a=(23, -116, 17), e=(21, -122, 17), b=(1, -128, 17), c=(87, -53, 14), d=(4, -107, 9)),
   coroa=dict(a=(12, -82), e=(29, -88), b=(14, -90), d=(16, -82)), boca=dict(a=(24, -50), e=(48, -55), b=(28, -54), d=(38, -48)), dorso=dict(a=[(-30, -68), (-10, -70)]), reliquia=dict(r=(-2, -62)))))
# o olho de cada pose (o meio e o tamanho): as cores dele ficam só dele, e na fúria viram outras. O 1º valor diz o que é olho lá dentro
OLHO = {
 'mamute': ('claro', dict(a=(28, -98, 4, 3), e=(42, -94, 4, 3), b=(28, -129, 1, 1), c=(38, -91, 4, 4))),
 'grifo': ('claro', dict(a=(43, -80, 1, 1), e=(44, -79, 1, 1), b=(34, -105, 2, 1), c=(49, -75, 1, 2), f=(40, -80, 1, 1))),
 'avetrovao': ('ouro', dict(a=(34, -69, 2, 2), e=(33, -73, 2, 2), b=(33, -78, 2, 3), c=(48, -69, 3, 3), d=(37, -70, 1, 2), f=(34, -70, 2, 3))),
 'escorpiao': ('ouro', dict(a=(17, -59, 2, 2), e=(43, -64, 2, 2), b=(20, -64, 2, 2), c=(17, -58, 2, 2), d=(29, -54, 2, 2), f=(17, -59, 2, 2))),
 'reigosma': ('alvo', dict(a=[(21, -51, 12, 7), (48, -52, 9, 8)], e=[(27, -47, 12, 7), (52, -48, 8, 8)], b=[(24, -51, 12, 8), (51, -52, 8, 8)], c=[(37, -63, 9, 6), (70, -76, 6, 4)], d=[(20, -53, 11, 7), (47, -53, 8, 7)], f=[(21, -51, 11, 6), (47, -52, 8, 6)])),
 'devoradorrei': ('claro', dict(a=(12, -80, 5, 3), e=(33, -76, 5, 3), b=(16, -110, 5, 4), c=(28, -98, 4, 3), d=(24, -51, 5, 3))),
 'saporei': ('ouro', dict(a=[(15, -91, 9, 7), (41, -92, 5, 7)], e=[(23, -91, 9, 7), (44, -91, 5, 7)], b=[(13, -93, 9, 7), (33, -97, 5, 6)], c=[(20, -97, 9, 7), (43, -101, 4, 5)], d=[(40, -62, 9, 7), (65, -61, 4, 7)])),
 'ent': ('ouro', dict(a=(22, -71, 5, 4), e=(24, -71, 5, 4), b=(34, -71, 4, 4), c=(37, -77, 4, 4), d=(26, -67, 4, 3))),
}
LUZ = {'devoradorrei': ('quente', dict(a=(66, -77, 8, 9), e=(74, -76, 8, 9), b=(64, -114, 10, 10), c=(75, -100, 8, 9)))}  # a lanterna: as cores dela também ficam só dela, para apagar sem mexer nos dentes
TIPO = {'quente': lambda c: (c[..., 0] > 200) & (c[..., 0] > c[..., 2] + 18), 'alvo': lambda c: (c.min(-1) > 205) & (c.max(-1) - c.min(-1) < 26), 'claro': lambda c: c.min(-1) > 120, 'ouro': lambda c: (c[..., 0] > 150) & (c[..., 0] > c[..., 2] + 70), 'tudo': lambda c: c.max(-1) > 90}
ORDEM = [['a', 'e', 'b', 'c', 'd', 'r'], ['f', 'fe', 'fb', 'fc', 'fd', 'x']]
def separa(k, a, j, marca):
    """as cores de dentro da marca ganham um tom vizinho que ninguém mais usa: a página troca só elas. Devolve {cor nova: cor de antes}"""
    tipo, onde = marca; (W, H), (px, py) = j['celula'], j['pe']; usadas = {tuple(int(v) for v in c) for c in a[a[..., 3] > 0][:, :3]}; troca = {}
    for l, linha in enumerate(ORDEM):
        for i, p in enumerate(linha):
            o = onde.get(p) or (onde.get(p[-1] if len(p) > 1 else 'a') if l and p != 'x' else None)
            for x, y, rx, ry in [o] if isinstance(o, tuple) else o or []:
                X, Y = i * W + px + x, l * H + py + y; q = a[Y - ry:Y + ry + 1, X - rx:X + rx + 1]; m = (q[..., 3] > 0) & TIPO[tipo](q[..., :3].astype(int))
                for v in {tuple(int(u) for u in c) for c in q[m][:, :3]}:
                    if v in troca.values(): continue
                    n = next(t for t in ((v[0] ^ a1, v[1] ^ a2, v[2] ^ a3) for a1, a2, a3 in ((0, 0, 1), (1, 0, 0), (0, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 0, 2), (2, 0, 0))) if t not in usadas); usadas.add(n); troca[n] = v
                for n, v in troca.items(): q[m & (q[..., :3] == v).all(-1), :3] = n
    return troca
def acende(c, tom):  # o olho furioso: da mesma luz, noutra cor
    l = (.3 * c[0] + .59 * c[1] + .11 * c[2]) / 255; a, b, d = tom; return a if l < .5 else b if l < .82 else d
BRASA = ((176, 20, 30), (238, 44, 36), (255, 150, 110)); CLARAO = ((255, 120, 30), (255, 196, 60), (255, 250, 214))
def hsv(c): return colorsys.rgb_to_hsv(*(v / 255 for v in c))
def rgb(h, s, v): return tuple(round(255 * x) for x in colorsys.hsv_to_rgb(h % 1, min(1, max(0, s)), min(1, max(0, v))))
def quente(c):  # o fogo sobe de tom: o laranja vai ao amarelo e o amarelo ao branco
    h, s, v = hsv(c); g = h * 360
    if s > .5 and v > .75 and 40 <= g <= 70: return (255, 252, 232)
    if s > .55 and v > .6 and 14 <= g < 40: return rgb((g + 16) / 360, s * .92, min(1, v * 1.12))
    if s > .4 and v > .3 and (g < 14 or g > 340): return rgb(h, s * 1.12, v * 1.12)
def runa(c):  # a runa e os olhos: do verde-água ao laranja
    h, s, v = hsv(c); g = h * 360
    if s > .3 and 150 <= g <= 200 and v > .35: return rgb((26 if v < .75 else 34) / 360, min(1, s * 1.15 + .12), min(1, v * 1.06))
def rubro(c):  # a pele do polvo: do roxo ao vermelho-escuro
    h, s, v = hsv(c); g = h * 360
    if s > .15 and 262 <= g <= 335: return rgb((g + 68) / 360, min(1, s * 1.3), v * .92)
def brasa(c):  # a lanterna mais quente: do âmbar ao laranja vivo, com o miolo ainda claro
    h, s, v = hsv(c); return rgb((h * 360 - 15) / 360, min(1, s * 1.25 + .04), 1)
def gelatina(c):  # a gelatina veste a cor do lugar: do lilás claro ao escuro, sem o contorno, os brilhos e o rosa das crias
    h, s, v = hsv(c); g = h * 360; return 235 <= g <= 335 and .05 < s < .5 and v > .42 and not (g > 318 and s > .2)
def papada(c):  # a papada do sapo: do rosa ao vermelho
    h, s, v = hsv(c); g = h * 360
    if s > .3 and v > .45 and (g > 318 or g < 6): return rgb(352 / 360, min(1, s * 1.22 + .1), v * .95)
def olhos_rubros(c):  # tudo o que acende na Sombra vai do amarelo ao vermelho: os olhos, o clarão deles e os dentes
    h, s, v = hsv(c); g = h * 360
    if s > .3 and v > .2 and 8 <= g <= 72: return rgb((g * .18 - 6) / 360, min(1, s * 1.05), min(1, v * 1.02))
def faisca(c):  # as pontas da Ave: do amarelo vivo ao branco do raio
    h, s, v = hsv(c); g = h * 360
    if s > .6 and v > .8 and 50 <= g <= 66: return (255, 252, 214)
    if s > .5 and v > .75 and 38 <= g < 50: return rgb((g + 8) / 360, s * .6, min(1, v * 1.1))
def igual(c): return None
FURIA = {'avetrovao': faisca, 'sombra': olhos_rubros, 'saporei': papada, 'dragao': quente, 'golem': runa, 'kraken': rubro}
def cores(k): a = np.array(Image.open(f'chf/jogo/{k}.png').convert('RGBA')); H = a.shape[0] // 2; q = a[:H]; return sorted({tuple(int(v) for v in c) for c in q[q[..., 3] > 0][:, :3]})
hexa = lambda c: ''.join(f'{v:02x}' for v in c)
def tabela(f, cs): return {hexa(c): hexa(n) for c in cs if (n := f(c)) and tuple(n) != tuple(c)}
def leva(ks):
    os.makedirs(REPO, exist_ok=True); path = f'{REPO}/receita.json'; plano = json.load(open(path)) if os.path.exists(path) else {}; b = plano.setdefault('bichos', {})
    for k in ks:
        j = json.load(open(f'chf/jogo/{k}.json')); f = dict(F[k]); b[k] = dict(celula=j['celula'], pe=j['pe'], **f, furia=tabela(FURIA.get(k, igual), cores(k)))
        if k in VESTE: b[k]['veste'] = [hexa(c) for c in cores(k) if VESTE[k](c)]
        a = np.array(Image.open(f'chf/jogo/{k}.png').convert('RGBA'))
        if k in FERIDA: H2 = a.shape[0] // 2; q = a[H2:]; w = q[..., 3] > 0; q[w, :3] = [FERIDA[k](tuple(int(v) for v in c)) or tuple(c) for c in q[w][:, :3]]
        if k in OLHO: b[k]['furia'].update({hexa(n): hexa(acende(v, TOM.get(k, BRASA))) for n, v in separa(k, a, j, OLHO[k]).items()})
        if k in LUZ: luz = separa(k, a, j, LUZ[k]); b[k]['furia'].update({hexa(n): hexa(brasa(v)) for n, v in luz.items()}); b[k]['apaga'] = {hexa(n): hexa(breu(v)) for n, v in luz.items()}
        Image.fromarray(a).save(f'{REPO}/{k}.png')
    plano['bichos'] = {k: b[k] for k in sorted(b)}
    open(path, 'w').write(json.dumps(plano, ensure_ascii=False, indent=1) + '\n'); print(list(plano['bichos']))
def breu(c):  # a lanterna apagada
    h, s, v = hsv(c); g = h * 360
    return (66, 62, 84) if s < .3 else (44, 40, 60) if s < .6 else (24, 20, 38)
FERIDA = {'sombra': olhos_rubros}  # ferida, a Sombra já está com os olhos vermelhos
VESTE, TOM = {'reigosma': gelatina}, {'avetrovao': ((255, 226, 120), (255, 255, 255), (255, 255, 255)), 'ent': CLARAO, 'reigosma': ((150, 16, 30), (214, 34, 40), (255, 78, 66))}
if __name__ == '__main__': leva(sys.argv[1].split(','))
