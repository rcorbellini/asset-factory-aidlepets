import json
EST=("in exactly the same hand-pixeled art style, brush language and pixel density as image 2: soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, a few tiny warm lights. The light is a little brighter than in image 2. ")
KEEP="Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. "
N=" No characters, no people, no animals, no text, no user interface."
D={'pantano':"A misty swamp in the morning: old willows with hanging leaves at the top, bright teal water with water lilies and pink lotus flowers on both sides, a wooden boardwalk at the top and another at the bottom, a small rowing boat at the right, reeds and red mushrooms on the margins, one curved mossy root and one clump of reeds standing on the open ground. The ground is a calm island of soft sage green moss, light and clean, with a few darker mossy patches."}
json.dump({k:{'p':"Repaint the place shown in image 1 "+EST+KEEP+w+N,'refs':[f'planta/{k}-off.png','bosque-base.png']} for k,w in D.items()},open('p9.json','w'))
