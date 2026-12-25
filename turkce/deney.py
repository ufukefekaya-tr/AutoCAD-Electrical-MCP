"""İki bağımsız eğitim örneğini yerel MCP stdio sunucusuyla doğrular. AutoCAD gerekmez."""

from __future__ import annotations

import asyncio
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

import ezdxf
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openpyxl import load_workbook
from PIL import Image

ROOMS = [
    dict(id="A", name="ATÖLYE", bounds=[0, 0, 8000, 6000]),
    dict(id="B", name="MONTAJ", bounds=[8000, 0, 14000, 6000]),
    dict(id="C", name="OFİS", bounds=[14000, 0, 20000, 6000]),
    dict(id="D", name="KORİDOR", bounds=[0, 6000, 20000, 8500]),
]


def record(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def base_floor(path):
    doc = ezdxf.new("R2018", setup=True)
    doc.units = 4
    m = doc.modelspace()
    for layer, color in [("Wall", 7), ("Doors", 3), ("TEXT", 7), ("FURNITURE", 8)]:
        doc.layers.add(layer, color=color)

    def line(p, q, layer="Wall"):
        m.add_line(p, q, dxfattribs={"layer": layer})

    for offset in (0, 120):
        x1, y1, x2, y2 = -offset, -offset, 20000 + offset, 8500 + offset
        m.add_lwpolyline(
            [(x1, y1), (x2, y1), (x2, y2), (x1, y2)], close=True, dxfattribs={"layer": "Wall"}
        )
    for x in [8000, 14000]:
        for dx in [-45, 45]:
            line((x + dx, 0), (x + dx, 6000))
    for room in ROOMS:
        x, y, u, v = room["bounds"]
        m.add_text(room["name"], height=205, dxfattribs={"layer": "TEXT"}).set_placement(
            (x + (1650 if room["id"] == "C" else 320), v - 490)
        )
        if room["id"] == "D":
            continue
        door = u - 1950
        for dy in [0, 90]:
            line((x, v + dy), (door, v + dy))
            line((door + 950, v + dy), (u, v + dy))
        line((door, v), (door, v - 950), "Doors")
        m.add_arc((door, v), 950, 270, 360, dxfattribs={"layer": "Doors"})
        for ix in range(x + 900, u - 1000, 2400):
            line((ix, 110), (ix + 1300, 110), "FURNITURE")
            line((ix, 165), (ix + 1300, 165), "FURNITURE")
    doc.saveas(path)


def project_files(folder):
    # Bu şema girdileri eğitim amaçlıdır. Üretici katalogları veya DWG dışa aktarımları değildir.
    for i in [1, 2]:
        doc = ezdxf.new("R2018", setup=True)
        doc.units = 4
        m = doc.modelspace()
        for layer, color in [("WIRES", 4), ("DEVICES", 2), ("LABEL", 7)]:
            doc.layers.add(layer, color=color)

        def block(name, x, attrs, points):
            if name not in doc.blocks:
                doc.blocks.new(name)
            obj = m.add_blockref(name, (x, 40), dxfattribs={"layer": "DEVICES"})
            for k, val in {**attrs, **dict.fromkeys(points, "")}.items():
                obj.add_attrib(
                    k, val, insert=(points.get(k, x), 40), dxfattribs={"flags": 1, "height": 1}
                )

        def text(value, x, y, h=2):
            m.add_text(value, height=h, dxfattribs={"layer": "LABEL"}).set_placement((x, y))

        def line(a, b, layer="DEVICES"):
            m.add_line(a, b, dxfattribs={"layer": layer})

        block("WD_M", 0, {"WD_LADDER": "1"}, {})
        text("01  /  KUMANDA" if i == 1 else "02  /  SİNYAL", 4, 61, 3.8)
        text("EĞİTİM ÖRNEĞİ   /   SAHA UYGULAMASI İÇİN DEĞİLDİR", 4, 18, 1.9)
        for x, no, key in [(6, 2 * i - 1, "X1TERM01"), (134, 2 * i, "X4TERM01")]:
            block(
                "HT0001",
                x,
                dict(TAGSTRIP="X1", TERM01=str(no), MFG="DEMO", CAT="KLM-01", DESC1="Klemens"),
                {key: x},
            )
            m.add_circle((x, 40), 1.6, dxfattribs={"layer": "DEVICES"})
            text(f"X1:{no}", x - 3, 33)
        for x, tag, name, desc, cat, t1, t2 in [
            (45, "S1", "HPB11", "Buton", "BTN-NO", "13", "14")
            if i == 1
            else (45, "K1", "HCR2", "Yardımcı kontak", None, "13", "14"),
            (95, "K1", "HCR1", "Röle", "RLY-01", "A1", "A2")
            if i == 1
            else (95, "H1", "HLT1", "Sinyal lambası", "LED-01", "X1", "X2"),
        ]:
            attrs = {"TAG1" if cat else "TAG2": tag, "DESC1": desc, "TERM01": t1, "TERM02": t2}
            if cat:
                attrs.update(MFG="DEMO", CAT=cat)
            block(name, x, attrs, {"X4TERM01": x - 6, "X1TERM02": x + 6})
            text(tag, x - 2, 50, 3)
            text(desc, x - 7, 29)
            text(t1, x - 9, 35, 1.7)
            text(t2, x + 6, 35, 1.7)
            if x == 45:
                line((39, 40), (50, 44))
                for j in (39, 51):
                    m.add_circle((j, 40), 0.7, dxfattribs={"layer": "DEVICES"})
            elif i == 1:
                m.add_lwpolyline(
                    [(89, 36), (101, 36), (101, 44), (89, 44)],
                    close=True,
                    dxfattribs={"layer": "DEVICES"},
                )
            else:
                m.add_circle((95, 40), 6, dxfattribs={"layer": "DEVICES"})
                line((91, 36), (99, 44))
                line((91, 44), (99, 36))
        for j, (x, u) in enumerate([(6, 39), (51, 89), (101, 134)], 1):
            line((x, 40), (u, 40), "WIRES")
            number = str(i * 100 + j)
            block("WD_WNH", (x + u) / 2, {"WIRENO": number}, {})
            text(number, (x + u) / 2 - 3, 42, 1.8)
        doc.saveas(folder / f"sayfa{i}.dxf")
    wdp = folder / "ATOLYE.wdp"
    wdp.write_text(
        "*[1]Atölye eğitim örneği\n=====SEC=01\n===Kumanda\nsayfa1.dxf\n===Sinyal\nsayfa2.dxf\n",
        encoding="utf-16",
    )
    return wdp


def devices():
    result = [dict(type="db", x=9900, y=7950, room="D")]

    def place(typ, room, x, y, circuit):
        result.append(dict(type=typ, x=x, y=y, room=room, circuit=circuit, db="DB-Z1"))
        if typ == "luminaire":
            result[-1].update(watts=24, luminaire_type="LED24")

    for room, cols in [("A", [1500, 3650, 5800]), ("B", [9370, 11700]), ("C", [15370, 17700])]:
        for y in (1800, 3900):
            for x in cols:
                place("luminaire", room, x, y, "L" + room)
        for x in cols:
            place("socket", room, x, 615, "P" + room)
        place("switch", room, cols[-1] - 350, 5480, "L" + room)
        place("data", room, cols[0] + 1150, 940, "P" + room)
    for x in (2350, 6700, 11600, 16400):
        place("luminaire", "D", x, 6920, "LD")
    place("ac", "A", 550, 3000, "AC1")
    place("ac", "C", 14500, 3000, "AC1")
    return result


async def run(root):
    if not __debug__:
        raise RuntimeError("Denetimler için Python -O seçeneğini kapatın.")
    root = root.resolve()
    root.mkdir(exist_ok=True, parents=True)
    for sub in ("inputs", "offline", "reports", "calls", "work"):
        folder = root / sub
        if folder.exists() and any(folder.iterdir()):
            raise FileExistsError(f"Dolu klasöre yazılmadı: {folder}")
        folder.mkdir(exist_ok=True)
    inputs = root / "inputs"
    floor = inputs / "atolye.dxf"
    base_floor(floor)
    wdp = project_files(inputs)
    original = {p.name: sha(p) for p in inputs.iterdir()}
    env = {
        "ACAD_MCP_WORKSPACE": str(root / "work"),
        "ACAD_MCP_BACKEND": "dxf",
        "ACAD_MCP_ALLOW_COMMANDS": "0",
        "MPLBACKEND": "Agg",
        "OPENBLAS_NUM_THREADS": "1",
        "OMP_NUM_THREADS": "1",
        "PYTHONUTF8": "1",
    }
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "acad_electrical_mcp.server"], cwd=str(inputs), env=env
    )
    pf = {"project": "Atolye", "floor": "Z1"}
    sequence = []
    async with stdio_client(params) as (r, w), ClientSession(r, w) as sess:
        await sess.initialize()
        tools = sorted(t.name for t in (await sess.list_tools()).tools)
        record(root / "tools.json", tools)

        async def call(tool, **args):
            sequence.append(tool)
            res = await sess.call_tool(tool, args)
            raw = res.content[0].text
            try:
                payload = json.loads(raw)
            except ValueError:
                payload = raw
            record(
                root / "calls" / f"{len(sequence):02d}_{tool}.json",
                {"args": args, "isError": res.isError, "result": payload},
            )
            if res.isError:
                raise RuntimeError(f"{tool}: {raw[:400]}")
            print(len(sequence), tool, flush=True)
            return payload

        async def apply(cs):
            args = dict(**pf, changeset_id=cs["changeset_id"])
            await call("preview_changes", **args)
            await call("apply_changes", **args)

        report_args = {"target": wdp.name, "wire_layers": ["WIRES"], "tolerance": 0.01}
        project = await call("ae_project", path=wdp.name)
        assert len(project["drawings"]) == 2 and not project["missing"]
        await call("ae_read", **report_args, detail="full")
        audit = await call("ae_audit", **report_args)
        workbook = await call("ae_report", **report_args, report="all", project="Kumanda")
        assert workbook["drawings_read"] == 2 and not workbook["unreadable"]
        rows = workbook["rows"]
        for key in ["bom", "from_to"]:
            part = await call("ae_report", **report_args, report=key, export=False)
            assert part["rows"][key] == rows[key]
            with (root / "reports" / (key + ".csv")).open(
                "w", encoding="utf-8-sig", newline=""
            ) as file:
                writer = csv.DictWriter(file, fieldnames=list(rows[key][0]))
                writer.writeheader()
                writer.writerows(rows[key])
        target = root / "reports" / "ATOLYE_BOM_FROM_TO.xlsx"
        shutil.copyfile(workbook["workbook"], target)
        book = load_workbook(target, read_only=True, data_only=True)
        assert len(book.sheetnames) >= 6
        for name in ("bom", "from_to"):
            cells = list(book[name].values)
            assert len(cells) == len(rows[name]) + 1
        book.close()
        assert {k["catalog"]: k["quantity"] for k in rows["bom"]} == {
            "KLM-01": 4,
            "RLY-01": 1,
            "BTN-NO": 1,
            "LED-01": 1,
        }
        assert sorted(k["wire_number"] for k in rows["from_to"]) == [
            "101",
            "102",
            "103",
            "201",
            "202",
            "203",
        ]
        assert any(
            k["wire_number"] == "102" and k["from"] == "S1:14" and k["to"] == "K1:A1"
            for k in rows["from_to"]
        )
        assert audit["errors"] == audit["warnings"] == 0
        assert any(k["tag"] == "K1" and k["child_count"] == 1 for k in rows["cross_reference"])
        await call("register_reference", path=str(floor))
        await call("prepare_floor_model", **pf, reference_path=str(floor), rooms=ROOMS)
        await call(
            "prepare_template",
            **pf,
            overrides={
                "layers": {"POWER_WIRING": {"color": 141}, "LIGHT_WIRING": {"color": 20}},
                "symbol_size": 255,
                "text_height": 134,
                "title_block": {"project": "UEK / Atölye 01"},
            },
        )
        ds = devices()
        await apply(await call("plan_devices", **pf, devices=ds))
        for circuit in sorted({d["circuit"] for d in ds if "circuit" in d}):
            await apply(await call("plan_routes", **pf, circuit_id=circuit))
        check = await call("validate_drawing", **pf)
        manifest = await call("export_package", **pf)
        assert check["ok"] and manifest["validation"]["ok"], check
        assert len(manifest["files"]) == 11
        for f in manifest["files"]:
            src = Path(f["path"])
            out = root / "offline" / src.name
            shutil.copyfile(src, out)
            assert sha(out) == f["sha256"]
            if f["format"] == "png":
                with Image.open(out) as img:
                    img.verify()
                with Image.open(out) as img:
                    assert max(img.convert("RGB").getpixel((0, 0))) < 50
            if f["format"] == "dxf":
                doc = ezdxf.readfile(out)
                assert not doc.audit().has_errors
        info = await call("inspect_drawing", **pf, view="combined")
        assert len(info["devices_in_drawing"]) == len(ds)
        await call("export_quantities", project=pf["project"])
        await call("export_circuit_lengths", **pf, unit_to_m=0.001)
        schedule = await call("lighting_schedule", **pf)
        assert schedule["installed_watts"] == 432 and schedule["total_luminaires"] == 18
        await call("list_floors", project=pf["project"])
        assert original == {k: sha(inputs / k) for k in original}
        for path in (root / "work" / "Atolye").rglob("*.xlsx"):
            shutil.copyfile(path, root / "reports" / path.name)
        summary = dict(
            backend="dxf",
            transport="MCP stdio",
            tools=len(tools),
            calls=len(sequence),
            distinct_tools=sorted(set(sequence)),
            devices=len(ds),
            routes=len({d["circuit"] for d in ds if "circuit" in d}),
            validation=manifest["validation"],
            skipped=manifest["skipped"],
            reports=workbook["counts"],
            audit=audit,
            inputs_sha256=original,
            live_com_verified=False,
            hardware_verified=False,
        )
        record(root / "proof.json", summary)
        print("PASS", workbook["counts"], flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Kullanım: python turkce/deney.py YENI_KLASOR")
    asyncio.run(run(Path(sys.argv[1])))
