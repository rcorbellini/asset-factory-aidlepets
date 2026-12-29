"""a Rainha das Doze, primeira volta: três corpos (sem as cabeças dos filhos, que são peças). uso: rainha1.py pNN.json"""
import json, sys
EST = ("Video game final boss character painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1: thin dark blue outlines, purple-blue shadows, chunky clustered shapes in clean tones, light from the upper left, "
       "muted hazy colours with one saturated glowing accent, rich fine detail. ")
FIM = (" She is seen from a slightly high three-quarter view, turned to the right. The whole creature is visible from the top of the crown to the ground, centred, with empty space around it. Elegant, ancient, majestic and dangerous, the most important monster of the game, with a bold silhouette. "
       "The background is one plain flat pale lavender colour, empty, with no floor, no cast shadow, no frame and no lines. No text, no letters, no user interface. No humans.")
CAB = ("her own head is the long narrow noble head of a serpent dragon with smooth wine-red scales, eyes closed and calm, and she wears a tall golden crown with twelve slender points, each point tipped with a small round jewel of a different colour, and one glowing amber eye set in the middle of the crown")
D = {
 # o trono: enrolada em duas voltas, o tronco em pé, os braços apoiados
 'A': ("A colossal serpent queen, the mother of all monsters. Her thick deep wine-red serpent body is coiled in two heavy rings on the ground like a throne, with big overlapping scales lit by coral pink light on their upper edges and a tapering tail tip behind. From the coils rises a tall upright torso with a broad chest armoured in shining mother-of-pearl plates, "
       "two long strong arms with long dark claws resting on the front ring like a queen on her throne, golden rings around her neck and wrists; " + CAB + "."),
 # o capelo: o pescoço abre como o de uma naja, com doze escamas de nácar
 'B': ("A colossal serpent queen, the mother of all monsters. Her thick deep wine-red serpent body is coiled in two heavy rings on the ground, with big overlapping scales lit by coral pink light, and her upper body rises tall and curved like a cobra ready to strike, the belly covered in shining mother-of-pearl plates. Behind her head a huge wide royal hood opens like a fan, wine-red with a golden rim, decorated with twelve oval pearly scales, "
       "two long arms with long dark claws held in front of her; " + CAB + "."),
 # a que avança: o corpo baixo e comprido, apoiada nas garras, a cauda erguida atrás
 'C': ("A colossal serpent queen, the mother of all monsters, leaning forward over her prey. Her heavy deep wine-red serpent body winds in big loops on the ground behind her with the tail raised high, big overlapping scales lit by coral pink light, a mane of long dark spines down her back; the front of her body rises and leans to the right, supported by two huge muscular arms with long dark claws planted on the ground, "
       "a broad chest armoured in shining mother-of-pearl plates and golden rings around her neck; " + CAB + "."),
}
if __name__ == '__main__':
    P = {f'rainha-{k}': dict(cru=1, w=896, h=896, n=8, refs=['mon/estilo-praca.png'], p=EST + t + FIM) for k, t in D.items()}
    json.dump(P, open(sys.argv[1], 'w'), indent=1); print(len(P))
