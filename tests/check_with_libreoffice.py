"""Recalculate the workbooks in LibreOffice and compare every formula result.

    python tests/check_with_libreoffice.py [path/to/recalc.py]

1. For kit/otcc-assessment.xlsx and the demo workbook: LibreOffice's results must
   match the results stored in the file by build_kit.py.
2. Fill the blank workbook with openpyxl (level 1, every status in turn),
   recalculate, and compare the Dashboard with tools/scoring.py.

Needs LibreOffice (soffice). Uses a recalc script that writes LibreOffice's values
into a copy: by default tests/lo_recalc.py.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl
from openpyxl.utils import column_index_from_string

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_kit  # noqa: E402
from kit_data import STATUS_ORDER, STATUSES, load_rows  # noqa: E402
from scoring import summarize  # noqa: E402

STATUS_COL = column_index_from_string(build_kit.col("status"))


def recalc(path: Path, script: Path) -> None:
    out = subprocess.run([sys.executable, str(script), str(path), "120"], capture_output=True, text=True)
    if out.returncode != 0 or '"error"' in out.stdout:
        raise SystemExit(f"recalc failed for {path}: {out.stdout} {out.stderr}")
    if '"errors_found"' in out.stdout:
        raise SystemExit(f"formula errors in {path}: {out.stdout}")


def values(path: Path) -> dict:
    wb = openpyxl.load_workbook(path, data_only=True)
    out = {}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                out[(ws.title, c.coordinate)] = c.value
    return out


def formula_cells(path: Path) -> list:
    wb = openpyxl.load_workbook(path)
    return [(ws.title, c.coordinate) for ws in wb.worksheets for row in ws.iter_rows() for c in row
            if c.data_type == "f"]


def norm(v):
    if v is None:
        return ""
    if isinstance(v, float):
        return round(v, 9)
    if hasattr(v, "date"):  # datetime from a date-formatted cell
        return v.date().isoformat()
    return v


def compare_cached(src: Path, script: Path, tmp: Path) -> int:
    copy = tmp / src.name
    shutil.copy(src, copy)
    recalc(copy, script)
    before, after = values(src), values(copy)
    cells = formula_cells(src)
    bad = [(k, before.get(k), after.get(k)) for k in cells if norm(before.get(k)) != norm(after.get(k))]
    for b in bad[:20]:
        print("  MISMATCH", b)
    print(f"{src.name}: {len(cells)} formulas, {len(bad)} differ from LibreOffice")
    return len(bad)


def check_filled(script: Path, tmp: Path) -> int:
    rows = load_rows()
    path = tmp / "filled.xlsx"
    wb = openpyxl.load_workbook(ROOT / "kit" / "otcc-assessment.xlsx")
    wb["Start"]["C6"] = 1
    ws = wb["Assessment"]
    answers = {}
    for i, r in enumerate(rows):
        if i % 5 == 4:
            continue  # leave every fifth control unassessed
        key = STATUS_ORDER[i % 4]
        ws.cell(row=i + 2, column=STATUS_COL, value=STATUSES[key]["label"])
        answers[r.id] = key
    wb.save(path)
    recalc(path, script)
    got = openpyxl.load_workbook(path, data_only=True)["Dashboard"]
    want = summarize(rows, 1, answers)[None]
    checks = {
        "D9": want.applicable, "E9": want.implemented, "F9": want.partial, "G9": want.not_implemented,
        "H9": want.na, "I9": want.not_assessed, "J9": want.gaps, "K9": round(want.compliance, 9),
    }
    errors = 0
    for cell, exp in checks.items():
        if norm(got[cell].value) != exp:
            print(f"  Dashboard!{cell}: LibreOffice {got[cell].value!r}, scoring.py {exp!r}")
            errors += 1
    gaps_ws = openpyxl.load_workbook(path, data_only=True)["Gaps"]
    listed = [gaps_ws.cell(row=5 + k, column=2).value for k in range(len(rows))]
    listed = [x for x in listed if x]
    exp_gaps = [r.id for r in rows if answers.get(r.id) in ("partial", "not_implemented")]
    if listed != exp_gaps:
        print(f"  Gaps sheet lists {len(listed)} controls, expected {len(exp_gaps)}")
        errors += 1
    print(f"filled workbook (level 1): {len(checks) + 1 - errors}/{len(checks) + 1} checks match scoring.py")
    return errors


def main() -> None:
    script = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tests" / "lo_recalc.py"
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        bad = 0
        bad += compare_cached(ROOT / "kit" / "otcc-assessment.xlsx", script, tmp)
        bad += compare_cached(ROOT / "examples" / "demo-water-utility.xlsx", script, tmp)
        bad += check_filled(script, tmp)
    if bad:
        raise SystemExit(f"{bad} problems")
    print("OK")


if __name__ == "__main__":
    main()
