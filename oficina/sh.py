import sys
from PIL import Image
d,ns,ss,out=sys.argv[1:];ns=ns.split(',');ss=ss.split(',')
o=Image.new('RGB',(len(ns)*380,len(ss)*606))
for i,n in enumerate(ns):
    for j,s in enumerate(ss): o.paste(Image.open(f'{d}/{n}_{s}.png').resize((376,600),4),(i*380,j*606))
o.save(out)
