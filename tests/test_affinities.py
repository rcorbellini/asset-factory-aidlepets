from PIL import Image

import affinities
import nursery


def test_families_have_distinct_outlines():
    for kind, base in affinities.PRIMARY.items():
        shapes = {
            affinities.appendage(kind, e).getchannel("A").tobytes()
            for e in affinities.RAMPS
            if e != base
        }
        assert len(shapes) == 5


def test_the_growth_is_registered_once(tmp_path):
    for kind, primary in affinities.PRIMARY.items():
        Image.new("RGBA", (2, 2), "#ad6338").save(tmp_path / "pose-idle-body.png")
        m = {
            "factory": {},
            "layers": [],
            "animations": {
                "attack": {
                    "frameData": [{"anchors": {"eyes": [200, 180]}}],
                    "overrides": {},
                }
            },
        }
        for _ in range(2):
            affinities.install(tmp_path, m, kind)
        assert m["primary"] == primary
        assert len(m["layers"]) == 5
        assert all((tmp_path / layer["src"]).is_file() for layer in m["layers"])
        affinities.ages(tmp_path, m)
        assert (tmp_path / "child/manifest.json").is_file()


def test_the_nursery_preserves_contacts_and_distinct_tails():
    for species in nursery.SPECIES:
        for pose in ("attack", "walk", "pick", "drink"):
            frames = [nursery.render(species, e, pose, 4) for e in affinities.RAMPS]
            assert len({im.tobytes() for im, _ in frames}) == 6
            for im, points in frames:
                assert im.getbbox() and "projectile" in points
                if pose in ("drink", "pick"):
                    assert "contact" in points


def test_action_table_follows_the_exporter():
    import re
    from pathlib import Path

    import cardline_spec as spec
    from round_rig import CONTACTS

    guide = (Path(__file__).parents[1] / "docs/arte-pets.md").read_text()
    rows = re.findall(r"^\| (\w+) \| (\d+) × (\d+) \| (sim|não) \|", guide, re.MULTILINE)
    clips = {
        name: (int(count), int(ms), loop == "sim") for name, count, ms, loop in rows
    }
    assert clips == spec.CLIPS | CONTACTS
    assert len(rows) == 20 and sum(v[0] for v in clips.values()) == 157
