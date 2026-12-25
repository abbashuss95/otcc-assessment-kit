import datetime as dt
import re
from pathlib import Path

import openpyxl
import pytest
import yaml

import build_kit
from kit_data import ROOT, STATUS_ORDER, STATUSES, load_rows, subdomains
from scoring import summarize

ROWS = load_rows()


def test_catalog_counts_match_otcc_mapping():
    assert len(ROWS) == 169
    assert len({r.id for r in ROWS}) == 169
    assert [sum(r.applies(lv) for r in ROWS) for lv in (1, 2, 3)] == [169, 139, 77]
    assert len(subdomains(ROWS)) == 23


def test_every_control_has_arabic_text_and_guidance():
    arabic = yaml.safe_load((ROOT / "data" / "arabic.yaml").read_text(encoding="utf-8"))
    assert set(arabic["controls"]) == {r.id for r in ROWS}, "arabic.yaml must cover exactly the catalog"
    for r in ROWS:
        assert re.search(r"[\u0600-\u06FF]", r.title_ar), r.id
        assert r.evidence_en and re.search(r"[\u0600-\u06FF]", r.evidence_ar), r.subdomain_id


def test_scoring_rules():
    rows = ROWS[:4]
    answers = {rows[0].id: "implemented", rows[1].id: "partial", rows[2].id: "na"}
    s = summarize(rows, 1, answers)[None]
    assert (s.applicable, s.assessed, s.not_assessed, s.gaps) == (4, 3, 1, 1)
    assert s.compliance == pytest.approx(1.5 / 3)  # unassessed counts as 0, N/A is left out
    assert summarize(rows, None, answers)[None].applicable == 0


def _values(path, sheet):
    return openpyxl.load_workbook(path, data_only=True)[sheet]


@pytest.mark.parametrize("name", ["kit/otcc-assessment.xlsx", "examples/demo-water-utility.xlsx"])
def test_workbook_structure(name):
    wb = openpyxl.load_workbook(ROOT / name)
    assert wb.sheetnames == ["Start", "Assessment", "Dashboard", "Gaps", "Glossary", "About", "Lists"]
    assert [wb["Lists"].cell(row=2 + i, column=1).value for i in range(4)] == [
        STATUSES[k]["label"] for k in STATUS_ORDER]
    ws = wb["Assessment"]
    assert ws.max_row == 170
    assert [ws.cell(row=2 + i, column=1).value for i in range(169)] == [r.id for r in ROWS]
    # formulas carry stored results, so viewers that don't calculate still show numbers
    cached = openpyxl.load_workbook(ROOT / name, data_only=True)
    assert all(cached["Dashboard"][f"{c}9"].value is not None for c in "DEFGHIJ")
    assert all(cached["Assessment"][f"{build_kit.col('applies')}{r}"].value for r in range(2, 171))


def test_demo_dashboard_matches_scoring():
    answers = {k: v["status"] for k, v in build_kit.demo_answers(ROWS).items()}
    want = summarize(ROWS, 2, answers)[None]
    d = _values(ROOT / "examples/demo-water-utility.xlsx", "Dashboard")
    assert d["D9"].value == want.applicable == 139
    assert (d["E9"].value, d["F9"].value, d["G9"].value, d["H9"].value) == (
        want.implemented, want.partial, want.not_implemented, want.na)
    assert d["K9"].value == pytest.approx(want.compliance)
    g = _values(ROOT / "examples/demo-water-utility.xlsx", "Gaps")
    listed = [g.cell(row=5 + k, column=2).value for k in range(169)]
    gap_ids = [r.id for r in ROWS if answers.get(r.id) in ("partial", "not_implemented")]
    assert [x for x in listed if x] == gap_ids
    baseline = [g.cell(row=5 + k, column=7).value for k in range(len(gap_ids))]
    by_id = {r.id: r for r in ROWS}
    assert baseline == [build_kit.YES if by_id[i].max_level == 3 else None for i in gap_ids]


def test_blank_workbook_asks_for_level():
    a = _values(ROOT / "kit/otcc-assessment.xlsx", "Assessment")
    assert a[f"{build_kit.col('applies')}2"].value == build_kit.CHOOSE
    assert _values(ROOT / "kit/otcc-assessment.xlsx", "Dashboard")["D9"].value == 0


def test_build_is_reproducible(tmp_path: Path):
    blank = {"organization": "", "site": "", "level": None, "assessor": "", "date": None}
    for name in ("a.xlsx", "b.xlsx"):
        build_kit.write_workbook(tmp_path / name, ROWS, blank, {})
    assert (tmp_path / "a.xlsx").read_bytes() == (tmp_path / "b.xlsx").read_bytes()


