"""a receita como está no repositório: um nível por linha, com as listas de números numa linha só. uso: formata.py [--conferir]"""
import json, os, re, sys
P = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes/receita.json')
def texto(o):
    t = json.dumps(o, ensure_ascii=False, indent=1)
    junta = lambda m: '[' + re.sub(r'\s*\n\s*', ' ', m[1]).strip() + ']'
    for _ in range(4): t = re.sub(r'\[((?:[^\[\]{}]|\[[^\[\]{}\n]*\])*)\]', junta, t)
    return t + '\n'
if __name__ == '__main__':
    s = open(P).read(); n = texto(json.loads(s)); print('igual' if n == s else 'diferente', len(s), len(n))
    if '--conferir' not in sys.argv: open(P, 'w').write(n)
