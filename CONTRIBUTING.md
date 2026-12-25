# Contributing / المساهمة

Thank you for helping. The most useful contributions need **no coding**:

| You noticed | What to do |
|---|---|
| An Arabic or English control summary that is unclear or wrong | Open an issue with the control ID and your suggested wording, or edit `data/arabic.yaml` |
| Example evidence that could be better for a subdomain | Edit `data/guidance.yaml` |
| A term that needs explaining | Add it to `data/glossary.yaml` |
| Something in the workbook or page that doesn't work | Open a bug report: what you did, what you expected, which app or browser |

**Never attach a filled assessment** to an issue or pull request. It describes an organization's security gaps.

Control summaries must stay short paraphrases (under about 140 characters). Don't paste the official NCA text.

## After editing the data (maintainers)

```bash
pip install -r requirements-dev.txt
npm ci                      # only for the HTML tests
python tools/build_kit.py   # rebuild kit/ and examples/
pytest -q
```

Commit the rebuilt files in `kit/` and `examples/` together with your change; CI fails if they are out of date.

---

أكثر المساهمات فائدة لا تحتاج برمجة: تصحيح صياغة عربية أو إنجليزية لضابط، تحسين أمثلة الأدلة، أو إضافة مصطلح.
افتح Issue واذكر رقم الضابط والصياغة المقترحة. **لا ترفق أبداً ملف تقييم معبّأ**، لأنه يكشف فجوات جهة ما.
