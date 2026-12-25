"""Build the ready-to-use files in kit/ and examples/ from data/.

    python tools/build_kit.py

Users of the kit never need this: the built files are committed. CI rebuilds them
and fails if the committed copies are out of date.

Every formula is written together with its result (computed here with the same
rules as tools/scoring.py), so the workbook shows correct numbers even in viewers
that do not calculate. Excel, LibreOffice and Google Sheets recalculate as you
type.
"""

from __future__ import annotations

import datetime as dt
import json
import random
import sys
import tempfile
import zipfile
from pathlib import Path

import xlsxwriter
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from kit_data import (  # noqa: E402
    DATA,
    MAPPING_COLUMNS,
    ROOT,
    STATUS_ORDER,
    STATUSES,
    Row,
    domains,
    load_rows,
    subdomains,
)
from scoring import is_gap, summarize  # noqa: E402

VERSION = "0.2.0"
FIXED_DATE = dt.datetime(2026, 12, 25)  # file metadata date, fixed for reproducible builds
YES, NO, CHOOSE = "Yes - نعم", "No - لا", "Choose level - اختر المستوى"
GAP_LABEL = "Gap - فجوة"
FONT = "Arial"

# ---------------------------------------------------------------- Assessment columns
# (key, header, width). Order defines the column letters.
COLS = [
    ("id", "ID / الرقم", 10),
    ("title_en", "Control (summary, unofficial)", 46),
    ("title_ar", "الضابط (ملخص غير رسمي)", 46),
    ("applies", "Applies to you? / ينطبق عليك؟", 14),
    ("status", "Status / الحالة  ▼", 30),
    ("evidence", "Evidence or reference / الدليل أو المرجع", 34),
    ("owner", "Owner / المسؤول", 18),
    ("target", "Target date / التاريخ المستهدف", 14),
    ("notes", "Notes / ملاحظات", 28),
    ("ex_en", "Example evidence", 44),
    ("ex_ar", "أمثلة على الأدلة", 44),
    ("kind", "Type / النوع", 14),
    ("domain", "Domain / المجال", 22),
    ("sub_en", "Subdomain", 30),
    ("sub_ar", "المجال الفرعي", 30),
    ("maxlvl", "Required for levels 1 to / مطلوب حتى المستوى", 14),
    ("score", "Score / النتيجة", 9),
    ("gap", "Gap? / فجوة؟", 12),
    ("gapno", "Gap # / رقم الفجوة", 9),
] + [(k, hdr, 22) for k, _, _, hdr in MAPPING_COLUMNS] + [
    ("dom_key", "domain key", 6),
    ("sub_key", "subdomain key", 8),
]
INPUT_COLS = {"status", "evidence", "owner", "target", "notes"}
FORMULA_COLS = {"applies", "score", "gap", "gapno"}


def col(key: str) -> str:
    idx = [c[0] for c in COLS].index(key)
    return xlsxwriter.utility.xl_col_to_name(idx)


LEVEL_CELL = "Start!$C$6"


def date_serial(d: dt.date) -> int:
    return (d - dt.date(1899, 12, 30)).days


def load_glossary():
    with (DATA / "glossary.yaml").open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)["terms"]


# ---------------------------------------------------------------- workbook
class Formats:
    def __init__(self, wb: xlsxwriter.Workbook):
        base = {"font_name": FONT, "font_size": 10, "valign": "top"}

        def f(**kw):
            return wb.add_format({**base, **kw})

        self.title = f(bold=True, font_size=16, font_color="#006C35")
        self.subtitle = f(italic=True, font_color="#555555", text_wrap=True)
        self.h2 = f(bold=True, font_size=12, font_color="#006C35")
        self.header = f(bold=True, bg_color="#006C35", font_color="#FFFFFF", text_wrap=True, border=1,
                        valign="vcenter")
        self.text = f(text_wrap=True, border=1, border_color="#D0D0D0")
        self.text_ar = f(text_wrap=True, border=1, border_color="#D0D0D0", reading_order=2, align="right")
        self.plain = f(text_wrap=True)
        self.plain_ar = f(text_wrap=True, reading_order=2, align="right")
        self.bold = f(bold=True, text_wrap=True)
        self.bold_ar = f(bold=True, text_wrap=True, reading_order=2, align="right")
        self.calc = f(bg_color="#F2F2F2", border=1, border_color="#D0D0D0", text_wrap=True)
        self.calc_center = f(bg_color="#F2F2F2", border=1, border_color="#D0D0D0", align="center")
        self.input = f(bg_color="#FFF2CC", border=1, border_color="#BF9000", text_wrap=True)
        self.input_date = f(bg_color="#FFF2CC", border=1, border_color="#BF9000", num_format="yyyy-mm-dd")
        self.input_big = f(bg_color="#FFF2CC", border=1, border_color="#BF9000", bold=True, font_size=14,
                           align="center", valign="vcenter")
        self.center = f(align="center", border=1, border_color="#D0D0D0")
        self.num = f(align="center", border=1, border_color="#D0D0D0", num_format="0")
        self.pct = f(align="center", border=1, border_color="#D0D0D0", num_format="0%")
        self.pct_big = f(align="center", border=1, bold=True, font_size=14, num_format="0%")
        self.date = f(border=1, border_color="#D0D0D0", num_format="yyyy-mm-dd")
        self.green = wb.add_format({"bg_color": "#C6EFCE", "font_color": "#006100"})
        self.amber = wb.add_format({"bg_color": "#FFEB9C", "font_color": "#9C5700"})
        self.red = wb.add_format({"bg_color": "#FFC7CE", "font_color": "#9C0006"})
        self.grey = wb.add_format({"bg_color": "#EDEDED", "font_color": "#7F7F7F"})
        self.greyfont = wb.add_format({"font_color": "#A6A6A6"})


