from pathlib import Path

import yaml
from PIL import Image

from asset_factory import prepare


def test_bosque():
    root = Path(__file__).resolve().parents[1]
    for name, factor in [("bosque", 2), ("bosque-188", 1)]:
        profile = root / "profiles" / f"{name}.yaml"
        cfg = yaml.safe_load(profile.read_text())
        with Image.open(profile.parent / cfg["reference"]) as ref:
            native, canvas = prepare(ref, cfg)
        assert native.size == (188 * factor, 300 * factor)
        assert native.getchannel("A").getextrema() == (255, 255)
        assert canvas.size == (752, 1200)
        assert cfg["scale"] * factor == 2
    with Image.open(root / "art/bosque/bosque-722.png") as selected:
        assert selected.size == (376, 600)
        assert len(selected.getcolors(256)) <= 256
