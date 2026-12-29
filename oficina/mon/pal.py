import sys; sys.path.insert(0, '.')
import numpy as np
from mon.corta import monta
from mon.escolhas import BURACO, fontes, T
from mon.fichas import F
from mon.regioes import R
from mon.cores import regiao, hsv
import os
for k in sys.argv[1].split(','):
    fs = {p: v for p, v in fontes(k).items() if os.path.exists(v)}; r = monta(fs, T[k], F[k][3] in ('voa', 'flutua'), buraco=BURACO.get(k, 70)); q = np.concatenate([v[0][v[0][..., 3] > 0][:, :3] for v in r.values()]); pal, n = np.unique(q, axis=0, return_counts=True); reg = regiao(pal, R[k]['cor']) if k in R else []
    print(k); print('  '.join(f"{'*' if tuple(int(x) for x in c) in reg else ' '}{round(hsv(c)[0]):3d}/{hsv(c)[1]:.2f}/{hsv(c)[2]:.2f}:{100*m//len(q)}%" for m, c in sorted(zip(n, pal), key=lambda t: -t[0])))