def write_workbook(path: Path, rows: list[Row], start: dict, answers: dict[str, dict]):
    """start: organization, site, level (int or None), assessor, date (date or None).
    answers: id -> {status, evidence, owner, target (date), notes}."""
    wb = xlsxwriter.Workbook(str(path))
    wb.set_properties({
        "title": "OTCC Self-Assessment Kit",
        "subject": "Unofficial self-assessment workbook for NCA OTCC-1:2022",
        "author": "otcc-assessment-kit",
        "comments": f"otcc-assessment-kit {VERSION}. Unofficial; not affiliated with the NCA.",
        "created": FIXED_DATE,
    })
    wb.set_calc_mode("auto")
    F = Formats(wb)
    level = start.get("level")
    status_of = {k: v["status"] for k, v in answers.items() if v.get("status")}

    ws_start = wb.add_worksheet("Start")
    ws_a = wb.add_worksheet("Assessment")
    ws_d = wb.add_worksheet("Dashboard")
    ws_g = wb.add_worksheet("Gaps")
    ws_gl = wb.add_worksheet("Glossary")
    ws_ab = wb.add_worksheet("About")
    ws_l = wb.add_worksheet("Lists")
    ws_start.activate()

    # ---- Lists (hidden)
    ws_l.write("A1", "Status / الحالة", F.bold)
    for i, key in enumerate(STATUS_ORDER):
        ws_l.write(1 + i, 0, STATUSES[key]["label"])
    ws_l.write("B1", "Level", F.bold)
    for i in range(3):
        ws_l.write_number(1 + i, 1, i + 1)
    ws_l.hide()
    st_ref = {key: f"Lists!$A${2 + i}" for i, key in enumerate(STATUS_ORDER)}

    # ---- Start
    ws_start.hide_gridlines(2)
    ws_start.set_column("A:A", 2)
    ws_start.set_column("B:B", 36)
    ws_start.set_column("C:C", 42)
    ws_start.set_column("D:D", 62)
    ws_start.write("B1", "OTCC Self-Assessment Kit", F.title)
    ws_start.write("D1", "أداة التقييم الذاتي لضوابط OTCC", F.title)
    ws_start.merge_range("B2:D2",
                         "Unofficial tool for NCA OTCC-1:2022. Control texts are short summaries; the official "
                         "Arabic OTCC document is binding. | أداة غير رسمية. عناوين الضوابط ملخصات، "
                         "والنص الرسمي المعتمد هو وثيقة الهيئة باللغة العربية.", F.subtitle)
    ws_start.set_row(1, 30)
    ws_start.write("B3", "Fill in the yellow cells / عبّئ الخانات الصفراء", F.h2)
    fields = [
        ("Organization / الجهة", "organization"),
        ("Site or facility / المنشأة أو الموقع", "site"),
        ("Facility level (1, 2 or 3) ▼ / مستوى المنشأة", "level"),
        ("Assessor / المقيّم", "assessor"),
        ("Assessment date / تاريخ التقييم", "date"),
    ]
    for i, (label, key) in enumerate(fields):
        r = 3 + i  # rows 4..8
        ws_start.write(r, 1, label, F.bold)
        val = start.get(key)
        if key == "level":
            if val is None:
                ws_start.write_blank(r, 2, None, F.input_big)
            else:
                ws_start.write_number(r, 2, val, F.input_big)
            ws_start.data_validation(r, 2, r, 2, {
                "validate": "list", "source": "=Lists!$B$2:$B$4",
                "input_title": "Facility level / مستوى المنشأة",
                "input_message": "1 = most critical (most controls). 1 = الأعلى حساسية (أكثر ضوابط)",
                "error_title": "1, 2 or 3", "error_message": "Choose 1, 2 or 3 / اختر 1 أو 2 أو 3",
            })
        elif key == "date":
            if val is None:
                ws_start.write_blank(r, 2, None, F.input_date)
            else:
                ws_start.write_datetime(r, 2, dt.datetime.combine(val, dt.time()), F.input_date)
        else:
            if val:
                ws_start.write_string(r, 2, val, F.input)
            else:
                ws_start.write_blank(r, 2, None, F.input)
    ws_start.write("D6", "Don't know your level? Control 1-3-1-4 asks you to assign one. "
                         "Until then, choose 1 to see every control. | لا تعرف المستوى؟ اختر 1 لترى كل الضوابط.",
                   F.plain)
    ws_start.set_row(5, 42)

    steps_en = [
        "1. Choose your facility level above (C6).",
        "2. Open the Assessment sheet. Grey rows don't apply to your level; you can skip them.",
        "3. For each control, pick a Status from the drop-down (yellow column) and note your evidence.",
        "4. 'Example evidence' shows what an assessor usually asks to see.",
        "5. Dashboard shows your compliance % by domain. Gaps lists what to fix, with owners and dates.",
        "6. Optional: open kit/otcc-assessment.html and import this file to get a printable gap report "
        "in Arabic or English.",
    ]
    steps_ar = [
        "١. اختر مستوى المنشأة في الخانة C6.",
        "٢. افتح ورقة Assessment. الصفوف الرمادية لا تنطبق على مستواك ويمكنك تجاوزها.",
        "٣. لكل ضابط اختر الحالة من القائمة (العمود الأصفر) واكتب الدليل.",
        "٤. عمود «أمثلة على الأدلة» يوضح ما يطلبه المدقق عادةً.",
        "٥. ورقة Dashboard تعرض نسبة الالتزام لكل مجال، وورقة Gaps تعرض الفجوات مع المسؤول والتاريخ.",
        "٦. اختياري: افتح ملف otcc-assessment.html واستورد هذا الملف لتحصل على تقرير فجوات للطباعة.",
    ]
    ws_start.write("B10", "How to use", F.h2)
    ws_start.write("D10", "طريقة الاستخدام", F.h2)
    for i, (en, ar) in enumerate(zip(steps_en, steps_ar, strict=True)):
        ws_start.merge_range(10 + i, 1, 10 + i, 2, en, F.plain)
        ws_start.write(10 + i, 3, ar, F.plain_ar)
        ws_start.set_row(10 + i, 30)
    r = 17
    ws_start.write(r, 1, "Status meanings / معنى الحالات", F.h2)
    meanings = [
        ("implemented", "In place, approved and you can show evidence.", "مطبق ومعتمد ولديك دليل."),
        ("partial", "Started, or covers only part of the scope or sites.", "بدأ تطبيقه أو يغطي جزءاً فقط."),
        ("not_implemented", "Not in place yet.", "غير موجود بعد."),
        ("na", "Truly not relevant (e.g. no wireless at all). Write why in Notes.",
         "لا علاقة له فعلاً (مثلاً لا توجد شبكة لاسلكية). اكتب السبب في الملاحظات."),
    ]
    fmt_for = {"implemented": F.green, "partial": F.amber, "not_implemented": F.red, "na": F.grey}
    for i, (key, en, ar) in enumerate(meanings):
        rr = r + 1 + i
        ws_start.write(rr, 1, STATUSES[key]["label"], wb.add_format(
            {"font_name": FONT, "font_size": 10, "bold": True, **_fmt_colors(key)}))
        ws_start.write(rr, 2, en, F.plain)
        ws_start.write(rr, 3, ar, F.plain_ar)
    rr = r + 6
    ws_start.write(rr, 1, "Colours / الألوان", F.h2)
    ws_start.write(rr + 1, 1, "Yellow = you fill in / أصفر = تعبئة", F.input)
    ws_start.write(rr + 2, 1, "Grey = calculated, don't type / رمادي = محسوب", F.calc)
    ws_start.merge_range(rr + 3, 1, rr + 3, 3, "Leave a status empty if you haven't checked yet. It counts as 0% "
                         "until you do. | اترك الحالة فارغة إذا لم تقيّم بعد، وتُحسب صفراً.", F.plain)
    ws_start.set_row(rr + 3, 30)
    del fmt_for

    # ---- Assessment
    n = len(rows)
    first, last = 2, n + 1  # Excel rows
    rng = {k: f"Assessment!${col(k)}${first}:${col(k)}${last}" for k, _, _ in COLS}
    ws_a.freeze_panes(1, 1)
    ws_a.set_row(0, 60)
    for ci, (key, header, width) in enumerate(COLS):
        ws_a.write(0, ci, header, F.header)
        ws_a.set_column(ci, ci, width, None, {"hidden": key in ("dom_key", "sub_key")})
    ws_a.autofilter(0, 0, last - 1, len(COLS) - 1)

    gap_counter = 0
    gap_rows: list[tuple[int, Row]] = []
    for i, r in enumerate(rows):
        x = i + 1  # zero-based row
        er = x + 1  # Excel row number
        a = answers.get(r.id, {})
        st = a.get("status")
        applies_v = CHOOSE if level is None else (YES if r.applies(level) else NO)
        score_v = ""
        if r.applies(level) and st and STATUSES[st]["score"] is not None:
            score_v = STATUSES[st]["score"]
        gap_v = GAP_LABEL if is_gap(r, level, st) else ""
        gapno_v = ""
        if gap_v:
            gap_counter += 1
            gapno_v = gap_counter
            gap_rows.append((gap_counter, r))
        kind = ("Main control - رئيسي" if r.kind == "main" else "Subcontrol - فرعي")
        values = {
            "id": r.id, "kind": kind, "domain": f"{r.domain_id} {r.domain_en} | {r.domain_ar}",
            "sub_en": f"{r.subdomain_id} {r.subdomain_en}", "sub_ar": f"{r.subdomain_id} {r.subdomain_ar}",
            "title_en": r.title_en + (" (rate with its subcontrols)" if r.has_subcontrols else ""),
            "title_ar": r.title_ar + (" (قيّمه مع ضوابطه الفرعية)" if r.has_subcontrols else ""),
            "ex_en": r.evidence_en, "ex_ar": r.evidence_ar,
            "dom_key": f"D{r.domain_id}", "sub_key": f"S{r.subdomain_id}",
        }
        for k, *_ in MAPPING_COLUMNS:
            values[k] = ", ".join(r.mappings[k])
        for ci, (key, _, _) in enumerate(COLS):
            if key == "maxlvl":
                ws_a.write_number(x, ci, r.max_level, F.num)
            elif key == "applies":
                lv = LEVEL_CELL
                ws_a.write_formula(x, ci, f'=IF({lv}="","{CHOOSE}",IF({lv}<={col("maxlvl")}{er},"{YES}","{NO}"))',
                                   F.calc_center, applies_v)
            elif key == "status":
                if st:
                    ws_a.write_string(x, ci, STATUSES[st]["label"], F.input)
                else:
                    ws_a.write_blank(x, ci, None, F.input)
            elif key == "target":
                if a.get("target"):
                    ws_a.write_number(x, ci, date_serial(a["target"]), F.input_date)
                else:
                    ws_a.write_blank(x, ci, None, F.input_date)
            elif key in ("evidence", "owner", "notes"):
                if a.get(key):
                    ws_a.write_string(x, ci, a[key], F.input)
                else:
                    ws_a.write_blank(x, ci, None, F.input)
            elif key == "score":
                ap, J = f"{col('applies')}{er}", f"{col('status')}{er}"
                ws_a.write_formula(
                    x, ci,
                    f'=IF({ap}<>"{YES}","",IF({J}={st_ref["implemented"]},1,IF({J}={st_ref["partial"]},0.5,'
                    f'IF({J}={st_ref["not_implemented"]},0,""))))', F.calc_center, score_v)
            elif key == "gap":
                ap, J = f"{col('applies')}{er}", f"{col('status')}{er}"
                ws_a.write_formula(
                    x, ci, f'=IF(AND({ap}="{YES}",OR({J}={st_ref["partial"]},{J}={st_ref["not_implemented"]})),'
                           f'"{GAP_LABEL}","")', F.calc_center, gap_v)
            elif key == "gapno":
                g = col("gap")
                ws_a.write_formula(x, ci, f'=IF({g}{er}="","",COUNTIF(${g}${first}:{g}{er},"{GAP_LABEL}"))',
                                   F.calc_center, gapno_v)
            elif key in ("title_ar", "sub_ar", "ex_ar"):
                ws_a.write_string(x, ci, values[key], F.text_ar)
            else:
                ws_a.write_string(x, ci, values[key], F.text)
    sci = [c[0] for c in COLS].index("status")
    ws_a.data_validation(first - 1, sci, last - 1, sci, {
        "validate": "list", "source": "=Lists!$A$2:$A$5",
        "input_title": "Status / الحالة",
        "input_message": "Pick one. Leave empty if not assessed yet.",
        "error_type": "warning",
        "error_message": "Please pick from the list / اختر من القائمة",
    })
    tci = [c[0] for c in COLS].index("target")
    ws_a.data_validation(first - 1, tci, last - 1, tci, {
        "validate": "date", "criteria": ">", "value": dt.date(2000, 1, 1), "error_type": "warning",
        "error_message": "Use a date like 2027-03-31 / اكتب تاريخاً"})
    sc = col("status")
    full = f"A{first}:{col(COLS[-1][0])}{last}"
    ws_a.conditional_format(full, {"type": "formula", "criteria": f'=${col("applies")}{first}="{NO}"',
                                   "format": F.greyfont})
    for key, fmt in (("implemented", F.green), ("partial", F.amber), ("not_implemented", F.red), ("na", F.grey)):
        ws_a.conditional_format(f"{sc}{first}:{sc}{last}", {
            "type": "formula", "criteria": f"=${sc}{first}={st_ref[key]}", "format": fmt})

    # ---- Dashboard
    ws_d.hide_gridlines(2)
    ws_d.set_column("A:A", 8)
    ws_d.set_column("B:B", 46)
    ws_d.set_column("C:C", 40)
    ws_d.set_column("D:L", 12)
    ws_d.write("A1", "Dashboard  |  لوحة النتائج", F.title)
    ws_d.write("B3", "Organization / الجهة", F.bold)
    ws_d.write_formula("C3", '=IF(Start!$C$4="","",Start!$C$4)', F.plain, start.get("organization") or "")
    ws_d.write("B4", "Facility level / المستوى", F.bold)
    ws_d.write_formula("C4", f'=IF({LEVEL_CELL}="","{CHOOSE}",{LEVEL_CELL})', F.plain,
                       CHOOSE if level is None else level)
    ws_d.write("B5", "Date / التاريخ", F.bold)
    if start.get("date"):
        ws_d.write_formula("C5", '=IF(Start!$C$8="","",Start!$C$8)', F.date, date_serial(start["date"]))
    else:
        ws_d.write_formula("C5", '=IF(Start!$C$8="","",Start!$C$8)', F.date, "")
    heads = ["ID", "Name", "الاسم", "Applies\nينطبق", "Implemented\nمطبق", "Partial\nجزئي",
             "Not impl.\nغير مطبق", "N/A\nلا ينطبق", "Not assessed\nلم يُقيّم", "Gaps\nفجوات",
             "Compliance\nالالتزام", "Progress\nالإنجاز"]

    def summary_row(ws, x, ident, name_en, name_ar, crit, summ):
        er = x + 1
        ws.write_string(x, 0, ident, F.center)
        ws.write_string(x, 1, name_en, F.text)
        ws.write_string(x, 2, name_ar, F.text_ar)
        base = f'{rng["applies"]},"{YES}"'
        if crit:
            base = f"{crit},{base}"
        ws.write_formula(x, 3, f"=COUNTIFS({base})", F.num, summ.applicable)
        for j, key in enumerate(STATUS_ORDER):
            ws.write_formula(x, 4 + j, f'=COUNTIFS({base},{rng["status"]},{st_ref[key]})', F.num,
                             getattr(summ, key))
        ws.write_formula(x, 8, f"=D{er}-SUM(E{er}:H{er})", F.num, summ.not_assessed)
        ws.write_formula(x, 9, f"=F{er}+G{er}", F.num, summ.gaps)
        comp = summ.compliance
        ws.write_formula(x, 10, f'=IF(D{er}-H{er}>0,(E{er}+0.5*F{er})/(D{er}-H{er}),"")', F.pct,
                         "" if comp is None else comp)
        prog = summ.progress
        ws.write_formula(x, 11, f'=IF(D{er}>0,(D{er}-I{er})/D{er},"")', F.pct, "" if prog is None else prog)

    overall = summarize(rows, level, status_of)[None]
    by_dom = summarize(rows, level, status_of, key=lambda r: r.domain_id)
    by_sub = summarize(rows, level, status_of, key=lambda r: r.subdomain_id)

    ws_d.write("A7", "Overall / الإجمالي", F.h2)
    ws_d.set_row(7, 30)
    for j, h in enumerate(heads):
        ws_d.write(7, j, h, F.header)
    summary_row(ws_d, 8, "All", "All controls", "جميع الضوابط", None, overall)

    ws_d.write("A11", "By domain / حسب المجال", F.h2)
    ws_d.set_row(11, 30)
    for j, h in enumerate(heads):
        ws_d.write(11, j, h, F.header)
    dom_list = domains(rows)
    for i, (did, en, ar) in enumerate(dom_list):
        summary_row(ws_d, 12 + i, did, en, ar, f'{rng["dom_key"]},"D{did}"', by_dom[did])
    dom_first, dom_last = 13, 12 + len(dom_list)

    sub_start = 13 + len(dom_list) + 2  # zero-based row of section title
    ws_d.write(sub_start, 0, "By subdomain / حسب المجال الفرعي", F.h2)
    ws_d.set_row(sub_start + 1, 30)
    for j, h in enumerate(heads):
        ws_d.write(sub_start + 1, j, h, F.header)
    for i, (sid, _did, en, ar) in enumerate(subdomains(rows)):
        summary_row(ws_d, sub_start + 2 + i, sid, en, ar, f'{rng["sub_key"]},"S{sid}"', by_sub[sid])
    sub_first = sub_start + 3
    sub_last = sub_start + 2 + len(subdomains(rows))
    for a1 in ("K9:K9", f"K{dom_first}:K{dom_last}", f"K{sub_first}:K{sub_last}"):
        ws_d.conditional_format(a1, {"type": "data_bar", "bar_color": "#63BE7B", "bar_solid": True,
                                     "min_type": "num", "min_value": 0, "max_type": "num", "max_value": 1})
    chart = wb.add_chart({"type": "bar"})
    chart.add_series({
        "name": "Compliance / الالتزام",
        "categories": f"=Dashboard!$B${dom_first}:$B${dom_last}",
        "values": f"=Dashboard!$K${dom_first}:$K${dom_last}",
        "fill": {"color": "#006C35"},
        "data_labels": {"value": True, "num_format": "0%"},
    })
    chart.set_title({"name": "Compliance by domain / الالتزام حسب المجال", "overlay": False,
                     "name_font": {"size": 11}})
    chart.set_x_axis({"min": 0, "max": 1, "num_format": "0%", "major_gridlines": {"visible": True}})
    chart.set_y_axis({"reverse": True})
    chart.set_legend({"none": True})
    chart.set_size({"width": 620, "height": 260})
    ws_d.insert_chart("N8", chart)  # beside the tables: visible on screen, outside the printed area
    ws_d.write(sub_last + 1, 0, "Compliance = (Implemented + 0.5 × Partial) ÷ (Applies − N/A). Not assessed "
                                "counts as 0. | الالتزام = (مطبق + نصف الجزئي) ÷ (ينطبق − لا ينطبق).", F.plain)
    ws_d.protect("", {"autofilter": True, "format_columns": True, "format_rows": True})

    # ---- Gaps
    ws_g.hide_gridlines(2)
    ws_g.write("A1", "Gaps to fix  |  الفجوات المطلوب معالجتها", F.title)
    ws_g.merge_range("A2:K2", "Filled in automatically from the Assessment sheet. Set Owner and Target date there. | "
                     "تُعبّأ تلقائياً من ورقة Assessment، وحدّد المسؤول والتاريخ هناك.", F.subtitle)
    gcols = [("#", 5, None), ("ID / الرقم", 10, "id"), ("Control", 50, "title_en"), ("الضابط", 50, "title_ar"),
             ("Status / الحالة", 26, "status"), ("Required to level / حتى المستوى", 12, "maxlvl"),
             ("Baseline: every level? / أساسي لكل المستويات؟", 14, "baseline"),
             ("Owner / المسؤول", 18, "owner"), ("Target date / التاريخ", 13, "target"),
             ("Evidence so far / الدليل الحالي", 30, "evidence"), ("Example evidence", 40, "ex_en"),
             ("أمثلة على الأدلة", 40, "ex_ar")]
    ws_g.set_row(1, 30)
    ws_g.set_row(2, 30)
    ws_g.set_row(3, 48)
    for j, (h, w, _) in enumerate(gcols):
        ws_g.write(3, j, h, F.header)
        ws_g.set_column(j, j, w)
    gn = rng["gapno"]
    by_no = dict(gap_rows)
    for k in range(1, n + 1):
        x = 3 + k
        er = x + 1
        gr = by_no.get(k)
        ws_g.write_formula(x, 0, f"=IF({k}<=MAX({gn}),{k},\"\")", F.center, k if gr else "")
        for j, (_, _, key) in enumerate(gcols[1:], start=1):
            if key == "baseline":
                mcol = xlsxwriter.utility.xl_col_to_name([g[2] for g in gcols].index("maxlvl"))
                ws_g.write_formula(x, j, f'=IF($A{er}="","",IF({mcol}{er}=3,"{YES}",""))', F.center,
                                   YES if gr and gr.max_level == 3 else "")
                continue
            src = rng[key]
            idx = f"INDEX({src},MATCH($A{er},{gn},0))"
            fmt = F.date if key == "target" else (F.text_ar if key in ("title_ar", "ex_ar") else F.text)
            if key in ("owner", "target", "evidence", "status"):
                formula = f'=IF($A{er}="","",IF({idx}="","",{idx}))'
            else:
                formula = f'=IF($A{er}="","",{idx})'
            cached = ""
            if gr:
                a = answers.get(gr.id, {})
                cached = {
                    "id": gr.id,
                    "title_en": gr.title_en + (" (rate with its subcontrols)" if gr.has_subcontrols else ""),
                    "title_ar": gr.title_ar + (" (قيّمه مع ضوابطه الفرعية)" if gr.has_subcontrols else ""),
                    "status": STATUSES[a["status"]]["label"],
                    "maxlvl": gr.max_level,
                    "owner": a.get("owner") or "",
                    "target": date_serial(a["target"]) if a.get("target") else "",
                    "evidence": a.get("evidence") or "",
                    "ex_en": gr.evidence_en, "ex_ar": gr.evidence_ar,
                }[key]
            ws_g.write_formula(x, j, formula, fmt, cached)
    ws_g.autofilter(3, 0, 3 + n, len(gcols) - 1)
    ws_g.merge_range("A3:K3", "Tip: filter 'Baseline' = Yes to see the gaps required at every facility level first. | "
                     "نصيحة: صفِّ عمود «أساسي» على «نعم» لترى الفجوات المطلوبة لكل المستويات أولاً.", F.plain)
    ws_g.freeze_panes(4, 2)
    ws_g.protect("", {"autofilter": True, "format_columns": True, "format_rows": True, "sort": True})

    # ---- Glossary
    ws_gl.set_column("A:A", 28)
    ws_gl.set_column("B:C", 70)
    ws_gl.write("A1", "Glossary  |  المصطلحات", F.title)
    for j, h in enumerate(["Term / المصطلح", "Meaning", "المعنى"]):
        ws_gl.write(2, j, h, F.header)
    for i, t in enumerate(load_glossary()):
        ws_gl.write(3 + i, 0, t["term"], F.text)
        ws_gl.write(3 + i, 1, t["en"], F.text)
        ws_gl.write(3 + i, 2, t["ar"], F.text_ar)

    # ---- About
    ws_ab.set_column("A:A", 110)
    about = [
        ("OTCC Self-Assessment Kit " + VERSION, F.title),
        ("Unofficial. Not affiliated with or endorsed by the National Cybersecurity Authority (NCA).", F.bold),
        ("Control titles are short summaries written for this kit, in English and Arabic. They are not the "
         "official control text. The official Arabic OTCC-1:2022 document is binding: "
         "https://nca.gov.sa/en/regulatory-documents/controls-list/otcc/", F.plain),
        ("Facility levels and mappings come from the otcc-mapping project. 'NCA annex' columns transcribe the "
         "NCA OTCC Methodology and Mapping Annex; 'inferred' columns are the project's own analysis.", F.plain),
        ("A self-assessment helps you prepare. It is not an audit result and not proof of compliance.", F.plain),
        ("Code: MIT. Kit text and data: CC BY 4.0 (see LICENSE and LICENSE-DATA).", F.plain),
        ("أداة غير رسمية وغير مرتبطة بالهيئة الوطنية للأمن السيبراني. التقييم الذاتي يساعدك على الاستعداد، "
         "ولا يُعد نتيجة تدقيق أو إثباتاً للالتزام.", F.plain_ar),
    ]
    for i, (text, fmt) in enumerate(about):
        ws_ab.write(i, 0, text, fmt)
        ws_ab.set_row(i, 30 if i > 0 else 21)  # heights in whole pixels (x0.75pt) build the same on every Python

    # ---- Printing: A4, margins on every side, one page wide, page numbers
    last_input = col("notes")  # status, evidence, owner, date, notes: the columns an auditor reads
    print_setup = [
        (ws_start, True, "A1:D30", None),  # one page
        (ws_a, True, f"A1:{last_input}{last}", 0),
        (ws_d, True, f"A1:L{sub_last + 1}", None),  # the tables and the formula note; the chart is for the screen
        (ws_g, True, f"A1:{xlsxwriter.utility.xl_col_to_name([g[2] for g in gcols].index('evidence'))}{3 + n + 1}", 3),
        (ws_gl, True, None, 2),
        (ws_ab, True, "A1:A7", None),
    ]
    for ws, landscape, area, header_row in print_setup:
        ws.set_paper(9)  # A4
        if landscape:
            ws.set_landscape()
        ws.set_margins(left=0.5, right=0.5, top=0.6, bottom=0.6)
        ws.fit_to_pages(1, 1 if ws is ws_start else 0)
        ws.set_footer("&C&P / &N")
        if area:
            ws.print_area(area)
        if header_row is not None:
            ws.repeat_rows(header_row)

    wb.close()


