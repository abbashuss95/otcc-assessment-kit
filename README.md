<h1 align="center">otcc-assessment-kit</h1>

<p align="center">
  <b>Self-assess your OT facility against Saudi NCA OTCC-1:2022, in Arabic or English, with nothing to install.</b><br>
  An Excel workbook and an offline web page · 169 controls · gap report · built for beginners
</p>

<p align="center">
  <a href="https://github.com/abbashuss95/otcc-assessment-kit/actions/workflows/ci.yml"><img alt="ci" src="https://github.com/abbashuss95/otcc-assessment-kit/actions/workflows/ci.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="Code: MIT" src="https://img.shields.io/badge/code-MIT-green"></a>
  <a href="LICENSE-DATA"><img alt="Data: CC BY 4.0" src="https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey"></a>
  <img alt="OTCC-1:2022" src="https://img.shields.io/badge/NCA-OTCC--1%3A2022-006C35">
  <img alt="No install" src="https://img.shields.io/badge/install-none-brightgreen">
</p>

<p align="center"><a href="#بالعربي">العربية ↓</a></p>

---

## Try it in 2 minutes (no install, no coding)

Pick the way you like to work. Both give the same results.

**Option A: Excel** (also LibreOffice or Google Sheets)

1. Download **[`kit/otcc-assessment.xlsx`](kit/otcc-assessment.xlsx)** (on that page, click the download icon).
2. On the **Start** sheet, choose your facility level (1, 2 or 3).
3. On the **Assessment** sheet, pick a status for each control from the yellow drop-down.
4. Open **Dashboard** for your compliance % and **Gaps** for what to fix.

**Option B: your browser**

1. Download **[`kit/otcc-assessment.html`](kit/otcc-assessment.html)** and double-click it. It opens in Chrome, Edge,
   Safari or Firefox, on a laptop or a phone.
2. Click **Try with demo data** to see a finished example, or choose your level and start.
3. Open **Gap report**, then **Print or save as PDF**.

Everything stays on your computer. The page works offline and sends nothing anywhere.

> Once this repository is public and GitHub Pages is on, the same page also runs online, with nothing to download:
> **https://abbashuss95.github.io/otcc-assessment-kit/** (your answers still stay in your own browser).

> Filled the Excel file and want the nice report? Open the HTML page and **import** your filled workbook.

### See it in 30 seconds

<p align="center">
  <img src="docs/screenshots/walkthrough-en.gif" width="80%" alt="Animated walkthrough: choose a level, rate controls, open the gap report">
</p>

Choose the facility level → rate each control → open the gap report. ([Arabic version of this animation](docs/screenshots/walkthrough-ar.gif))

<p align="center">
  <img src="docs/screenshots/report-en.png" width="49%" alt="Gap report in English">
  <img src="docs/screenshots/report-ar.png" width="49%" alt="تقرير الفجوات بالعربي">
</p>

> [!IMPORTANT]
> **Unofficial.** Not affiliated with or endorsed by the NCA. Control names are short summaries written for this
> kit, not the official text; the official Arabic OTCC document is binding. A self-assessment helps you prepare.
> It is not an audit result or proof of compliance.

## What is this, in plain words?

Saudi organizations that run industrial systems (oil and gas, power, water, manufacturing) have to follow the
NCA's **Operational Technology Cybersecurity Controls (OTCC)**. The first question everyone asks is
*"where do we stand?"*. Answering it usually means building a spreadsheet from a PDF.

This kit is that spreadsheet, already built and checked: every control, filtered to your facility level, in Arabic
and English, with examples of the evidence an assessor asks for, and a dashboard and gap list that fill
themselves in.

## How it works

