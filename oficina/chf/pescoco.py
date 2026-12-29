"""recorta o pescoço da frente (com a cabeça do Dragão) da prova G_64 para virar a referência dos pescoços dos filhos"""
import sys, numpy as np
sys.path.insert(0, '.')
from PIL import Image, ImageDraw
im = Image.open('r105/rainha4-G_64.png').convert('RGB'); bg = im.getpixel((8, 8))
m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
d.polygon([(630, 50), (655, 50), (700, 150), (722, 60), (760, 60), (790, 130), (782, 170), (806, 232), (804, 268), (790, 300), (772, 312), (740, 300), (700, 280), (672, 262), (668, 238), (640, 250), (606, 300), (560, 390), (530, 460), (500, 520), (470, 590), (434, 590), (330, 588), (330, 545), (402, 520), (424, 470), (456, 410), (505, 330), (545, 250), (570, 210), (600, 186), (640, 168), (660, 150), (628, 120)], fill=255)
q = Image.new('RGB', (640, 640), bg); s = Image.composite(im, Image.new('RGB', im.size, bg), m); q.paste(s.crop((300, 30, 896, 600)), (10, 60)); q.save('chf/ref-pescoco.png'); print(q.size)