def _fmt_colors(key: str) -> dict:
    return {
        "implemented": {"bg_color": "#C6EFCE", "font_color": "#006100"},
        "partial": {"bg_color": "#FFEB9C", "font_color": "#9C5700"},
        "not_implemented": {"bg_color": "#FFC7CE", "font_color": "#9C0006"},
        "na": {"bg_color": "#EDEDED", "font_color": "#7F7F7F"},
    }[key]


# ---------------------------------------------------------------- demo data
DEMO_START = {
    "organization": "Demo Water Utility (fictional)",
    "site": "Plant A - pumping station",
    "level": 2,
    "assessor": "Demo assessor",
    "date": dt.date(2026, 12, 20),
}
_WEIGHTS = {  # implemented, partial, not implemented, n/a
    "1": (55, 30, 12, 3),
    "2": (35, 33, 28, 4),
    "3": (30, 40, 30, 0),
    "4": (25, 35, 40, 0),
}
_OWNERS = ["OT Security Lead", "Control Systems Engineer", "IT/OT Network Team", "HSE Manager", "Procurement"]


def demo_answers(rows: list[Row]) -> dict[str, dict]:
    rnd = random.Random(62443)
    out: dict[str, dict] = {}
    for r in rows:
        if not r.applies(DEMO_START["level"]):
            continue
        if rnd.random() < 0.04:
            continue  # a few left "not assessed" on purpose
        st = rnd.choices(["implemented", "partial", "not_implemented", "na"], weights=_WEIGHTS[r.domain_id])[0]
        a = {"status": st}
        if st == "implemented":
            a["evidence"] = f"DOC-{r.subdomain_id}-{rnd.randint(1, 9):02d} (demo reference)"
        elif st == "partial":
            a["evidence"] = "Draft only / covers Plant A only (demo)"
            a["owner"] = rnd.choice(_OWNERS)
            a["target"] = rnd.choice([dt.date(2027, 3, 31), dt.date(2027, 6, 30)])
        elif st == "not_implemented":
            a["owner"] = rnd.choice(_OWNERS)
            a["target"] = rnd.choice([dt.date(2027, 6, 30), dt.date(2027, 9, 30), dt.date(2027, 12, 31)])
        else:
            a["notes"] = "No such equipment at this site (demo)"
        out[r.id] = a
    return out


