"""passo 1: o desenho de cada bicho, quatro propostas numa folha; todos virados para a direita"""
import json
EST = "Video game monster design sheet painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1: thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, light from the upper left, muted hazy colours with one saturated glowing accent. "
FIM = " The four designs stand in one single row, evenly spaced, each complete with empty space around it. Every one is seen from the side in a slightly high three-quarter view, walking to the right: the head and the face are on the right side of its body, the back and the tail on the left side. Simple bold silhouette that reads at a tiny size, big head, big clear eyes, fierce but charming. The background is one plain flat pale lavender colour, empty, with no floor, no cast shadows, no frames and no lines. No text, no letters, no numbers, no user interface."
def desenho(d): return EST + f"Four different design proposals of the same small monster: {d}." + FIM
M = {
 'caranguejo': "a real beach crab with a wide flat teal shell, eight thin pointed legs, two eyes on stalks, one enormous heavy pincer held in front and one tiny pincer, a small barnacle and a strand of seaweed on the shell",
 'joaninha': "a ladybug beetle seen from the side, walking on six short black insect legs close to the ground, with a tall round glossy moss-green dome shell with big dark spots, a small dark head with cream eyes and two short antennae",
 'magmazinho': "a little puddle-like blob of glowing molten lava, soft and drooping, with no arms and no legs, three plates of dark cooled crust floating on its top like a cracked lid, two angry dark eyes in the glowing lava and a tiny flame at the tip",
 'gosma': "a blob of translucent green jelly leaning forward, with no arms and no legs, a soft tail tip of gel drooping behind it, a cloudy dark core floating inside the body, heavy grumpy eyelids over two white eyes and a crooked smirk with one little tooth",
}
json.dump({k: dict(cru=1, w=1280, h=320, n=6, refs=['mon/estilo-vulcao.png' if k == 'magmazinho' else 'mon/estilo-bosque.png'], p=desenho(d)) for k, d in M.items()}, open('p81.json', 'w'), ensure_ascii=False, indent=1)
