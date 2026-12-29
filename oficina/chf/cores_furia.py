"""cores_furia.py: as cores da fúria (que só existem no que muda) continuam no mesmo lugar depois dos retoques? compara com a folha do último commit"""
import json, os, io, subprocess, numpy as np
from PIL import Image
os.chdir(os.path.expanduser('~/aidlepets-chefes')); R='docs/cenas/chefes'; rec=json.load(open(R+'/receita.json'))['bichos']; N='a e b c d r fa fe fb fc fd x'.split()
for k,r in rec.items():
    w,h=r['celula']; im=np.array(Image.open(f'{R}/{k}.png').convert('RGBA')); old=np.array(Image.open(io.BytesIO(subprocess.run(['git','show',f'HEAD:{R}/{k}.png'],capture_output=True).stdout)).convert('RGBA')); ks=[int(x.lstrip('#'),16) for x in r.get('furia') or {}]; o=[]
    for i,n in enumerate(N):
        c=im[i//6*h:i//6*h+h,i%6*w:i%6*w+w]; b=old[i//6*h:i//6*h+h,i%6*w:i%6*w+w]; hx=lambda q: np.isin((q[...,0].astype(int)<<16)|(q[...,1].astype(int)<<8)|q[...,2],ks)&(q[...,3]>0); a1,b1=hx(b),hx(c); s,e=int((a1&~b1).sum()),int((b1&~a1).sum())
        if s or e: o.append(f'{n} saiu {s} entrou {e}')
    print('%-13s'%k,len(ks),'mudou' if (im!=old).any() else '-',o)