# ---------------------------------------------------------------- HTML tool
def web_data(rows: list[Row]) -> dict:
    return {
        "version": VERSION,
        "statuses": {k: {kk: vv for kk, vv in v.items()} for k, v in STATUSES.items()},
        "statusOrder": STATUS_ORDER,
        "domains": [{"id": d, "en": en, "ar": ar} for d, en, ar in domains(rows)],
        "subdomains": [{"id": s, "domain": d, "en": en, "ar": ar,
                        "evidence_en": next(r.evidence_en for r in rows if r.subdomain_id == s),
                        "evidence_ar": next(r.evidence_ar for r in rows if r.subdomain_id == s)}
                       for s, d, en, ar in subdomains(rows)],
        "controls": [{"id": r.id, "kind": r.kind, "sub": r.subdomain_id, "en": r.title_en, "ar": r.title_ar,
                      "max": r.max_level, "parent": r.has_subcontrols,
                      "map": {k: v for k, v in r.mappings.items() if v}} for r in rows],
        "mappingLabels": {k: hdr for k, _, _, hdr in MAPPING_COLUMNS},
        "glossary": load_glossary(),
    }


def demo_json(answers: dict[str, dict]) -> dict:
    return {
        "format": "otcc-assessment-kit",
        "version": 1,
        "setup": {**{k: v for k, v in DEMO_START.items() if k != "date"},
                  "date": DEMO_START["date"].isoformat()},
        "answers": {cid: {k: (v.isoformat() if isinstance(v, dt.date) else v) for k, v in a.items()}
                    for cid, a in answers.items()},
    }


