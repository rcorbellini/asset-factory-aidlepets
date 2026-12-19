import json

import numpy as np
import pytest
from PIL import Image, ImageDraw

import cardline_spec as spec
from character import build_character, fit_piece, isolate


def drawing(background=(30, 34, 48, 255)):
    """Um boneco de pixel art grande, com contorno, num fundo liso e com um texto solto ao lado."""
    image = Image.new("RGBA", (300, 260), background)
    d = ImageDraw.Draw(image)
    d.rectangle((70, 40, 230, 230), fill=(90, 30, 20, 255))
    d.rectangle((80, 50, 220, 220), fill=(180, 90, 60, 255))
    d.rectangle((110, 90, 190, 120), fill=(20, 10, 10, 255))
    d.rectangle((130, 160, 170, 190), fill=(255, 150, 40, 255))
    d.rectangle((260, 10, 280, 20), fill=(250, 250, 250, 255))
    return image


def test_isolate_keeps_only_the_character():
    piece = isolate(drawing())
    assert piece.size == (161, 191)
    assert set(piece.getchannel("A").tobytes()) <= {0, 255}
    with pytest.raises(ValueError):
        isolate(Image.effect_noise((120, 120), 90).convert("RGBA"))
    with pytest.raises(ValueError):
        isolate(drawing(), (0, 0, 400, 10))


def test_character_kit_follows_the_cardline_contract(tmp_path):
    folder = build_character(
        drawing(), "golem-teste", "adulto", "golem", "brasa", None, tmp_path
    )
    kit = folder / "cardline/web/pets/golem-teste"
    assert spec.check_kit(kit) == []
    manifest = json.loads((kit / "manifest.json").read_text())
    assert set(manifest["animations"]) == set(spec.CLIPS)
    assert manifest["animations"]["power"]["releaseFrame"] == 6
    assert manifest["skinColors"] and manifest["factory"]["body"] == "golem"
    with Image.open(folder / "cardline/petgolemteste_art/adulto.png") as still:
        assert still.size == (48, 48) and still.getbbox()[3] == spec.FOOT_ROW + 1
    with Image.open(kit / "pose-idle.png") as idle:
        a = np.asarray(idle)[:, :384]
        assert len(np.unique(a[a[..., 3] > 0][:, :3], axis=0)) <= 32
    assert (folder / "preview.gif").exists() and (folder / "relatorio.md").exists()
    young = build_character(
        drawing(), "golem-teste", "filhote", "golem", "brasa", None, tmp_path
    )
    assert spec.check_kit(young / "cardline/web/pets/golem-teste/child") == []


def test_kit_check_names_the_problem(tmp_path):
    folder = build_character(
        drawing(), "golem-teste", "jovem", "golem", "brasa", None, tmp_path
    )
    kit = folder / "cardline/web/pets/golem-teste/young"
    manifest = json.loads((kit / "manifest.json").read_text())
    del manifest["animations"]["sleep"]
    manifest["animations"]["attack"]["releaseFrame"] = 3
    (kit / "manifest.json").write_text(json.dumps(manifest))
    Image.new("RGBA", (384, 384)).save(kit / "pose-walk.png")
    problems = " ".join(spec.check_kit(kit))
    assert (
        "Falta o clipe sleep" in problems
        and "solta no quadro 6" in problems
        and "pose-walk.png" in problems
    )


@pytest.mark.parametrize("kind", list(spec.PIECES))
def test_pieces_land_on_the_cardline_size(kind):
    piece = fit_piece(drawing(), kind)
    assert spec.check_piece(piece, kind) == []


def test_bad_names_are_refused(tmp_path):
    with pytest.raises(ValueError):
        build_character(drawing(), "Golem", output=tmp_path)