def test_committed_files_are_up_to_date(tmp_path: Path):
    for p in build_kit.build(tmp_path):
        assert build_kit.same_content(p, ROOT / p.relative_to(tmp_path)), f"rebuild {p.name}"


def test_user_text_is_never_a_formula(tmp_path: Path):
    path = tmp_path / "x.xlsx"
    start = {"organization": "=HYPERLINK(\"http://x\")", "site": "", "level": 1, "assessor": "", "date": None}
    build_kit.write_workbook(path, ROWS, start, {ROWS[0].id: {"status": "implemented", "evidence": "=1+1"}})
    wb = openpyxl.load_workbook(path)
    assert wb["Start"]["C4"].data_type == "s"
    assert wb["Assessment"][f"{build_kit.col('evidence')}2"].data_type == "s"


def test_html_is_self_contained():
    html = (ROOT / "kit/otcc-assessment.html").read_text(encoding="utf-8")
    assert "<script src" not in html and "<link" not in html
    assert not re.search(r"fetch\(|XMLHttpRequest|https?://[^\"'\s]*\.(js|css)", html)
    assert "/*__DATA__*/" not in html and "__VERSION__" not in html


def test_demo_json_round_trip():
    import json
    demo = json.loads((ROOT / "examples/demo-water-utility.json").read_text(encoding="utf-8"))
    assert demo["format"] == "otcc-assessment-kit" and demo["setup"]["level"] == 2
    assert all(a["status"] in STATUSES for a in demo["answers"].values())
    for a in demo["answers"].values():
        if "target" in a:
            dt.date.fromisoformat(a["target"])


def test_readme_example_results_match_demo():
    """The README's demo table must match what the workbook and page compute."""
    from kit_data import domains

    answers = {k: v["status"] for k, v in build_kit.demo_answers(ROWS).items()}
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    by_dom = summarize(ROWS, 2, answers, key=lambda r: r.domain_id)
    rows = {**{did: by_dom[did] for did, _, _ in domains(ROWS)}, "All": summarize(ROWS, 2, answers)[None]}
    for key, s in rows.items():
        cells = [s.applicable, s.implemented, s.partial, s.not_implemented, s.na, s.not_assessed, s.gaps]
        want = " | ".join(str(c) for c in cells) + f" | {round(s.compliance * 100)}% |"
        if key == "All":
            want = " | ".join(f"**{c}**" for c in cells) + f" | **{round(s.compliance * 100)}%** |"
        line = next(ln for ln in readme.splitlines() if ln.startswith(f"| {key} ") or ln.startswith(f"| **{key}**"))
        assert line.endswith(want), (line, want)
    baseline = sum(1 for r in ROWS if r.max_level == 3 and answers.get(r.id) in ("partial", "not_implemented"))
    assert f"{baseline} of the {rows['All'].gaps} gaps are **baseline**" in readme


def test_control_numbers_in_arabic_text_keep_their_order():
    """After Arabic letters, "1-3-1-4" is shown reversed ("4-1-3-1") unless wrapped in
    left-to-right marks (U+200E). Check every Arabic line we ship."""
    files = [*(ROOT / "data").glob("*.yaml"), ROOT / "tools/web/app.js"]
    files += [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md")]
    bad = []
    for path in files:
        for line in path.read_text(encoding="utf-8").splitlines():
            for m in re.finditer(r"(?<![\d-])\d+(?:-\d+)+(?![\d-])", line):
                before = line[: m.start()]
                last_strong = re.findall(r"[A-Za-z\u0600-\u06FF\u200e]", before)
                if last_strong and re.match(r"[\u0600-\u06FF]", last_strong[-1]):
                    bad.append(f"{path.name}: {m.group()} in {line.strip()[:60]}")
    assert not bad, bad


def test_print_css_keeps_margins_and_fits_tables():
    css = (ROOT / "tools/web/style.css").read_text(encoding="utf-8")
    page = re.search(r"@page\s*\{([^}]*)\}", css)
    assert page and re.search(r"margin:\s*\d+mm", page.group(1)), "printing needs page margins"
    assert ".tablewrap { overflow: visible !important; }" in css, "tables must not be clipped when printed"


@pytest.mark.skipif(not __import__("shutil").which("pdftotext"), reason="needs pdftotext")
def test_sample_reports_keep_a_margin():
    import print_check

    bad = [b for pdf in sorted((ROOT / "examples").glob("*.pdf")) for b in print_check.too_close(pdf)]
    assert not bad, bad[:5]
