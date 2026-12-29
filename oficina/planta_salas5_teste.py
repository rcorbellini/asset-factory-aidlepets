from planta_salas5 import *
palm, pf = piece('praia', 'palm'); rock, rf = piece('praia', 'rock'); print(palm.size, pf, rock.size, rf)
a = beach(1)
for x, y, z, f in ((38, 92, .5, 0), (132, 84, .44, 1), (300, 88, .46, 0), (430, 96, .54, 1)): paste(a, palm, pf, x, y, z, f, (26 * z * 1.5, 5))
save('ilha-teste', a)
s = old('ruinas-guardiao', 71); a = plateau(1, src=s); lift(a, s, (0, 40, 480, 130), ['#a09c78', '#98957a', '#a6a07c'], 24, 160); lift(a, s, (0, 160, 480, 216), ['#a09c78', '#98957a', '#a6a07c'], 24, 160); save('ruinas-teste', a)
save('mar-teste', sea(1))
q = Image.new('RGB', (960, 1310)); [q.paste(Image.open(O + n + '-teste.png'), (0, i * 437)) for i, n in enumerate(('ilha', 'ruinas', 'mar'))]; q.save('/tmp/claude-1000/s/905935378736/scratchpad/planta5.png')