```mermaid
flowchart TB
    A([You]) --> B{Spreadsheet or browser?}
    B -->|Excel, LibreOffice, Google Sheets| C["otcc-assessment.xlsx"]
    B -->|Chrome, Edge, Safari, Firefox| D["otcc-assessment.html<br/>offline, nothing to install"]
    C --> E["1 · Choose your facility level: 1, 2 or 3"]
    D --> E
    E --> F["2 · Rate each control:<br/>status, evidence, owner, target date"]
    F --> G["3 · Dashboard and gap list<br/>fill in automatically"]
    G --> H["4 · Gap report in Arabic or English<br/>print · PDF · CSV for Excel"]
    H --> I[["Action plan for your team and your auditor"]]
    C -. "import the filled workbook<br/>to get the printable report" .-> D
```

Which controls you see depends on your facility level. OTCC levels are cumulative: Level 1 (most critical) applies
everything.

```mermaid
flowchart TB
    O["OTCC-1:2022<br/>169 controls · 4 domains · 23 subdomains"]
    O --> D1["1 Governance<br/>8 subdomains"]
    O --> D2["2 Defense<br/>13 subdomains"]
    O --> D3["3 Resilience<br/>1 subdomain"]
    O --> D4["4 Third-party<br/>1 subdomain"]
    subgraph L["Controls that apply to you"]
      direction LR
      L1["Level 1: 169<br/>(37 · 118 · 8 · 6)"]
      L2["Level 2: 139<br/>(36 · 90 · 8 · 5)"]
      L3["Level 3: 77<br/>(23 · 47 · 5 · 2)"]
    end
    O --> L
```

## Example results (demo data)

The kit ships with a filled assessment of a fictional Level 2 water utility, so you can see real output without
doing anything. Open [`examples/demo-gap-report-en.pdf`](examples/demo-gap-report-en.pdf) or
[`-ar.pdf`](examples/demo-gap-report-ar.pdf), or click **Try with demo data** in the page.

| Domain | Apply | Implemented | Partial | Not impl. | N/A | Not assessed | Gaps | Compliance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 Governance | 36 | 16 | 11 | 6 | 1 | 2 | 17 | 61% |
| 2 Defense | 90 | 25 | 32 | 23 | 4 | 6 | 55 | 48% |
| 3 Resilience | 8 | 2 | 5 | 0 | 0 | 1 | 5 | 56% |
| 4 Third-party | 5 | 3 | 0 | 2 | 0 | 0 | 2 | 60% |
| **All** | **139** | **46** | **48** | **31** | **5** | **9** | **79** | **52%** |

45 of the 79 gaps are **baseline** controls (required at every facility level), which the report suggests fixing
first. These numbers come from the demo file and are checked by the tests, so they always match what the workbook
and the page show.

## Who is it for?

| You are | Use | You get |
|---|---|---|
| New to OT security or OTCC | The HTML page, demo data first | A guided tour of what OTCC asks for, one area at a time |
| GRC, compliance, internal audit | The Excel workbook | A working file with owners, dates, evidence references and a printable gap list |
| OT or control systems engineer | Either | A quick way to record what is in place at your site |
| Consultant | The workbook, one per site | A consistent, bilingual starting point for client assessments |

## What's inside

| File | What it is |
|---|---|
| [`kit/otcc-assessment.xlsx`](kit/otcc-assessment.xlsx) | The workbook. Sheets: Start, Assessment, Dashboard, Gaps, Glossary, About |
| [`kit/otcc-assessment.html`](kit/otcc-assessment.html) | The offline page: assess, import Excel, gap report in Arabic or English, CSV export |
| [`examples/demo-water-utility.xlsx`](examples/demo-water-utility.xlsx) | A filled example (fictional Level 2 water utility) |
| [`examples/demo-gap-report-en.pdf`](examples/demo-gap-report-en.pdf), [`-ar.pdf`](examples/demo-gap-report-ar.pdf) | What the printed gap report looks like |
| [`docs/how-to-assess.md`](docs/how-to-assess.md) | How to run your first assessment, rate controls and use the results |

### The workbook

