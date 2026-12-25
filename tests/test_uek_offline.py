"""Ek Linux kontrolü. Girdiler sentetiktir, üretici yazılımına gerek yoktur."""
from pathlib import Path

import ezdxf


def test_uek_dialux_and_preview(env):
    s = env["server"]
    tmp = env["tmp"]
    export = tmp / "armatur.dxf"
    doc = ezdxf.new("R2018")
    doc.units = 4
    doc.blocks.new("LED24").add_circle((0, 0), 120)
    doc.modelspace().add_blockref("LED24", (1200, 1400))
    doc.saveas(export)
    before = export.read_bytes()
    info = s.dialux_inspect(str(export))
    assert any(b["block"] == "LED24" and b["count"] == 1 for b in info["blocks"])
    tr = s.dialux_align([0, 0], [1000, 0], [0, 0], [1000, 0])
    assert tr["scale"] == 1 and tr["residual"] < 1e-6
    table = tmp / "armatur.csv"
    table.write_text("Luminaire;Quantity;P [W];Φ [lm]\nLED24;1;24;2000\n", encoding="utf-8")
    assert s.import_luminaire_list(str(table))["rows"][0]["watts"] == 24
    cs = s.dialux_import("demo", "4F", str(export), block_names=["LED24"],
                         transform=tr, watts_by_type={"LED24": 24})
    assert cs["found_in_file"] == 1
    s.apply_changes("demo", "4F", cs["changeset_id"])
    drawings = s.generate_views("demo", "4F", ["lighting"])
    assert Path(drawings["files"][0]["dxf"]).is_file()
    image = s.get_preview_image("demo", "4F", "lighting")
    assert Path(image.path).read_bytes().startswith(b"\x89PNG")
    assert export.read_bytes() == before