def build_html(rows: list[Row], demo: dict) -> str:
    web = ROOT / "tools" / "web"
    tpl = (web / "template.html").read_text(encoding="utf-8")
    data = json.dumps({**web_data(rows), "demo": demo}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (tpl.replace("/*__STYLE__*/", (web / "style.css").read_text(encoding="utf-8"))
               .replace("/*__DATA__*/null", data)
               .replace("/*__APP__*/", (web / "app.js").read_text(encoding="utf-8"))
               .replace("__VERSION__", VERSION))


def build(out: Path = ROOT) -> list[Path]:
    rows = load_rows()
    (out / "kit").mkdir(parents=True, exist_ok=True)
    (out / "examples").mkdir(parents=True, exist_ok=True)
    blank = {"organization": "", "site": "", "level": None, "assessor": "", "date": None}
    paths = [out / "kit" / "otcc-assessment.xlsx", out / "examples" / "demo-water-utility.xlsx",
             out / "examples" / "demo-water-utility.json", out / "kit" / "otcc-assessment.html"]
    write_workbook(paths[0], rows, blank, {})
    answers = demo_answers(rows)
    write_workbook(paths[1], rows, DEMO_START, answers)
    demo = demo_json(answers)
    paths[2].write_text(json.dumps(demo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    paths[3].write_text(build_html(rows, demo), encoding="utf-8")
    return paths


def same_content(a: Path, b: Path) -> bool:
    """Byte-compare, except .xlsx files, whose zip members are compared unpacked
    (zlib versions can compress the same XML differently)."""
    if a.suffix != ".xlsx":
        return a.read_bytes() == b.read_bytes()
    with zipfile.ZipFile(a) as za, zipfile.ZipFile(b) as zb:
        if za.namelist() != zb.namelist():
            return False
        return all(za.read(n) == zb.read(n) for n in za.namelist())


def main() -> None:
    if "--check" in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            stale = [p.relative_to(Path(tmp)) for p in build(Path(tmp))
                     if not same_content(p, ROOT / p.relative_to(Path(tmp)))]
        if stale:
            raise SystemExit("Out of date, run `python tools/build_kit.py` and commit: " + ", ".join(map(str, stale)))
        print("kit/ and examples/ are up to date")
        return
    paths = build()
    print(f"built {len(paths)} files in kit/ and examples/")


if __name__ == "__main__":
    main()