| Sheet | What you do there |
|---|---|
| **Start** | Organization, site, **facility level**, assessor, date. Instructions in both languages |
| **Assessment** | One row per control. Yellow columns are yours: Status, Evidence, Owner, Target date, Notes. Rows that don't apply to your level turn grey |
| **Dashboard** | Compliance % overall, by domain and by subdomain, with a chart. Nothing to type |
| **Gaps** | Every Partially / Not implemented control, with owner, date and a *Baseline* flag. Fills itself in |
| **Glossary** | OT, ICS, SIS, DMZ, facility level and other terms, in plain words |

<p align="center">
  <img src="docs/screenshots/excel-assessment.png" width="100%" alt="Assessment sheet">
  <img src="docs/screenshots/excel-dashboard.png" width="100%" alt="Dashboard sheet">
</p>

The page on a phone, and the assessment screen:

<p align="center">
  <img src="docs/screenshots/report-ar-mobile.png" width="24%" alt="Report on a phone">
  <img src="docs/screenshots/assess-en.png" width="74%" alt="Assessment screen">
</p>

## Step by step: your first real assessment

1. **Get the files.** Download `otcc-assessment.xlsx` (or `otcc-assessment.html`) from the [`kit/`](kit) folder.
2. **Find your facility level.** Ask your cybersecurity or risk team which OTCC level your site has (control 1-3-1-4).
   Not decided yet? Use Level 1 and note it.
3. **Fill the Start sheet:** organization, site, level, your name, today's date.
4. **Book short sessions** with the OT engineer, network team, HSE, HR and procurement. Go subdomain by subdomain.
5. **Rate each control** with the drop-down. The *Example evidence* column says what an auditor usually asks for.
   No evidence? Use *Partially implemented*.
6. **Write where the evidence is** (document number, folder, system) and give every gap an **owner** and a
   **target date**.
7. **Check the Dashboard** for compliance by domain, and the **Gaps** sheet for the action list. Filter
   *Baseline = Yes* to see what to fix first.
8. **Make the report:** open `otcc-assessment.html`, *Import*, pick your filled workbook, then *Gap report* →
   *Print or save as PDF*.
9. **Repeat each quarter** on the same file to show progress.

More tips, in English and Arabic: [`docs/how-to-assess.md`](docs/how-to-assess.md).

```mermaid
sequenceDiagram
    actor A as Assessor
    participant X as Workbook / page
    participant T as Site team
    A->>X: Choose facility level
    loop Each subdomain
      A->>T: What do we have? Show me the evidence
      T-->>A: Document, record, screenshot
      A->>X: Status, evidence reference, owner, date
    end
    X-->>A: Dashboard, gap list, report
    A->>T: Agreed action plan (owners + dates)
```

## How the score works

- A control **applies** when your facility level needs it. Level 1 applies all 169 controls, Level 2 applies 139,
  Level 3 applies 77.
- **Compliance %** = (Implemented + ½ × Partially implemented) ÷ (controls that apply − Not applicable).
- Controls you haven't rated yet count as 0, so the figure never looks better than your evidence.
- A **gap** is a control that applies and is Partially implemented or Not implemented.
- A **baseline** gap is a gap in a control that every facility level must apply. A good place to start.

```mermaid
flowchart LR
    S{Status} -->|Implemented| P1[1 point]
    S -->|Partially| P2[½ point + gap]
    S -->|Not implemented| P3[0 points + gap]
    S -->|Not applicable| P4[left out of the total]
    S -->|empty| P5[0 points, shown as not assessed]
```

The workbook, the web page and the tests all use these same rules.

## Words you'll see

| Term | Meaning |
|---|---|
| OT / ICS | The systems that run physical processes: SCADA, DCS, PLCs, HMIs, safety systems |
| OTCC | NCA's Operational Technology Cybersecurity Controls (OTCC-1:2022) |
| Facility level | OTCC's Level 1, 2 or 3 for each facility. Level 1 is the most critical |
| Main control / subcontrol | 2-1-1 is a main control; 2-1-1-1, 2-1-1-2... spell out what it needs |
| Gap | A control that applies but isn't fully in place |
| Evidence | Proof an auditor can check: an approved document, a record, a screenshot, a report |
| SIS | Safety Instrumented System: shuts the process down safely when something goes wrong |

