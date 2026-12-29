from salas6 import *
def ve(n, fs):  # as máscaras das moitas, para conferir
    q = Image.new('RGB', (2 * 484, len(fs) * 220))
    for j, k in enumerate(fs):
        for i, left in enumerate((1, 0)):
            a = np.full((H, W, 3), 230.0); canto(a, k, left); q.paste(Image.fromarray(a.astype('uint8')).resize((480, 216)), (i * 484, j * 220))
    q.save(n)
ve('/tmp/claude-1000/s/905935378736/scratchpad/cantos.png', ['A-cd_91', 'A-cd_92', 'B-cc_92', 'C-cd_92', 'B-cd_91'])
