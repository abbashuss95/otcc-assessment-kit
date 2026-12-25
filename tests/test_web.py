"""Run the HTML tool in jsdom (Node) and compare its numbers with tools/scoring.py.

Skipped when Node or jsdom is missing (run `npm ci` first).
"""

import json
import shutil
import subprocess
from pathlib import Path

import openpyxl
import pytest
from openpyxl.utils import column_index_from_string

import build_kit
from kit_data import ROOT, STATUS_ORDER, STATUSES, load_rows
from scoring import summarize

STATUS_COL = column_index_from_string(build_kit.col("status"))

ROWS = load_rows()
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(
    NODE is None or not (ROOT / "node_modules" / "jsdom").exists(), reason="needs node and `npm ci`")


def expected(level, answers):
    s = summarize(ROWS, level, answers)[None]
    return {"applicable": s.applicable, "implemented": s.implemented, "partial": s.partial,
            "not_implemented": s.not_implemented, "na": s.na, "notAssessed": s.not_assessed, "gaps": s.gaps,
            "compliance": None if s.compliance is None else round(s.compliance, 9)}


def filled_with_openpyxl(path: Path):
    """What a user does: open the blank kit, fill it, save (here with openpyxl, no cached values)."""
    wb = openpyxl.load_workbook(ROOT / "kit/otcc-assessment.xlsx")
    wb["Start"]["C4"] = "Test Org"
    wb["Start"]["C6"] = 3
    ws = wb["Assessment"]
    answers = {}
    for i, r in enumerate(ROWS):
        if i % 3 == 2:
            continue
        key = STATUS_ORDER[i % 4]
        ws.cell(row=i + 2, column=STATUS_COL, value=STATUSES[key]["label"])
        answers[r.id] = key
    ws.cell(row=2, column=column_index_from_string(build_kit.col("owner")), value="Asset team")
    wb.save(path)
    return answers


def test_html_tool(tmp_path):
    filled = tmp_path / "filled.xlsx"
    answers = filled_with_openpyxl(filled)
    paths = [ROOT / "examples/demo-water-utility.xlsx", filled]
    if shutil.which("soffice"):  # the same file after a round trip through LibreOffice
        lo = tmp_path / "lo.xlsx"
        shutil.copy(filled, lo)
        subprocess.run(["python3", str(ROOT / "tests/lo_recalc.py"), str(lo), "120"], check=True,
                       capture_output=True)
        paths.append(lo)
    res = subprocess.run([NODE, str(ROOT / "tests/web/run_web.mjs"), str(ROOT / "kit/otcc-assessment.html"),
                          *map(str, paths)], capture_output=True, text=True, check=True, cwd=ROOT)
    out = json.loads(res.stdout)
    assert out["errors"] == []
    ui = out["ui"]
    assert ui["dir"] == "rtl" and ui["dirAfterToggle"] == "ltr"
    assert ui["setupHasLevels"] == 3 and ui["cardsAtLevel3"] == 77
    assert ui["afterClick"]["partial"] == 1 and ui["reportGapRows"] == 1
    assert ui["searchSR51"] > 0
    assert ui["baselineTipAtLevel3"] == 0  # every Level 3 control is baseline, so no tip
    assert ui["csvLines"] == 78 and ui["csvFirstLine"].startswith("\ufeff")
    assert ui["savedOwner"] == "فريق الشبكات"

    demo = {k: v["status"] for k, v in build_kit.demo_answers(ROWS).items()}
    assert out["demoJson"] == expected(2, demo)
    assert out["demoJsonGapRows"] == expected(2, demo)["gaps"]
    assert out["demoBaselineGapRows"] == sum(
        1 for r in ROWS if r.max_level == 3 and demo.get(r.id) in ("partial", "not_implemented"))
    assert out["xlsx"][0]["all"] == expected(2, demo)
    for item in out["xlsx"][1:]:
        assert item["setup"]["level"] == 3 and item["setup"]["organization"] == "Test Org"
        assert item["all"] == expected(3, answers), item["path"]
