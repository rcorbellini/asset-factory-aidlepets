"""Converte uma guia de alta resolução na base de avaliação do AIdlePets."""

import argparse
from pathlib import Path

from PIL import Image, ImageOps

from asset_factory import snap


def study(guide):
    size = (376, 600)
    pixels = snap(
        ImageOps.fit(
            guide.convert("RGB"), (1128, 1800), method=Image.Resampling.NEAREST
        ),
        Image.new("RGBA", size, "white"),
        {"cell": 3, "mask": False, "palette": "none"},
    )
    return pixels.quantize(
        colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    ).convert("RGB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("guide", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.guide.resolve() == args.output.resolve():
        parser.error("Escolha outro arquivo para a base e preserve a guia.")
    with Image.open(args.guide) as source:
        study(source).save(args.output, format="PNG")