The full glossary is in the workbook and on the page's Help tab.

## FAQ

**Is my data sent anywhere?** No. The workbook is a normal Excel file. The page has no network code; answers are
saved in your browser's local storage until you download a backup. Keep filled assessments private: they describe
your security gaps.

**Which spreadsheet apps work?** The workbook uses only long-standing functions (COUNTIFS, INDEX, MATCH, no
macros), so Excel 2010 or later, LibreOffice and Google Sheets should all handle it. Every change is tested by
recalculating it in LibreOffice; it has not yet been tested in Microsoft Excel or Google Sheets themselves.

**Where do the control texts come from?** From [otcc-mapping](https://github.com/abbashuss95/otcc-mapping), which
turns OTCC into open data. The English and Arabic texts are short paraphrases, not the official wording. Facility
levels come from the NCA's OTCC Assessment and Compliance Tool. Mapping columns show IEC 62443 references from the
NCA annex and NIST references from otcc-mapping's own analysis.

**Can I add my own columns or sheets?** Yes. Add columns to the right of the existing ones on Assessment; the
page's import finds the Status, Evidence, Owner, Target date and Notes columns by their headers.

**Is this the NCA's tool?** No. The NCA publishes its own assessment tool and documents; use them for official
submissions.

## For maintainers

Users never need this. The files in `kit/` and `examples/` are built from `data/` by a short Python script:

```bash
pip install -r requirements-dev.txt
python tools/build_kit.py          # rebuild kit/ and examples/
python tools/build_kit.py --check  # fail if the committed files are out of date
pytest -q                          # data, workbook and (with `npm ci`) the HTML page in jsdom
python tests/check_with_libreoffice.py   # recalculate every formula in LibreOffice and compare
python tests/print_check.py              # printed pages (workbooks, sample PDFs) keep a margin on every side
```

| Path | Purpose |
|---|---|
| `data/upstream/` | Catalog and mappings copied from otcc-mapping |
| `data/arabic.yaml` | Arabic domain, subdomain and control summaries (unofficial) |
| `data/guidance.yaml` | Example evidence per subdomain, English and Arabic |
| `data/glossary.yaml` | Glossary used by the workbook and the page |
| `tools/build_kit.py` | Writes the workbook (with stored formula results) and the single-file page |
| `tools/scoring.py` | The scoring rules, used to check the workbook and the page |
| `tools/web/` | Source of the HTML page (template, CSS, JavaScript; no libraries) |

CI runs lint, the tests on Python 3.10 and 3.12, checks the built files are current, recalculates the
workbook in LibreOffice, and prints the workbooks and sample reports to check that no text touches a page edge.

Corrections to the Arabic text, the example evidence or the glossary are very welcome: see
[CONTRIBUTING.md](CONTRIBUTING.md).

```mermaid
flowchart LR
    U["data/upstream/<br/>(from otcc-mapping)"] --> B[tools/build_kit.py]
    A["data/arabic.yaml<br/>guidance.yaml<br/>glossary.yaml"] --> B
    W["tools/web/<br/>template · css · js"] --> B
    B --> K1[kit/otcc-assessment.xlsx]
    B --> K2[kit/otcc-assessment.html]
    B --> E[examples/demo-*]
    K1 & K2 & E --> CI{{"CI: pytest · jsdom ·<br/>LibreOffice recalculation"}}
```

---

## بالعربي

**أداة تقييم ذاتي لضوابط الأمن السيبراني للأنظمة التشغيلية (OTCC-1:2022)، بالعربي والإنجليزي، بدون تثبيت وبدون برمجة.**

### جرّبها خلال دقيقتين

**الطريقة الأولى: Excel**

١. نزّل ملف [`kit/otcc-assessment.xlsx`](kit/otcc-assessment.xlsx).

٢. في ورقة **Start** اختر مستوى منشأتك (1 أو 2 أو 3).

٣. في ورقة **Assessment** اختر الحالة لكل ضابط من القائمة الصفراء.

٤. ورقة **Dashboard** تعرض نسبة الالتزام، وورقة **Gaps** تعرض الفجوات المطلوب معالجتها.

**الطريقة الثانية: المتصفح**

١. نزّل ملف [`kit/otcc-assessment.html`](kit/otcc-assessment.html) وافتحه بالضغط عليه مرتين.

٢. اضغط **جرّب ببيانات تجريبية** لترى مثالاً كاملاً، أو اختر مستواك وابدأ.

٣. افتح **تقرير الفجوات** ثم **طباعة أو حفظ PDF**.

كل شيء يبقى على جهازك، والصفحة تعمل بدون إنترنت. عبّأت ملف Excel؟ استورده في صفحة HTML لتحصل على التقرير.

<p align="center"><img src="docs/screenshots/walkthrough-ar.gif" width="80%" alt="شرح متحرك بالعربي"></p>

### مثال على النتائج (بيانات تجريبية)

شركة مياه وهمية بالمستوى 2: نسبة الالتزام 52%، و79 فجوة منها 45 فجوة في ضوابط أساسية مطلوبة لكل المستويات.
شوف التقرير جاهزاً في [`examples/demo-gap-report-ar.pdf`](examples/demo-gap-report-ar.pdf).

### خطوات أول تقييم

١. نزّل الملف من مجلد `kit`.

٢. اعرف مستوى منشأتك من فريق الأمن السيبراني أو المخاطر.

٣. عبّئ ورقة Start: الجهة، الموقع، المستوى، اسمك، التاريخ.

٤. اجلس مع مهندس أنظمة التحكم وفريق الشبكات والسلامة والموارد البشرية والمشتريات، مجالاً فرعياً بعد الآخر.

٥. اختر حالة كل ضابط. عمود «أمثلة على الأدلة» يوضح ما يطلبه المدقق. بدون دليل؟ اختر «مطبق جزئياً».

٦. اكتب مكان الدليل، وحدد لكل فجوة مسؤولاً وتاريخاً مستهدفاً.

٧. راجع Dashboard وورقة Gaps، وصفِّ عمود «أساسي» على «نعم» لتبدأ بالأهم.

٨. لإخراج التقرير: افتح صفحة HTML، استورد الملف، ثم «تقرير الفجوات» ← «طباعة أو حفظ PDF».

٩. كرر التقييم كل ثلاثة أشهر على نفس الملف لتتابع التقدم.

### ماذا تحتوي

- كل الضوابط الـ169 مع تصفية حسب مستوى المنشأة (169 للمستوى 1، و139 للمستوى 2، و77 للمستوى 3).
- عنوان كل ضابط بالعربي والإنجليزي (ملخصات غير رسمية).
- أمثلة على الأدلة التي يطلبها المقيّم لكل مجال فرعي.
- لوحة نتائج وقائمة فجوات تُعبّأ تلقائياً، مع المسؤول والتاريخ المستهدف.
- تقرير فجوات للطباعة بالعربي أو الإنجليزي، وتصدير CSV لـ Excel.
- مثال معبّأ لشركة مياه وهمية، ودليل خطوة بخطوة في [`docs/how-to-assess.md`](docs/how-to-assess.md#دليل-التقييم-بالعربي).

### طريقة الحساب

نسبة الالتزام = (المطبق + نصف المطبق جزئياً) ÷ (الضوابط المنطبقة − لا ينطبق). الضوابط غير المقيّمة تُحسب صفراً،
حتى لا تظهر النسبة أفضل من الواقع.

> [!IMPORTANT]
> **أداة غير رسمية** وغير مرتبطة بالهيئة الوطنية للأمن السيبراني. أسماء الضوابط ملخصات مكتوبة لهذه الأداة وليست
> النص الرسمي، والنص المعتمد هو وثيقة الهيئة باللغة العربية. التقييم الذاتي للاستعداد، وليس نتيجة تدقيق أو إثباتاً للالتزام.

## License

Code: [MIT](LICENSE). Kit text and data: [CC BY 4.0](LICENSE-DATA). OTCC and its identifiers belong to the NCA.
