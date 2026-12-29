"""de onde vem cada pose: a pasta e a semente. a = o desenho escolhido (mon/ref)"""
def f(n, p, s): return f'{s[0]}/{n}-{s[2] if len(s) > 2 else p}_{s[1]}.png'
A, B, C, D = ('r85', 81), ('r85', 82), ('r90', 83), ('r90', 84)
S = {
 'bosque.gosma': dict(b=A, c=B, d=A, e=B), 'bosque.morcego': dict(c=B, d=A, e=A), 'bosque.besouro': dict(b=B, c=B, d=A, e=B), 'bosque.fantasma': dict(c=B, d=B, e=B), 'bosque.lesma': dict(b=B, c=A, d=A, e=B), 'bosque.tatu': dict(b=B, c=B, d=B, e=A),
 'gosma': dict(c=B, e=B), 'morcego': dict(c=A, d=A, e=A), 'besouro': dict(b=B, d=A, e=B), 'fantasma': dict(b=B, c=B, d=A, e=B), 'cogumelo': dict(b=B, c=B, d=A, e=B), 'cogumelinho': dict(b=B, c=B, d=B, e=B), 'lesma': dict(b=B, c=A, e=B), 'curandeira': dict(c=A, d=A), 'tatu': dict(b=B, c=B, d=B, e=B),
 'vulcao.gosma': dict(b=B, d=B, e=B), 'vulcao.morcego': dict(c=B, d=A, e=B), 'vulcao.besouro': dict(b=B, c=B, d=B, e=B), 'vulcao.fantasma': dict(c=B, d=A, e=B), 'vulcao.cogumelo': dict(b=B, c=A, d=B, e=B), 'vulcao.cogumelinho': dict(b=B, c=B, d=A, e=B), 'vulcao.lesma': dict(d=A, e=B), 'vulcao.curandeira': dict(c=A, d=A), 'vulcao.tatu': dict(b=B, c=B, d=B, e=B),
 'praia.gosma': dict(b=A, c=B, d=A, e=A), 'praia.morcego': dict(c=B, d=B, e=B), 'praia.besouro': dict(b=B, c=B, d=B, e=B), 'praia.fantasma': dict(b=B, c=A, d=B, e=B), 'praia.cogumelo': dict(b=B, c=A, d=A, e=B), 'praia.cogumelinho': dict(c=B), 'praia.lesma': dict(c=A, d=B, e=B), 'praia.curandeira': dict(b=A, c=A, d=A, e=B),
 'pico.morcego': dict(c=B, d=A, e=B), 'pico.fantasma': dict(b=B, c=A, d=A, e=B), 'pico.cogumelo': dict(b=B, c=A, d=B, e=B), 'pico.cogumelinho': dict(b=A, e=B), 'pico.lesma': dict(d=B, e=B), 'pico.curandeira': dict(c=B, d=A), 'pico.tatu': dict(c=B, d=A, e=B), 'gruta.gosma': dict(b=B, c=A, d=B, e=B),
 'praia.tatu': dict(b=C, c=('r90', 83, 'd'), d=D, e=C), 'bosque.cogumelo': dict(b=D, c=C, d=D, e=D), 'bosque.cogumelinho': dict(b=D, c=D, d=D, e=D), 'bosque.curandeira': dict(b=D, c=C, d=C, e=D),
 'pico.gosma': dict(b=D, c=D, d=D, e=D), 'pico.besouro': dict(b=D, c=C, d=D, e=D), 'gruta.morcego': dict(b=D, c=D, d=D, e=D), 'gruta.besouro': dict(b=D, c=C, d=D, e=D),
 'gruta.fantasma': dict(b=D, c=D, d=D, e=D), 'gruta.cogumelo': dict(b=C, c=D, d=D, e=D), 'gruta.cogumelinho': dict(b=D, c=D, d=D, e=D), 'gruta.lesma': dict(b=D, c=D, d=D, e=D), 'gruta.curandeira': dict(b=D, c=C, d=D, e=D), 'gruta.tatu': dict(b=D, c=D, d=D, e=D),
 'pedreira.gosma': dict(b=D, c=D, d=D, e=C), 'pedreira.morcego': dict(b=D, c=D, d=D, e=D), 'pedreira.besouro': dict(b=D, c=C, d=C, e=C), 'pedreira.fantasma': dict(b=D, d=D, e=D), 'pedreira.cogumelo': dict(b=D, c=D, d=C, e=C),
 'sapo': dict(b=D, c=D, d=D, e=D), 'vagalume': dict(b=D, c=D, d=D, e=D), 'pinguim': dict(b=D, c=C, d=D, e=C), 'yeti': dict(b=D, c=D, d=D, e=D), 'escaravelho': dict(b=D, c=D, d=D, e=D),
 'mumia': dict(b=D, c=C, d=C, e=D), 'mumiazinha': dict(b=D, c=D, d=D, e=D), 'harpia': dict(b=D, c=D, d=D, e=D), 'nuvenzinha': dict(b=D, c=D, d=D, e=D),
 'pedreira.cogumelinho': dict(b=D, d=D, e=D), 'pedreira.lesma': dict(c=D, e=C), 'pedreira.curandeira': dict(b=D, c=D, d=D, e=D), 'pedreira.tatu': dict(b=D, c=D, d=D, e=D),
}
# os consertos das poses que tinham perdido uma peça
S['gosma'] |= dict(b=D, d=D)
S['morcego'] |= dict(b=D)
S['besouro'] |= dict(c=D)
S['cogumelinho'] |= dict(d=C)
S['lesma'] |= dict(d=D)
S['curandeira'] |= dict(b=C, e=C)
S['vulcao.gosma'] |= dict(c=D)
S['vulcao.morcego'] |= dict(b=C)
S['vulcao.fantasma'] |= dict(b=D)
S['vulcao.lesma'] |= dict(c=D)
S['vulcao.curandeira'] |= dict(b=D, e=D)
S['praia.morcego'] |= dict(b=D)
S['praia.cogumelinho'] |= dict(b=C, d=C, e=C)
S['bosque.morcego'] |= dict(b=D)
S['pico.morcego'] |= dict(b=D)
S['pico.cogumelinho'] |= dict(c=D, d=C)
S['pico.lesma'] |= dict(c=D)
S['pico.curandeira'] |= dict(b=D, e=D)
S['pico.tatu'] |= dict(b=D)
for k in ('vulcao.lesma', 'praia.lesma', 'pico.lesma', 'bosque.fantasma'): S[k] |= dict(b=('r93m', 1))  # da própria referência (mon/ajeita.py)
X = 'r92'
S['pedreira.morcego'] |= dict(e=(X, 87)); S['pedreira.fantasma'] |= dict(c=(X, 87)); S['pedreira.cogumelinho'] |= dict(c=(X, 86)); S['pedreira.lesma'] |= dict(b=(X, 85), d=(X, 87)); S['gruta.lesma'] |= dict(c=(X, 87))
S['devorador'] = dict(b=(X, 87), c=D, d=(X, 87), e=('r94', 85))
S['sombraviva'] = dict(b=('r94', 85), c=('r94', 87), d=('r94', 87), e=('r94', 86))
T = {  # o tamanho da pose a, em pixels do jogo (2 por unidade)
 'gosma': ('w', 44), 'morcego': ('w', 46), 'besouro': ('w', 46), 'fantasma': ('h', 38), 'cogumelo': ('h', 40), 'cogumelinho': ('h', 29), 'lesma': ('w', 44), 'curandeira': ('h', 42), 'tatu': ('w', 50),
 'vulcao.gosma': ('w', 42), 'vulcao.morcego': ('w', 46), 'vulcao.besouro': ('w', 46), 'vulcao.fantasma': ('h', 42), 'vulcao.cogumelo': ('w', 44), 'vulcao.cogumelinho': ('h', 30), 'vulcao.lesma': ('w', 48), 'vulcao.curandeira': ('h', 46), 'vulcao.tatu': ('w', 50),
 'praia.gosma': ('h', 40), 'praia.morcego': ('w', 48), 'praia.besouro': ('w', 50), 'praia.fantasma': ('h', 40), 'praia.cogumelo': ('h', 42), 'praia.cogumelinho': ('h', 29), 'praia.lesma': ('h', 42), 'praia.curandeira': ('h', 40), 'praia.tatu': ('w', 50),
 'bosque.gosma': ('h', 38), 'bosque.morcego': ('w', 48), 'bosque.besouro': ('w', 44), 'bosque.fantasma': ('h', 40), 'bosque.cogumelo': ('h', 42), 'bosque.cogumelinho': ('h', 31), 'bosque.lesma': ('w', 46), 'bosque.curandeira': ('h', 42), 'bosque.tatu': ('w', 48),
 'pico.gosma': ('h', 40), 'pico.morcego': ('w', 50), 'pico.besouro': ('w', 46), 'pico.fantasma': ('h', 42), 'pico.cogumelo': ('w', 44), 'pico.cogumelinho': ('h', 30), 'pico.lesma': ('w', 46), 'pico.curandeira': ('h', 42), 'pico.tatu': ('h', 44),
 'gruta.gosma': ('w', 44), 'gruta.morcego': ('w', 48), 'gruta.besouro': ('w', 46), 'gruta.fantasma': ('h', 34), 'gruta.cogumelo': ('h', 42), 'gruta.cogumelinho': ('h', 29), 'gruta.lesma': ('w', 46), 'gruta.curandeira': ('h', 42), 'gruta.tatu': ('w', 50),
 'pedreira.gosma': ('h', 38), 'pedreira.morcego': ('h', 42), 'pedreira.besouro': ('w', 48), 'pedreira.fantasma': ('h', 40), 'pedreira.cogumelo': ('h', 40), 'pedreira.cogumelinho': ('h', 29), 'pedreira.lesma': ('w', 48), 'pedreira.curandeira': ('h', 42), 'pedreira.tatu': ('w', 50),
 'sapo': ('w', 42), 'vagalume': ('h', 38), 'pinguim': ('h', 42), 'yeti': ('w', 56), 'escaravelho': ('w', 48), 'mumia': ('h', 42), 'mumiazinha': ('h', 28), 'harpia': ('w', 50), 'nuvenzinha': ('w', 44), 'sombraviva': ('h', 46), 'devorador': ('w', 58),
}
def fontes(k):
    n = k.replace('.', '_'); r = {'a': f'mon/ref/{n}.png'}; r.update({p: f(n, p, s) for p, s in S.get(k, {}).items()}); return dict(sorted(r.items()))
VALE = ('gosma', 'morcego', 'besouro', 'fantasma', 'cogumelo', 'cogumelinho', 'lesma', 'curandeira', 'tatu')
ORDEM = {'praca': list(VALE), **{l: [f'{l}.{k}' for k in VALE] for l in ('vulcao', 'praia', 'bosque', 'pico', 'gruta', 'pedreira')},
         'fronteira': ['sapo', 'vagalume', 'pinguim', 'yeti', 'escaravelho', 'mumia', 'mumiazinha', 'harpia', 'nuvenzinha', 'sombraviva', 'devorador']}
TIRAS = {}  # {chave: {pose: [(x0, y0, x1, y1)]}} em pixels da pintura
ESCALAS = {}  # {chave: {pose: escala}} quando a área engana
BURACO = {k: 99999 for k in ('bosque.fantasma', 'pico.curandeira')}  # a asa transparente não é buraco
PRETA = {'yeti'}  # a sombra pintada na cor do contorno
