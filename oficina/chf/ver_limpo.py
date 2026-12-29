import sys, glob, os
from PIL import Image
k=sys.argv[1]; fs=[f'chf/limpo/{k}-{p}.png' for p in 'aebcdfr' if os.path.exists(f'chf/limpo/{k}-{p}.png')]
W=420;H=360
o=Image.new('RGB',(W*4,H*2))
for i,f in enumerate(fs): o.paste(Image.open(f).resize((W,H),Image.LANCZOS),(i%4*W,i//4*H))
o.save('chf/limpo/ver.png')
