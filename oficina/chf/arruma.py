"""a receita dos chefões num formato que se lê: as listas de números em uma linha só. uso: arruma.py"""
import json, os, re
P = os.path.expanduser('~/aidlepets-chefes/docs/cenas/chefes/receita.json')
def texto(r):
    t = json.dumps(r, ensure_ascii=False, indent=1)
    while True:  # as listas de dentro para fora, enquanto couberem numa linha
        n = re.sub(r'\[\s*\n\s*((?:[^\[\]{}\n]|\[[^\[\]\n]*\])+(?:\n\s*(?:[^\[\]{}\n]|\[[^\[\]\n]*\])+)*)\n\s*\]', lambda m: '[' + re.sub(r'\s*\n\s*', ' ', m[1]) + ']', t)
        if n == t: return t + '\n'
        t = n
if __name__ == '__main__': r = json.load(open(P)); t = texto(r); assert json.loads(t) == r; open(P, 'w').write(t); print(len(t.splitlines()))
