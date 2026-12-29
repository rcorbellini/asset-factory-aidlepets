"""Os moldes: o texto que cada tipo de arte leva ao pintor, tirado dos pedidos que deram certo.

A pessoa descreve só a coisa (em português mesmo). O traço, a luz, a pose e o fundo são sempre os nossos, e vêm daqui.
`lado` é a medida no jogo, em pixels: None quer dizer que a pintura inteira é usada."""

TRACO = "painted in exactly the same hand-pixeled art style, brush language and pixel density as image 1"
BLOCOS = "big chunky pixels, simple clean clusters of three or four tones"
LIMPO = "completely empty: no floor, no cast shadow, no frame, no lines and no text."
LILAS, PESSEGO, SALVIA = "pale grey-lilac", "pale peach", "medium sage green"
FUNDOS = {"Lilás": LILAS, "Pêssego": PESSEGO, "Verde-sálvia": SALVIA}


def _fundo(cor):
    return f"The background is one plain flat {cor} colour, {LIMPO}"


def _bicho(texto, cor):
    return (
        f"One single creature standing alone in the middle of an empty picture: {texto} It wears a plain cream cotton scarf or ribbon tied in a small knot, "
        "with two short loose ends. It is the hero of a cozy adventure game, a beloved gentle companion that lives with a family: friendly and brave, never "
        "scary, with a very big head and two very large round shiny eyes far apart, each with a coloured iris and one white glint, and a small closed mouth. "
        "Three-quarter view, facing right, the whole body visible, arms, legs and tail apart from each other, filling most of the picture with a small empty "
        f"margin all around. It is {TRACO}. Its colours are clean, bright and luminous, with soft shading in a few clear tones and a thin warm rim of light "
        f"along the upper left edge. The thin outline is a dark tone of the colour of the body itself, warm and never black. {_fundo(cor)}"
    )


def _monstrinho(texto, cor):
    return (
        f"Video game monster sprite {TRACO}: thin dark outlines, chunky clustered shapes in three tones, light from the upper left, muted colours with one "
        f"saturated glowing accent. One single small monster: {texto} It is seen from the side in a slightly high three-quarter view, walking to the right: "
        "the head and the face are on the right side of its body, the back and the tail on the left side. Simple bold silhouette that reads at a tiny size, "
        f"big clear eyes, fierce but charming, full of personality. The whole creature is visible, centred, with empty space around it. {_fundo(cor)}"
    )


def _chefao(texto, cor):
    return (
        f"Video game boss sprite {TRACO}: {BLOCOS}, thin dark outlines, light from the upper left, muted colours with one saturated glowing accent. Large "
        f"simple shapes that read at a small size, no tiny details. One gigantic creature: {texto} Seen from a slightly high three-quarter view, turned to "
        "the right: the head and the face are on the right side of the picture, the back on the left side. One single creature, the whole body visible, "
        "centred, with empty space around it. Massive, ancient and imposing, with a bold simple silhouette and a lot of personality in the face. "
        f"{_fundo(cor)}"
    )


def _item(texto, cor):
    return (
        f"Video game item icon {TRACO}: {BLOCOS}, rich warm colours with soft shadows, light from the upper left, a thin very dark warm outline. Large "
        "simple shapes that read at a very small size, no tiny details. Its proportions are short, chubby and toy-like. The object: "
        f"{texto} One single object, alone and centred, filling most of the picture, with a little empty space around it. It is only the object: if it can "
        f"be worn, it is hollow and empty, and nobody wears it. No person, no animal, no face, no eyes, no body, no legs, no hand. {_fundo(cor)}"
    )


def _rancho(texto, cor):
    return (
        f"Video game farm prop sprite {TRACO}: {BLOCOS}, warm late afternoon light from the upper left, soft shadows, a thin very dark warm outline. Large "
        "simple shapes that read at a very small size, no tiny details. It is used and cared for: worn wood, moss on stone, mended cloth. The object: "
        f"{texto} One single object, standing upright, seen from the front and slightly from above, complete, alone and centred, filling most of the "
        f"picture, with a little empty space around it. No creature, no person. {_fundo(cor)}"
    )


def _magia(texto, cor):
    return (
        f"Video game visual effects sprite sheet {TRACO}: chunky clustered shapes in three tones, one saturated glowing accent, crisp hard pixel edges, no "
        f"blur and no gradients. The sheet shows one single magic spell as an animation in four steps in one row from left to right: {texto} First step: it "
        "is just being born, small and low. Second step: the full spell at its biggest. Third step: it hits and breaks apart. Fourth step: only what is left "
        "of it on the ground. The four steps are evenly spaced, with wide empty gaps between them, all standing on the same invisible ground line. Only the "
        f"effect itself, no character, no creature, no person, no hands. {_fundo(cor)} No letters, no numbers."
    )


