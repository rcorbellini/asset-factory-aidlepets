import json, sys, os; sys.path.insert(0, 'pet')
from especies import *
so = sys.argv[2].split(',') if len(sys.argv) > 2 else list(E)
json.dump({k.replace('.', '-'): dict(cru=1, w=640, h=640, n=8, refs=refs(k), p=adulto(k)) for k in E if k in so or k.split('.')[0] in so}, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
print(len(json.load(open(sys.argv[1]))))
