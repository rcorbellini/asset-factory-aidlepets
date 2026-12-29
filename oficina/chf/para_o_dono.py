import sys, importlib.util; sys.path[:0]=['chf','mon','.']
from PIL import Image, ImageDraw, ImageFont
import rainha_nova as N
s=importlib.util.spec_from_file_location('velha','chf/rainha-bracos/rainha_nova.py'); V=importlib.util.module_from_spec(s); s.loader.exec_module(V); V.CORPO['calma']='r133/rainha8-nua_2.png'
S='/tmp/claude-1000/s/877454578875/scratchpad/chef/'; bg=(104,126,92,255)
def caixa(im,w=360,h=262):
    z=Image.new('RGBA',(w,h),bg); b=im.getbbox(); im=im.crop(b); z.alpha_composite(im,((w-im.width)//2,h-14-im.height)); return z
hoje=caixa(Image.open(S+'antiga/rainha-1.png').convert('RGBA'))
br=V.prova('dragao',[('kraken',False),('ent',False)],fundo=(0,0,0,0)); no=N.prova('dragao',[('kraken',False),('ent',False)],fundo=(0,0,0,0))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',21); cols=[('no ar hoje',hoje),('com os braços',caixa(br)),('sem braços, pescoço que vira a cabeça',caixa(no))]; k=3
z=Image.new('RGB',(360*k*3//2,(262*k)//2+44),(40,48,36)); g=ImageDraw.Draw(z)
for i,(t,im) in enumerate(cols): im=im.convert('RGB').resize((360*k//2*1,262*k//2),0); z.paste(im,(i*im.width,44)); g.text((i*im.width+12,8),t,fill=(255,255,255),font=F)
z.save(sys.argv[1]); print(z.size)
