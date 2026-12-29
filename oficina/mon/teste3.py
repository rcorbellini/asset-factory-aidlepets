"""passo 2: as poses a partir do desenho escolhido. A) folha com cinco cópias; B) uma pose por imagem"""
import json, numpy as np
from PIL import Image
def recorta(f, i, n=4):
    im = Image.open(f).convert('RGB'); w = im.width // n; return im.crop((i * w, 0, (i + 1) * w, im.height))
ESC = {'joaninha': ('r81/joaninha_82.png', 0), 'caranguejo': ('r81/caranguejo_82.png', 1), 'magmazinho': ('r81/magmazinho_81.png', 2)}
POSE = {
 'joaninha': ("standing still, exactly as in image 1", "walking, the legs in the opposite step", "crouched very low to the ground, the green shell split open in the middle and lifted, about to charge", "charging to the right head first, the body tilted forward and stretched, the shell open and transparent wings buzzing behind", "hurt, tilted backwards with its eyes squeezed shut and its legs in the air"),
 'caranguejo': ("standing still, exactly as in image 1", "walking sideways, the legs in the opposite step", "rearing back with the enormous pincer raised high above its head, wide open", "striking to the right, the enormous pincer stretched far forward and snapping shut", "hurt, tilted backwards with its eyes squeezed shut"),
 'magmazinho': ("standing still, exactly as in image 1", "hopping, the whole body stretched tall in the air", "squashed flat and wide, leaning back to the left, cheeks swollen, about to spit", "lunging to the right with a huge wide open glowing mouth full of lava", "hurt, squashed, with its eyes squeezed shut"),
}
EST = "exactly the same hand-pixeled art style, brush language, pixel density, outlines and colours as image 1"
P = {}
for k, (f, i) in ESC.items():
    c = recorta(f, i); a = np.array(c); bg = tuple(int(v) for v in np.median(a[:8].reshape(-1, 3), 0))
    s = Image.new('RGB', (1280, 320), bg)
    for j in range(4): s.paste(c.resize((256, 256), Image.LANCZOS) if 0 else c.crop((32, 32, 288, 288)), (j * 256 + 0, 32))
    s.paste(c.crop((32, 32, 288, 288)), (1024, 32)); s.save(f'mon/{k}-5.png'); c.save(f'mon/{k}-1.png')
    p = POSE[k]
    P['F' + k] = dict(cru=1, w=1280, h=320, n=6, refs=[f'mon/{k}-5.png'], p=f"Image 1 shows the same small monster five times in a row. Redraw it as an animation sheet in {EST}: the same creature with the same face, facing right in all five drawings, but each one in a different pose. From left to right: 1) {p[0]}; 2) {p[1]}; 3) {p[2]}; 4) {p[3]}; 5) {p[4]}. The background stays one plain flat pale lavender colour, empty, with no floor and no cast shadows. No text, no letters, no numbers.")
    for j, t in enumerate(p[1:], 1):
        P[f'U{k}{j}'] = dict(cru=1, w=384, h=320, n=6, refs=[f'mon/{k}-1.png'], p=f"The same small monster of image 1, in {EST}, facing right, now in a new pose: {t}. The whole creature is visible with empty space around it. The background stays one plain flat pale lavender colour, empty, with no floor and no cast shadows. No text.")
json.dump(P, open('p82.json', 'w'), ensure_ascii=False, indent=1); print(len(P))
