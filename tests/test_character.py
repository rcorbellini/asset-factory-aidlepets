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


def test_mino_rig_and_api(tmp_path, monkeypatch):
    from pathlib import Path

    from fastapi.testclient import TestClient

    import api

    monkeypatch.setattr(api, "RUNS", tmp_path)
    client = TestClient(api.app)
    image = Path("art/mino/partes.png").read_bytes()
    response = client.post(
        "/characters?name=mino&rig=bolota",
        content=image,
        headers={"Content-Type": "image/png"},
    )
    assert response.status_code == 200, response.text
    folder = tmp_path / response.json()["run"]
    kit = folder / "cardline/web/pets/mino"
    model = json.loads((kit / "manifest.json").read_text())
    clips = model["animations"]
    assert set(clips) == set(spec.CLIPS) | {"drink", "pick"}
    assert len(list((folder / "parts").glob("*.png"))) == 7
    assert len(list((folder / "clips").glob("*.gif"))) == 20

    def point(clip, index, key):
        return clips[clip]["frameData"][index]["anchors"][key]

    assert point("walk", 2, "footLeft")[1] < point("walk", 2, "footRight")[1]
    assert point("walk", 6, "footLeft")[1] > point("walk", 6, "footRight")[1]
    assert point("attack", 6, "projectile")[0] > point("attack", 3, "projectile")[0]
    assert point("drink", 4, "mouth") == point("drink", 4, "contact")
    assert point("pick", 4, "handLeft") == point("pick", 4, "contact")
    (kit / "pose-walk-fists.png").unlink()
    assert any("fists" in p for p in spec.check_kit(kit))


def test_invalid_sheet_and_body(tmp_path):
    with pytest.raises(ValueError, match="prancha"):
        build_character(
            drawing(), "teste", body="bolota", rig="bolota", output=tmp_path
        )
    with pytest.raises(ValueError, match="bolota"):
        build_character(drawing(), "teste", body="ave", rig="mino", output=tmp_path)


def test_breu_joints_and_eyes():
    from pathlib import Path

    import round_rig as rig

    with Image.open(Path(__file__).parents[1] / "art/breu/partes.png") as image:
        parts = rig.split(image, "breu")
    assert set(parts) == set(rig.GOLEM)

    def frame(clip, i):
        return rig.render(parts, clip, i, "breu")

    assert (
        frame("blink", 2)[1]["body"].tobytes() != frame("idle", 0)[1]["body"].tobytes()
    )
    assert (
        frame("attack", 6)[2]["projectile"][0] > frame("attack", 3)[2]["projectile"][0]
    )
    for clip, anchor in (("drink", "mouth"), ("pick", "handLeft")):
        points = frame(clip, 4)[2]
        assert points["contact"] == points[anchor]


def test_sprout_seeds_and_leaf_contacts():
    from pathlib import Path

    import round_rig
    import sprout_rig

    with Image.open(Path(__file__).parents[1] / "art/brotinho/partes.png") as sheet:
        parts = round_rig.split(sheet, "brotinho")
    assert set(parts) == set(sprout_rig.PARTS)
    for clip, (count, *_) in (spec.CLIPS | round_rig.CONTACTS).items():
        for i in range(count):
            frame, layers, points = sprout_rig.render(parts, clip, i)
            left, top, right, bottom = frame.getbbox()
            assert min(left, top) > 0 and max(right, bottom) < 48, (clip, i)
            if clip in spec.STRIKES and i == spec.RELEASE:
                assert points["projectile"][1] < points["eyes"][1]
                assert layers["light"].getbbox()
            if clip in round_rig.CONTACTS and i == 4:
                assert (
                    points["contact"]
                    == points["mouth" if clip == "drink" else "handRight"]
                )