def _icone(texto, cor):
    return (
        "A close-up painting for a video game, square, painted edge to edge in the same hand-pixeled art style, brush language and colours as image 1: chunky "
        "clustered shapes in three tones, clear dark outline around the subject, light from the upper left, crisp hard pixel edges, no blur. It shows "
        f"one single big subject that fills almost the whole square and reads at a glance even when very small: {texto} Behind it there is only one plain deep colour that reaches all four edges of the picture, "
        "darker in the corners and a little lighter around the subject. The background is empty and simple: no pattern, no tile, no button, no card, no square drawn inside the picture, no frame, no border. No text, "
        "no letters, no numbers, no person."
    )


# nome no formulário: (molde, largura, altura, passos, lado no jogo, tem fundo para tirar)
TIPOS = {
    "Bichinho": (_bicho, 640, 640, 8, None, True),
    "Monstrinho": (_monstrinho, 512, 448, 8, 72, True),
    "Chefão": (_chefao, 672, 576, 8, 190, True),
    "Item ou equipamento": (_item, 512, 512, 8, 48, True),
    "Comida": (_item, 512, 512, 8, 48, True),
    "Coisa do rancho ou baú": (_rancho, 576, 576, 8, 64, True),
    "Magia em quatro momentos": (_magia, 1536, 512, 6, None, True),
    "Ícone de talento": (_icone, 512, 512, 6, 48, False),
}

# nome no formulário: a pintura de `estilo/lugares`
LUGARES = {
    "Rancho": "rancho",
    "Praça": "praca",
    "Campo de treino": "campo",
    "Feira": "feira",
    "Bosque": "bosque",
    "Praia": "praia",
    "Pântano": "pantano",
    "Geleira": "geleira",
    "Dunas": "dunas",
    "Cidadela do céu": "cidadela",
    "Abismo": "abismo",
    "Vulcão": "vulcao",
    "Pico": "pico",
    "Gruta": "gruta",
    "Pedreira": "pedreira",
    "Forte": "forte",
    "Arena": "arena",
}
# os lugares que emprestam o traço: um pedaço da pintura deles, em `estilo`
TRACOS = {
    n: k
    for n, k in LUGARES.items()
    if k in ("praca", "bosque", "praia", "pantano", "geleira", "dunas", "cidadela", "abismo", "vulcao", "pico", "gruta", "pedreira")
}
NOVO = "Lugar novo"


def pintura(tipo, texto, fundo=None):
    molde, w, h, n, *_ = TIPOS[tipo]
    cor = FUNDOS.get(fundo, SALVIA if tipo == "Chefão" else PESSEGO if tipo in ("Item ou equipamento", "Comida", "Magia em quatro momentos") else LILAS)
    return {"p": molde(_frase(texto), cor), "cru": 1, "w": w, "h": h, "n": n}


def varia(texto, w, h, icone=False):
    """a mesma coisa, com uma mudança: a imagem 1 é a pintura escolhida"""
    fundo = "" if icone else " The background stays one plain flat colour exactly as in image 1, empty, with no floor, no cast shadow, no frame and no lines."
    return {
        "p": "The same subject of image 1, in exactly the same hand-pixeled art style, brush language, pixel density, outlines and colours as image 1, "
        f"clearly the same one, with the same proportions and the same size. Only this changes: {_frase(texto)} Everything else stays as it is in image 1. "
        f"The whole subject is visible.{fundo} No text.",
        "cru": 1,
        "w": w,
        "h": h,
        "n": 8,
    }


def cenario(texto, novo=False):
    fim = "No characters, no people, no animals, no text, no user interface."
    if novo:
        p = (
            "Hand-pixeled pixel art game environment painted in exactly the same brush language and pixel density as image 1, but a completely different "
            "place. High three-quarter top-down camera, orthographic, vertical composition, the painting bleeds past all four edges with no border. Very "
            "wide establishing shot from high above: the main landmark is only one quarter of the image width, rocks and bushes are tiny, and the open "
            f"walkable ground covers about two thirds of the picture and is calm, with large soft patches in close tones. The place: {_frase(texto)} {fim}"
        )
    else:
        p = (
            "Repaint image 1 as the very same place. Keep exactly the same layout, every object in the same position, at the same size and with the same "
            "shape, and the same hand-pixeled art style with crisp small square pixels and clustered foliage. The wide open ground in the middle stays "
            f"empty. Only this changes: {_frase(texto)} {fim}"
        )
    return {"p": p, "cru": 1, "w": 752, "h": 1200, "n": 8}


def _frase(texto):
    texto = " ".join(texto.split())
    return texto if texto[-1:] in ".!?" else texto + "."
