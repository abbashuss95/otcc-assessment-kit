# How to run your first OTCC self-assessment

A practical guide for people new to OT security or to OTCC. No coding needed.
[الدليل بالعربي في الأسفل](#دليل-التقييم-بالعربي)

## Before you start (30 minutes)

1. **Find your facility level.** OTCC asks every organization to give each OT facility a level: 1, 2 or 3
   (control 1-3-1-4). Level 1 is the most critical and must apply the most controls (169), Level 2 applies 139,
   Level 3 applies 77. Ask your cybersecurity or risk team. If nobody knows yet, assess at Level 1 and note it.
2. **Pick the scope.** One assessment per facility or site works best: "Plant A pumping station" is easier to
   assess honestly than "all of our OT".
3. **Get the right people for an hour each.** You will not know every answer yourself. Typical people: the OT or
   control systems engineer, the network team, the cybersecurity team, HSE (safety), HR, procurement.

## Rating a control

| Status | Use it when | Example |
|---|---|---|
| **Implemented** | It exists, is approved, is used, and you can show evidence today | Signed OT security policy, reviewed this year |
| **Partially implemented** | Started but not complete: draft only, one site only, not reviewed, no evidence | Asset inventory exists but only for Plant A |
| **Not implemented** | Nothing in place yet | No backups of PLC programs |
| **Not applicable** | The control truly cannot apply. Write why in Notes | No wireless anywhere, so wireless controls are N/A |
| *(empty)* | Not checked yet. It counts as 0% until you rate it | |

Tips:

- **No evidence, no "Implemented".** If you can't show it, rate it Partially implemented and write what is missing.
- **Use "Not applicable" sparingly.** Auditors question N/A. "We don't have the budget" is not N/A; it is a gap.
- **Main controls ending in "...include the following"** (for example 2-1-1) are umbrellas. Rate their
  subcontrols first, then rate the main control by the overall picture.
- **Write where the evidence is**, not the evidence itself: "POL-OT-001 v2, SharePoint > OT Security".
- **Every gap gets an owner and a target date.** That turns the assessment into an action plan.

## Reading the results

- **Compliance %** = (Implemented + ½ × Partially implemented) ÷ (controls that apply − Not applicable).
  Controls not assessed yet count as 0, so the figure never looks better than your evidence.
- **Gaps** = controls rated Partially or Not implemented. The Gaps sheet (Excel) and the gap report (browser)
  list them with owners and dates, grouped by subdomain.
- A self-assessment is preparation, not proof. The NCA, your internal audit or an independent assessor
  (control 1-6-2 asks for one at least every three years) decides compliance.

## What to do with the gap list

1. Sort by what is required at your level and by risk. Basic hygiene usually comes first: asset inventory (2-1),
   default passwords (2-2-1-3), segmentation (2-4-1-1), backups (2-8), remote access (2-2-1-7, 2-4-1-9).
2. Agree owners and dates with the people named in the list.
3. Re-run the assessment every quarter on the same file; the Dashboard shows progress.

---

## دليل التقييم بالعربي

### قبل البدء

١. **اعرف مستوى منشأتك.** تطلب الضوابط تصنيف كل منشأة تشغيلية إلى المستوى 1 أو 2 أو 3 (الضابط ‎1-3-1-4‎).
المستوى 1 هو الأعلى حساسية ويطبّق 169 ضابطاً، والمستوى 2 يطبّق 139، والمستوى 3 يطبّق 77. إذا لم يُحدد المستوى بعد،
قيّم على المستوى 1 واكتب ذلك.

٢. **حدد النطاق.** تقييم لكل منشأة أو موقع أفضل وأدق من تقييم كل الأنظمة التشغيلية دفعة واحدة.

٣. **اجمع الأشخاص المناسبين.** مهندس أنظمة التحكم، فريق الشبكات، فريق الأمن السيبراني، السلامة، الموارد البشرية، المشتريات.

### اختيار الحالة

| الحالة | متى تستخدمها |
|---|---|
| **مطبق** | موجود ومعتمد ومستخدم، ولديك دليل اليوم |
| **مطبق جزئياً** | بدأ لكنه غير مكتمل: مسودة فقط، موقع واحد فقط، بدون مراجعة أو بدون دليل |
| **غير مطبق** | غير موجود بعد |
| **لا ينطبق** | لا يمكن أن ينطبق فعلاً، واكتب السبب في الملاحظات |
| *(فارغ)* | لم يُقيّم بعد، ويُحسب صفراً |

نصائح:

- **بدون دليل لا تختر «مطبق».** اختر «مطبق جزئياً» واكتب الناقص.
- **قلّل استخدام «لا ينطبق».** نقص الميزانية ليس «لا ينطبق»، بل فجوة.
- **الضوابط الرئيسية التي تنتهي بـ«تشمل ما يلي»** قيّم ضوابطها الفرعية أولاً ثم قيّمها حسب الصورة العامة.
- **اكتب مكان الدليل** مثل: «POL-OT-001 الإصدار 2، في SharePoint».
- **لكل فجوة مسؤول وتاريخ مستهدف**، وبهذا يصبح التقييم خطة عمل.

### فهم النتائج

- **نسبة الالتزام** = (المطبق + نصف المطبق جزئياً) ÷ (الضوابط المنطبقة − لا ينطبق). غير المقيّم يُحسب صفراً.
- **الفجوات** = الضوابط المطبقة جزئياً أو غير المطبقة، وتظهر في ورقة Gaps أو في تقرير الفجوات.
- التقييم الذاتي للاستعداد وليس إثباتاً للالتزام. الجهة المختصة أو المراجعة الداخلية أو المقيّم المستقل هم من يحكم.
