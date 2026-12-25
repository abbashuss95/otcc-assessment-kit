// Drive kit/otcc-assessment.html in jsdom and print what it computes, as JSON.
//   node tests/web/run_web.mjs kit/otcc-assessment.html examples/demo-water-utility.xlsx [more.xlsx ...]
// tests/test_web.py runs this and compares the numbers with tools/scoring.py.
import fs from 'node:fs';
import { JSDOM } from 'jsdom';

const [htmlPath, ...xlsxPaths] = process.argv.slice(2);
const html = fs.readFileSync(htmlPath, 'utf8');
const errors = [];

function open(lang) {
  const dom = new JSDOM(html, {
    url: 'https://kit.example/', runScripts: 'dangerously', pretendToBeVisual: true,
    beforeParse(w) {
      for (const k of ['DecompressionStream', 'ReadableStream', 'TextDecoder']) w[k] = globalThis[k];
      Object.defineProperty(w.navigator, 'language', { value: lang });
      w.print = () => {};
      w.scrollTo = () => {};
      w.URL.createObjectURL = () => 'blob:x';
      w.URL.revokeObjectURL = () => {};
      w.addEventListener('error', (e) => errors.push(String(e.error || e.message)));
    },
  });
  return dom.window;
}
const summary = (s) => ({ applicable: s.applicable, implemented: s.implemented, partial: s.partial,
  not_implemented: s.not_implemented, na: s.na, notAssessed: s.notAssessed, gaps: s.gaps,
  compliance: s.compliance == null ? null : Math.round(s.compliance * 1e9) / 1e9 });
const out = { ui: {} };

// --- UI walk-through in Arabic
let w = open('ar-SA');
const d = w.document;
out.ui.dir = d.documentElement.dir;
out.ui.setupHasLevels = d.querySelectorAll('input[name=level]').length;
d.querySelector('input[name=level][value="3"]').click();
d.querySelector('[data-tab=assess]').click();
out.ui.cardsAtLevel3 = d.querySelectorAll('#list .ctrl').length;
out.ui.progress = d.querySelector('#progText').textContent;
const first = d.querySelector('#list .ctrl');
first.querySelector('button[data-s="partial"]').click();
first.querySelector('.more').click();
const owner = first.querySelector('input[data-f=owner]');
owner.value = 'فريق الشبكات'; owner.dispatchEvent(new w.Event('input'));
out.ui.afterClick = summary(w.__otccCompute().all);
const q = d.querySelector('#q'); q.value = 'SR 5.1'; q.dispatchEvent(new w.Event('input'));
out.ui.searchSR51 = d.querySelectorAll('#list .ctrl').length;
d.querySelector('[data-tab=report]').click();
out.ui.reportGapRows = d.querySelectorAll('#tab-report .pill').length;
out.ui.baselineTipAtLevel3 = d.querySelectorAll('#tab-report .notice.ok').length;
out.ui.reportText = d.querySelector('#tab-report h2').textContent;
d.querySelector('#lang').click();
out.ui.dirAfterToggle = d.documentElement.dir;
out.ui.reportTextEn = d.querySelector('#tab-report h2').textContent;
out.ui.csvFirstLine = w.__otccCsv().split('\r\n')[0];
out.ui.csvLines = w.__otccCsv().trim().split('\r\n').length;
// saved and restored from localStorage
const saved = JSON.parse(w.localStorage.getItem('otcc-assessment-kit:v1') || 'null');
out.ui.savedOwner = null;
await new Promise((r) => setTimeout(r, 300));
const saved2 = JSON.parse(w.localStorage.getItem('otcc-assessment-kit:v1'));
out.ui.savedOwner = Object.values(saved2.answers).map((a) => a.owner).filter(Boolean)[0] || null;
void saved;

// --- demo backup (JSON)
w = open('en-US');
const demo = JSON.parse(fs.readFileSync(new URL('../../examples/demo-water-utility.json', import.meta.url), 'utf8'));
out.demoJsonLoaded = w.__otccLoad(demo);
out.demoJson = summary(w.__otccCompute().all);
out.demoJsonGapRows = w.document.querySelectorAll('#tab-report .pill').length;
w.document.querySelector('#baseOnly').click();
out.demoBaselineGapRows = w.document.querySelectorAll('#tab-report .pill').length;

// --- filled Excel workbooks
out.xlsx = [];
for (const p of xlsxPaths) {
  const ww = open('en-US');
  const buf = fs.readFileSync(p);
  const ab = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
  const obj = await ww.__otccImportXlsx(ab);
  const n = ww.__otccLoad(obj);
  out.xlsx.push({ path: p, loaded: n, setup: obj.setup, all: summary(ww.__otccCompute().all),
    sample: obj.answers['2-2-1-7'] || null });
}
out.errors = errors;
console.log(JSON.stringify(out));
