"""a pintura do adulto e as partes que a ferramenta achou, com a régua (em pixels da pintura). uso: ver_partes.py SAIDA.png chave [chave…]"""
import sys,json,os,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,os.path.expanduser('~/gerador-cenarios/pet')); os.chdir(os.path.expanduser('~/gerador-cenarios'))
from partes import *
from PIL import Image, ImageDraw
P=json.load(open('pet/escolhas.json'))['adulto']; M=json.load(open('pet/mapas.json'))['adulto']; A=json.load(open('pet/ajustes.json')); K=sys.argv[2:]
W=Image.new('RGB',(1280,640*len(K)))
for i,k in enumerate(K):
    aj=A.get(k+'.adulto',{}); r=partes(P[k],M[k],k.split('-')[0],ajuste=[*(tuple(a) for a in aj.get('ajuste',())),*(('c',*v,PATA,CORPO,PATA,NADA,BRACO) for v in aj.get('pernas',()))],mao=aj.get('olhos')); m,c=r[0],r[1]; V=np.zeros((*m.shape,3),'uint8'); per=pernas(Image.open(P[k]).convert('RGB'),m,c,k.split('-')[0],aj.get('pernas'))
    for q,v in COR.items(): V[c==q]=v
    for q in range(1,per.max()+1): V[(c==PATA)&(per==q)]=[(50,110,250),(120,170,255),(20,60,170),(160,220,255),(0,30,110),(90,90,200)][(q-1)%6]
    V[~m]=(20,20,24); W.paste(Image.open(P[k]).convert('RGB'),(0,640*i)); W.paste(Image.fromarray(V),(640,640*i)); d=ImageDraw.Draw(W); print(k,aj)
    for g in range(0,640,80):
        for o in (0,640): d.line([(o+g,640*i),(o+g,640*i+640)],fill=(255,255,255)); d.line([(o,640*i+g),(o+640,640*i+g)],fill=(255,255,255)); d.text((o+g+2,640*i+2),str(g),fill=(255,255,0)); d.text((o+2,640*i+g+2),str(g),fill=(255,255,0))
W.save(sys.argv[1])
