"""Printed output must keep a margin on every side: no text touching or cut at the edge.

    python tests/print_check.py

Checks the sample gap reports in examples/ and both workbooks, which it prints to
PDF with LibreOffice (as Excel or LibreOffice would print them, using the page setup
stored in the file). Needs `pdftotext` (poppler-utils) and, for the workbooks, soffice.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
MIN_MARGIN_PT = 14  # about 5 mm
XHTML = "{http://www.w3.org/1999/xhtml}"


def too_close(pdf: Path, min_pt: float = MIN_MARGIN_PT) -> list[str]:
    """Words closer than min_pt to any page edge (negative = cut off)."""
    out = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    root = ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", out))
    bad = []
    for n, page in enumerate(root.iter(XHTML + "page"), start=1):
        w, h = float(page.get("width")), float(page.get("height"))
        for word in page.iter(XHTML + "word"):
            x0, y0, x1, y1 = (float(word.get(k)) for k in ("xMin", "yMin", "xMax", "yMax"))
            gap = min(x0, y0, w - x1, h - y1)
            if gap < min_pt:
                bad.append(f"{pdf.name} page {n}: '{word.text}' {gap:.1f}pt from the edge")
    return bad


def workbook_pdfs(tmp: Path) -> list[Path]:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise SystemExit("soffice not found")
    pdfs = []
    for xlsx in (ROOT / "kit/otcc-assessment.xlsx", ROOT / "examples/demo-water-utility.xlsx"):
        subprocess.run([soffice, f"-env:UserInstallation={(tmp / 'profile').as_uri()}", "--headless",
                        "--convert-to", "pdf", "--outdir", str(tmp), str(xlsx)], capture_output=True, timeout=180)
        pdf = tmp / (xlsx.stem + ".pdf")
        if not pdf.exists():
            raise SystemExit(f"LibreOffice did not print {xlsx.name}")
        pdfs.append(pdf)
    return pdfs


def main() -> None:
    problems = []
    for pdf in sorted((ROOT / "examples").glob("*.pdf")):
        problems += too_close(pdf)
    with tempfile.TemporaryDirectory() as t:
        for pdf in workbook_pdfs(Path(t)):
            problems += too_close(pdf)
    for p in problems[:30]:
        print(p)
    if problems:
        raise SystemExit(f"{len(problems)} words too close to the page edge")
    print("print margins OK")


if __name__ == "__main__":
    sys.exit(main())
