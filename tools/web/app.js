/* OTCC self-assessment, offline single page. No network, no libraries.
   Answers stay in this browser (localStorage) until you download a backup. */
(function () {
  'use strict';
  var D = DATA;
  var STORE = 'otcc-assessment-kit:v1';
  var ORDER = D.statusOrder;
  var CTRL = {};
  D.controls.forEach(function (c) { CTRL[c.id] = c; });
  var SUB = {};
  D.subdomains.forEach(function (s) { SUB[s.id] = s; });

  var T = {
    en: {
      appTitle: 'OTCC Self-Assessment', unofficial: 'Unofficial tool for NCA OTCC-1:2022', langBtn: 'العربية',
      tabSetup: '1. Start', tabAssess: '2. Assess', tabReport: '3. Gap report', tabHelp: 'Help',
      footer: 'Works offline. Your answers stay in this browser until you download them.',
      setupTitle: 'Start here', setupIntro: 'Answer the questions below, then go to Assess. Nothing is sent anywhere: your answers are saved in this browser only.',
      org: 'Organization', site: 'Site or facility', assessor: 'Assessor', date: 'Assessment date',
      levelQ: 'What is your facility level?',
      level1: 'Level 1', level1d: 'Most critical. Applies all controls.',
      level2: 'Level 2', level2d: 'Applies most controls.',
      level3: 'Level 3', level3d: 'Applies the baseline controls.',
      levelHelp: 'Your organization assigns each OT facility a level using the NCA method (control 1-3-1-4). Not sure? Choose Level 1 to see every control.',
      next: 'Go to Assess', demoBtn: 'Try with demo data', importBtn: 'Import a saved file (.json or the filled Excel workbook)',
      resetBtn: 'Start over', confirmAgain: 'Click again to confirm',
      demoLoaded: 'Demo data loaded (a fictional water utility).', imported: 'Imported {n} answers.',
      importFail: 'Could not read that file: {e}', resetDone: 'All answers cleared.',
      chooseLevelFirst: 'Choose your facility level first.', goSetup: 'Go to Start',
      progress: '{a} of {n} controls assessed ({p})', search: 'Search controls, e.g. remote access, backup, 2-4-1',
      allDomains: 'All domains', onlyOpen: 'Only not assessed', showAll: 'Show controls not required for my level',
      noMatch: 'No controls match these filters.', required: 'Required for levels 1–{m}', notRequired: 'Not required at your level',
      parentNote: 'Main control: rate it after its subcontrols.', details: 'Evidence and notes', clear: 'Clear',
      evidence: 'Evidence or reference', owner: 'Owner', target: 'Target date', notes: 'Notes',
      exampleEvidence: 'Example evidence an assessor asks for', related: 'Related references',
      baseline: 'Baseline', baselineOnly: 'Baseline gaps only',
      baselineTip: '{n} of your {g} gaps are baseline controls, required at every facility level. Start with those.',
      reportTitle: 'Gap report', bothLangs: 'Show control names in both languages',
      print: 'Print or save as PDF', csv: 'Download Excel (CSV)', backup: 'Download backup (.json)',
      compliance: 'Compliance', gaps: 'Gaps', implemented: 'Implemented', notAssessed: 'Not assessed',
      applies: 'Controls that apply', byDomain: 'By domain', bySub: 'By subdomain', gapList: 'Gaps to fix',
      noGaps: 'No gaps recorded yet.', domain: 'Domain', subdomain: 'Subdomain', control: 'Control',
      status: 'Status', partial: 'Partial', notImpl: 'Not implemented', na: 'N/A', id: 'ID',
      notAssessedWarn: '{n} applicable controls are not assessed yet. They count as 0 in the compliance figure.',
      naWarn: '{n} controls are marked Not applicable. Make sure the reason is written in Notes.',
      formula: 'Compliance = (Implemented + ½ × Partially implemented) ÷ (controls that apply − Not applicable).',
      disclaimer: 'Self-assessment, not an audit result. Control names are short unofficial summaries; the official Arabic OTCC document is binding.',
      reportFor: 'Prepared for', levelLabel: 'Facility level', assessorLabel: 'Assessor', dateLabel: 'Date',
      helpTitle: 'How to use this tool', glossary: 'Words you will see',
      help1: 'Start: choose your facility level. The level decides which controls apply to you.',
      help2: 'Assess: for each control pick a status. Open "Evidence and notes" to write what proves it, who owns the fix and by when.',
      help3: 'Gap report: see your compliance by domain and the list of gaps. Print it, save it as PDF, or download it for Excel.',
      help4: 'Save your work: answers are kept in this browser. Download a backup to move them to another computer or to keep a copy.',
      help5: 'Prefer Excel? Use otcc-assessment.xlsx from the same kit, then import the filled workbook here to get this report.',
      statusMeaning: 'What each status means',
      m_implemented: 'In place, approved, and you can show evidence.',
      m_partial: 'Started, or covers only part of the scope or sites.',
      m_not_implemented: 'Not in place yet.',
      m_na: 'Truly not relevant (for example, no wireless at all). Write why in Notes.'
    },
    ar: {
      appTitle: 'التقييم الذاتي لضوابط OTCC', unofficial: 'أداة غير رسمية لضوابط الهيئة OTCC-1:2022', langBtn: 'English',
      tabSetup: '١. ابدأ', tabAssess: '٢. التقييم', tabReport: '٣. تقرير الفجوات', tabHelp: 'مساعدة',
      footer: 'تعمل بدون إنترنت. إجاباتك محفوظة في هذا المتصفح فقط حتى تنزّلها.',
      setupTitle: 'ابدأ من هنا', setupIntro: 'أجب على الأسئلة التالية ثم انتقل إلى التقييم. لا يُرسل أي شيء إلى أي مكان، وإجاباتك محفوظة في هذا المتصفح فقط.',
      org: 'الجهة', site: 'المنشأة أو الموقع', assessor: 'المقيّم', date: 'تاريخ التقييم',
      levelQ: 'ما مستوى منشأتك؟',
      level1: 'المستوى 1', level1d: 'الأعلى حساسية، ويطبّق كل الضوابط.',
      level2: 'المستوى 2', level2d: 'يطبّق أغلب الضوابط.',
      level3: 'المستوى 3', level3d: 'يطبّق الضوابط الأساسية.',
      levelHelp: 'تحدد جهتك مستوى كل منشأة تشغيلية بمنهجية الهيئة (الضابط 1-3-1-4). غير متأكد؟ اختر المستوى 1 لترى كل الضوابط.',
      next: 'انتقل إلى التقييم', demoBtn: 'جرّب ببيانات تجريبية', importBtn: 'استيراد ملف محفوظ (‎.json أو ملف Excel المعبّأ)',
      resetBtn: 'البدء من جديد', confirmAgain: 'اضغط مرة ثانية للتأكيد',
      demoLoaded: 'تم تحميل بيانات تجريبية (شركة مياه وهمية).', imported: 'تم استيراد {n} إجابة.',
      importFail: 'تعذرت قراءة الملف: {e}', resetDone: 'تم مسح كل الإجابات.',
      chooseLevelFirst: 'اختر مستوى المنشأة أولاً.', goSetup: 'اذهب إلى البداية',
      progress: 'تم تقييم {a} من {n} ضابط ({p})', search: 'ابحث في الضوابط، مثلاً: الوصول عن بعد، النسخ الاحتياطي، 2-4-1',
      allDomains: 'كل المجالات', onlyOpen: 'غير المقيّمة فقط', showAll: 'إظهار الضوابط غير المطلوبة لمستواي',
      noMatch: 'لا توجد ضوابط مطابقة.', required: 'مطلوب حتى المستوى {m}', notRequired: 'غير مطلوب لمستواك',
      parentNote: 'ضابط رئيسي: قيّمه بعد ضوابطه الفرعية.', details: 'الدليل والملاحظات', clear: 'مسح',
      evidence: 'الدليل أو المرجع', owner: 'المسؤول', target: 'التاريخ المستهدف', notes: 'ملاحظات',
      exampleEvidence: 'أمثلة على الأدلة التي يطلبها المقيّم', related: 'مراجع ذات علاقة',
      baseline: 'أساسي', baselineOnly: 'الفجوات الأساسية فقط',
      baselineTip: '{n} من الفجوات الـ{g} ضوابط أساسية مطلوبة لكل مستويات المنشآت. ابدأ بها.',
      reportTitle: 'تقرير الفجوات', bothLangs: 'عرض أسماء الضوابط باللغتين',
      print: 'طباعة أو حفظ PDF', csv: 'تنزيل لـ Excel ‏(CSV)', backup: 'تنزيل نسخة احتياطية (‎.json)',
      compliance: 'نسبة الالتزام', gaps: 'الفجوات', implemented: 'مطبق', notAssessed: 'لم يُقيّم',
      applies: 'الضوابط المنطبقة', byDomain: 'حسب المجال', bySub: 'حسب المجال الفرعي', gapList: 'الفجوات المطلوب معالجتها',
      noGaps: 'لا توجد فجوات مسجلة بعد.', domain: 'المجال', subdomain: 'المجال الفرعي', control: 'الضابط',
      status: 'الحالة', partial: 'جزئي', notImpl: 'غير مطبق', na: 'لا ينطبق', id: 'الرقم',
      notAssessedWarn: 'يوجد {n} ضابط منطبق لم يُقيّم بعد، وتُحسب صفراً في نسبة الالتزام.',
      naWarn: 'يوجد {n} ضابط بحالة «لا ينطبق». تأكد من كتابة السبب في الملاحظات.',
      formula: 'نسبة الالتزام = (المطبق + نصف المطبق جزئياً) ÷ (الضوابط المنطبقة − لا ينطبق).',
      disclaimer: 'تقييم ذاتي وليس نتيجة تدقيق. أسماء الضوابط ملخصات غير رسمية، والنص المعتمد هو وثيقة الهيئة باللغة العربية.',
      reportFor: 'الجهة', levelLabel: 'مستوى المنشأة', assessorLabel: 'المقيّم', dateLabel: 'التاريخ',
      helpTitle: 'طريقة الاستخدام', glossary: 'مصطلحات ستراها',
      help1: 'ابدأ: اختر مستوى المنشأة، فهو يحدد الضوابط التي تنطبق عليك.',
      help2: 'التقييم: اختر حالة لكل ضابط، وافتح «الدليل والملاحظات» لكتابة الدليل والمسؤول والتاريخ المستهدف.',
      help3: 'تقرير الفجوات: يعرض نسبة الالتزام لكل مجال وقائمة الفجوات. اطبعه أو احفظه PDF أو نزّله لـ Excel.',
      help4: 'احفظ عملك: الإجابات محفوظة في هذا المتصفح. نزّل نسخة احتياطية لنقلها لجهاز آخر أو للاحتفاظ بها.',
      help5: 'تفضّل Excel؟ استخدم ملف otcc-assessment.xlsx من نفس الحزمة، ثم استورد الملف المعبّأ هنا لتحصل على هذا التقرير.',
      statusMeaning: 'معنى كل حالة',
      m_implemented: 'مطبق ومعتمد ولديك دليل.',
      m_partial: 'بدأ تطبيقه أو يغطي جزءاً من النطاق أو المواقع فقط.',
      m_not_implemented: 'غير موجود بعد.',
      m_na: 'لا علاقة له فعلاً (مثلاً لا توجد شبكة لاسلكية). اكتب السبب في الملاحظات.'
    }
  };

  // ------------------------------------------------------------ state
  function fresh(lang) {
    return { lang: lang || detectLang(), tab: 'setup', bothLangs: true, baselineOnly: false,
      setup: { organization: '', site: '', level: null, assessor: '', date: '' }, answers: {} };
  }
  function detectLang() {
    var l = (navigator.language || 'ar').toLowerCase();
    return l.indexOf('en') === 0 ? 'en' : 'ar';
  }
  function load() {
    try {
      var s = JSON.parse(localStorage.getItem(STORE));
      if (s && s.setup && s.answers) return s;
    } catch (e) { /* private mode or blocked storage */ }
    return null;
  }
  var state = load() || fresh();
  var saveTimer = null;
  function save() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(function () {
      try { localStorage.setItem(STORE, JSON.stringify(state)); } catch (e) { /* ignore */ }
    }, 150);
  }

  // ------------------------------------------------------------ helpers
  function t(key, vars) {
    var s = (T[state.lang] && T[state.lang][key]) || T.en[key] || key;
    if (vars) Object.keys(vars).forEach(function (k) { s = s.split('{' + k + '}').join(vars[k]); });
    return s;
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function lvl() { return state.setup.level; }
  function applies(c, level) { return level != null && level <= c.max; }
  function name(o) { return state.lang === 'ar' ? o.ar : o.en; }
  function other(o) { return state.lang === 'ar' ? o.en : o.ar; }
  function statusName(k) { return D.statuses[k][state.lang]; }
  function pct(x) { return x == null ? '–' : Math.round(x * 100) + '%'; }
  function answer(id) { return state.answers[id] || (state.answers[id] = {}); }
  function toast(msg) {
    var el = $('#toast'); el.textContent = msg; el.classList.add('show');
    clearTimeout(toast.timer); toast.timer = setTimeout(function () { el.classList.remove('show'); }, 3500);
  }
  function confirmClick(btn, fn) {
    if (btn.dataset.armed) { delete btn.dataset.armed; btn.textContent = btn.dataset.label; fn(); return; }
    btn.dataset.armed = '1'; btn.dataset.label = btn.textContent; btn.textContent = t('confirmAgain');
    setTimeout(function () { if (btn.dataset.armed) { delete btn.dataset.armed; btn.textContent = btn.dataset.label; } }, 4000);
  }

  // ------------------------------------------------------------ scoring (same rules as tools/scoring.py)
  function emptySum() { return { applicable: 0, implemented: 0, partial: 0, not_implemented: 0, na: 0, score: 0 }; }
  function finish(s) {
    s.assessed = s.implemented + s.partial + s.not_implemented + s.na;
    s.notAssessed = s.applicable - s.assessed;
    s.gaps = s.partial + s.not_implemented;
    var den = s.applicable - s.na;
    s.compliance = den > 0 ? s.score / den : null;
    s.progress = s.applicable ? s.assessed / s.applicable : null;
    return s;
  }
  function compute() {
    var level = lvl(), all = emptySum(), dom = {}, sub = {};
    D.controls.forEach(function (c) {
      var d = SUB[c.sub].domain;
      dom[d] = dom[d] || emptySum(); sub[c.sub] = sub[c.sub] || emptySum();
      if (!applies(c, level)) return;
      var st = (state.answers[c.id] || {}).status;
      [all, dom[d], sub[c.sub]].forEach(function (s) {
        s.applicable++;
        if (st) { s[st]++; var sc = D.statuses[st].score; if (sc != null) s.score += sc; }
      });
    });
    finish(all);
    Object.keys(dom).forEach(function (k) { finish(dom[k]); });
    Object.keys(sub).forEach(function (k) { finish(sub[k]); });
    return { all: all, dom: dom, sub: sub };
  }
  window.__otccCompute = compute; // used by the tests

  // ------------------------------------------------------------ chrome
  function applyLang() {
    document.documentElement.lang = state.lang;
    document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
    $$('[data-t]').forEach(function (el) { el.textContent = t(el.dataset.t); });
    $('#lang').textContent = T[state.lang].langBtn;
  }
  function showTab(tab) {
    state.tab = tab; save();
    $$('.tabs button').forEach(function (b) { b.setAttribute('aria-selected', b.dataset.tab === tab ? 'true' : 'false'); });
    $$('.tab').forEach(function (s) { s.hidden = s.id !== 'tab-' + tab; });
    if (tab === 'report') renderReport();
    window.scrollTo(0, 0);
  }
  function renderAll() {
    applyLang(); renderSetup(); renderAssess(); renderReport(); renderHelp(); showTab(state.tab || 'setup');
  }

  // ------------------------------------------------------------ setup
  function renderSetup() {
    var s = state.setup, el = $('#tab-setup');
    var levels = [1, 2, 3].map(function (n) {
      return '<label><input type="radio" name="level" value="' + n + '"' + (s.level === n ? ' checked' : '') + '>' +
        '<strong>' + t('level' + n) + '</strong><br><span class="muted small">' + t('level' + n + 'd') + '</span></label>';
    }).join('');
    el.innerHTML =
      '<div class="card"><h2>' + t('setupTitle') + '</h2><p class="muted">' + t('setupIntro') + '</p>' +
      '<h3>' + t('levelQ') + '</h3><div class="levels">' + levels + '</div>' +
      '<p class="muted small">' + t('levelHelp') + '</p>' +
      '<div class="grid2">' +
      field('organization', t('org')) + field('site', t('site')) + field('assessor', t('assessor')) +
      '<label class="field"><span>' + t('date') + '</span><input type="date" data-setup="date" value="' + esc(s.date) + '"></label>' +
      '</div><div class="row"><button type="button" class="btn" id="goAssess">' + t('next') + '</button></div></div>' +
      '<div class="card"><div class="row">' +
      '<button type="button" class="ghost" id="importBtn">' + t('importBtn') + '</button>' +
      '<button type="button" class="ghost" id="demoBtn">' + t('demoBtn') + '</button>' +
      '<button type="button" class="ghost" id="resetBtn">' + t('resetBtn') + '</button></div></div>';
    function field(key, label) {
      return '<label class="field"><span>' + label + '</span><input type="text" data-setup="' + key + '" value="' + esc(s[key]) + '"></label>';
    }
    $$('input[name=level]', el).forEach(function (r) {
      r.addEventListener('change', function () { state.setup.level = Number(r.value); save(); renderAssess(); });
    });
    $$('[data-setup]', el).forEach(function (i) {
      i.addEventListener('input', function () { state.setup[i.dataset.setup] = i.value; save(); });
    });
    $('#goAssess', el).addEventListener('click', function () { showTab('assess'); });
    $('#importBtn', el).addEventListener('click', function () { $('#importFile').click(); });
    $('#demoBtn', el).addEventListener('click', function (e) {
      var go = function () { loadBackup(D.demo); toast(t('demoLoaded')); };
      if (Object.keys(state.answers).length) confirmClick(e.target, go); else go();
    });
    $('#resetBtn', el).addEventListener('click', function (e) {
      confirmClick(e.target, function () {
        state = fresh(state.lang); save(); renderAll(); toast(t('resetDone'));
      });
    });
  }

  // ------------------------------------------------------------ assess
  var filters = { q: '', domain: '', onlyOpen: false, showAll: false };
  function renderAssess() {
    var el = $('#tab-assess');
    if (lvl() == null) {
      el.innerHTML = '<div class="card notice">' + t('chooseLevelFirst') +
        ' <button type="button" class="ghost" id="toSetup">' + t('goSetup') + '</button></div>';
      $('#toSetup', el).addEventListener('click', function () { showTab('setup'); });
      return;
    }
    var opts = '<option value="">' + t('allDomains') + '</option>' + D.domains.map(function (d) {
      return '<option value="' + d.id + '"' + (filters.domain === d.id ? ' selected' : '') + '>' + d.id + ' · ' + esc(name(d)) + '</option>';
    }).join('');
    el.innerHTML =
      '<div class="card"><div id="progText" class="small"></div><div class="progress"><div id="progBar"></div></div></div>' +
      '<div class="toolbar"><input type="search" id="q" placeholder="' + esc(t('search')) + '" value="' + esc(filters.q) + '">' +
      '<select id="dom">' + opts + '</select></div>' +
      '<div class="row small" style="margin-bottom:10px">' +
      '<label><input type="checkbox" id="onlyOpen"' + (filters.onlyOpen ? ' checked' : '') + '> ' + t('onlyOpen') + '</label>' +
      '<label><input type="checkbox" id="showAll"' + (filters.showAll ? ' checked' : '') + '> ' + t('showAll') + '</label></div>' +
      '<div id="list"></div>';
    $('#q', el).addEventListener('input', function (e) { filters.q = e.target.value; renderList(); });
    $('#dom', el).addEventListener('change', function (e) { filters.domain = e.target.value; renderList(); });
    $('#onlyOpen', el).addEventListener('change', function (e) { filters.onlyOpen = e.target.checked; renderList(); });
    $('#showAll', el).addEventListener('change', function (e) { filters.showAll = e.target.checked; renderList(); });
    renderList();
  }
  function matches(c) {
    var level = lvl();
    if (!filters.showAll && !applies(c, level)) return false;
    if (filters.domain && SUB[c.sub].domain !== filters.domain) return false;
    if (filters.onlyOpen && (state.answers[c.id] || {}).status) return false;
    var q = filters.q.trim().toLowerCase();
    if (!q) return true;
    var hay = [c.id, c.en, c.ar, SUB[c.sub].en, SUB[c.sub].ar].concat(
      Object.keys(c.map).map(function (k) { return c.map[k].join(' '); })).join(' ').toLowerCase();
    return q.split(/\s+/).every(function (w) { return hay.indexOf(w) !== -1; });
  }
  function renderList() {
    var list = $('#list'), html = '', active = filters.q || filters.onlyOpen || filters.domain;
    D.subdomains.forEach(function (s) {
      var cs = D.controls.filter(function (c) { return c.sub === s.id && matches(c); });
      if (!cs.length) return;
      html += '<details class="sub" data-sub="' + s.id + '"' + (active ? ' open' : '') + '><summary><span><span class="ltr">' + s.id + '</span> · ' +
        esc(name(s)) + '</span><span class="count" data-count="' + s.id + '"></span></summary>' +
        '<div class="evidence-hint"><strong>' + t('exampleEvidence') + ':</strong> ' +
        esc(state.lang === 'ar' ? s.evidence_ar : s.evidence_en) + '</div>' +
        cs.map(cardHtml).join('') + '</details>';
    });
    list.innerHTML = html || '<div class="empty">' + t('noMatch') + '</div>';
    bindCards(list);
    updateProgress();
  }
  function cardHtml(c) {
    var a = state.answers[c.id] || {}, level = lvl(), ap = applies(c, level);
    var btns = ORDER.map(function (k) {
      return '<button type="button" data-s="' + k + '" aria-pressed="' + (a.status === k) + '">' + esc(statusName(k)) + '</button>';
    }).join('');
    var maps = Object.keys(c.map).map(function (k) {
      return '<div><strong>' + esc(D.mappingLabels[k]) + ':</strong> ' + esc(c.map[k].join(', ')) + '</div>';
    }).join('');
    var filled = !!(a.evidence || a.owner || a.target || a.notes), open = false;
    return '<div class="ctrl' + (ap ? '' : ' na-level') + '" data-id="' + c.id + '">' +
      '<div class="head"><span class="cid">' + c.id + '</span><span class="title">' + esc(name(c)) +
      (c.kind === 'main' ? '<span class="badge">' + (state.lang === 'ar' ? 'رئيسي' : 'Main') + '</span>' : '') +
      '<span class="badge">' + (ap ? t('required', { m: c.max }) : t('notRequired')) + '</span></span></div>' +
      (c.parent ? '<div class="muted small">' + t('parentNote') + '</div>' : '') +
      '<div class="statuses">' + btns + '<button type="button" class="clear" data-s="">' + t('clear') + '</button>' +
      '<button type="button" class="more" aria-expanded="' + open + '">' + t('details') + (filled ? ' ✓' : '') + '</button></div>' +
      '<div class="more-box"' + (open ? '' : ' hidden') + '>' +
      '<label class="field wide"><span>' + t('evidence') + '</span><textarea data-f="evidence">' + esc(a.evidence) + '</textarea></label>' +
      '<label class="field"><span>' + t('owner') + '</span><input type="text" data-f="owner" value="' + esc(a.owner) + '"></label>' +
      '<label class="field"><span>' + t('target') + '</span><input type="date" data-f="target" value="' + esc(a.target) + '"></label>' +
      '<label class="field wide"><span>' + t('notes') + '</span><textarea data-f="notes">' + esc(a.notes) + '</textarea></label>' +
      (maps ? '<div class="maps wide"><div><strong>' + t('related') + '</strong></div>' + maps + '</div>' : '') +
      '</div></div>';
  }
  function bindCards(root) {
    $$('.ctrl', root).forEach(function (card) {
      var id = card.dataset.id;
      $$('.statuses button[data-s]', card).forEach(function (b) {
        b.addEventListener('click', function () {
          var a = answer(id);
          if (b.dataset.s) a.status = b.dataset.s; else delete a.status;
          $$('.statuses button[data-s]', card).forEach(function (x) {
            x.setAttribute('aria-pressed', String(!!x.dataset.s && x.dataset.s === a.status));
          });
          save(); updateProgress();
        });
      });
      $('.more', card).addEventListener('click', function (e) {
        var box = $('.more-box', card); box.hidden = !box.hidden; e.target.setAttribute('aria-expanded', String(!box.hidden));
      });
      $$('[data-f]', card).forEach(function (i) {
        i.addEventListener('input', function () { answer(id)[i.dataset.f] = i.value; save(); });
      });
    });
  }
  function updateProgress() {
    var r = compute();
    var pt = $('#progText'); if (!pt) return;
    pt.textContent = t('progress', { a: r.all.assessed, n: r.all.applicable, p: pct(r.all.progress) });
    $('#progBar').style.width = Math.round((r.all.progress || 0) * 100) + '%';
    $$('[data-count]').forEach(function (el) {
      var s = r.sub[el.dataset.count]; el.textContent = s.assessed + '/' + s.applicable;
    });
  }

  // ------------------------------------------------------------ report
  function gapRows() {
    var level = lvl();
    return D.controls.filter(function (c) {
      var st = (state.answers[c.id] || {}).status;
      return applies(c, level) && (st === 'partial' || st === 'not_implemented');
    });
  }
  function ctrlName(c) {
    return esc(name(c)) + (state.bothLangs ? '<span class="second">' + esc(other(c)) + '</span>' : '');
  }
  function sumRow(id, label, s, second) {
    return '<tr><td class="n">' + id + '</td><td>' + esc(label) + (state.bothLangs && second ? '<span class="second">' + esc(second) + '</span>' : '') +
      '</td><td class="n">' + s.applicable + '</td><td class="n">' + s.implemented + '</td><td class="n">' + s.partial +
      '</td><td class="n">' + s.not_implemented + '</td><td class="n">' + s.na + '</td><td class="n">' + s.notAssessed +
      '</td><td class="n"><strong>' + pct(s.compliance) + '</strong></td><td><div class="bar"><div style="width:' +
      Math.round((s.compliance || 0) * 100) + '%"></div></div></td></tr>';
  }
  function sumHead(first) {
    return '<tr><th>' + t('id') + '</th><th>' + first + '</th><th>' + t('applies') + '</th><th>' + t('implemented') +
      '</th><th>' + t('partial') + '</th><th>' + t('notImpl') + '</th><th>' + t('na') + '</th><th>' + t('notAssessed') +
      '</th><th>' + t('compliance') + '</th><th></th></tr>';
  }
  function renderReport() {
    var el = $('#tab-report');
    if (lvl() == null) {
      el.innerHTML = '<div class="card notice">' + t('chooseLevelFirst') + '</div>';
      return;
    }
    var r = compute(), s = state.setup, allGaps = gapRows();
    var base = allGaps.filter(function (c) { return c.max === 3; });
    var gaps = state.baselineOnly ? base : allGaps;
    var info = [[t('reportFor'), [s.organization, s.site].filter(Boolean).join(' · ')], [t('levelLabel'), s.level],
      [t('assessorLabel'), s.assessor], [t('dateLabel'), s.date]].filter(function (x) { return x[1]; })
      .map(function (x) { return '<div><span class="muted">' + esc(x[0]) + ':</span> <strong><bdi>' + esc(x[1]) + '</bdi></strong></div>'; }).join('');
    var html = '<div class="row report-actions" style="margin-bottom:12px">' +
      '<button type="button" class="btn" id="printBtn">' + t('print') + '</button>' +
      '<button type="button" class="ghost" id="csvBtn">' + t('csv') + '</button>' +
      '<button type="button" class="ghost" id="backupBtn">' + t('backup') + '</button>' +
      '<label class="small"><input type="checkbox" id="both"' + (state.bothLangs ? ' checked' : '') + '> ' + t('bothLangs') + '</label></div>' +
      '<div class="card"><h2>' + t('reportTitle') + ' · OTCC-1:2022</h2>' + info +
      '<p class="muted small">' + t('disclaimer') + '</p></div>' +
      '<div class="kpis">' +
      kpi(pct(r.all.compliance), t('compliance')) + kpi(r.all.gaps, t('gaps')) +
      kpi(r.all.implemented + ' / ' + r.all.applicable, t('implemented')) + kpi(r.all.notAssessed, t('notAssessed')) + '</div>';
    var showBase = base.length > 0 && base.length < allGaps.length; // at Level 3 every control is baseline
    if (showBase) html += '<div class="notice ok">' + t('baselineTip', { n: base.length, g: allGaps.length }) + '</div>';
    if (r.all.notAssessed) html += '<div class="notice">' + t('notAssessedWarn', { n: r.all.notAssessed }) + '</div>';
    if (r.all.na) html += '<div class="notice">' + t('naWarn', { n: r.all.na }) + '</div>';
    html += '<div class="card"><h3>' + t('byDomain') + '</h3><div class="tablewrap"><table>' + sumHead(t('domain')) +
      D.domains.map(function (d) { return sumRow(d.id, name(d), r.dom[d.id], other(d)); }).join('') +
      '</table></div><p class="muted small">' + t('formula') + '</p></div>';
    html += '<div class="card"><div class="row" style="justify-content:space-between"><h3>' + t('gapList') + ' (' + gaps.length + ')</h3>' +
      (showBase || state.baselineOnly ? '<label class="small report-actions"><input type="checkbox" id="baseOnly"' + (state.baselineOnly ? ' checked' : '') + '> ' + t('baselineOnly') + '</label>' : '') + '</div>';
    if (!gaps.length) html += '<div class="empty">' + t('noGaps') + '</div>';
    else {
      html += '<div class="tablewrap"><table><tr><th>' + t('id') + '</th><th>' + t('control') + '</th><th>' + t('status') + '</th><th>' + t('owner') +
        '</th><th>' + t('target') + '</th><th>' + t('evidence') + '</th></tr>';
      var lastSub = null;
      gaps.forEach(function (c) {
        var a = state.answers[c.id];
        if (c.sub !== lastSub) {
          lastSub = c.sub;
          html += '<tr><td colspan="6"><strong><span class="ltr">' + c.sub + '</span> · ' + esc(name(SUB[c.sub])) + '</strong></td></tr>';
        }
        html += '<tr><td class="n">' + c.id + (c.max === 3 ? '<span class="second">' + t('baseline') + '</span>' : '') + '</td><td>' + ctrlName(c) + '</td><td><span class="pill ' + a.status + '">' +
          esc(statusName(a.status)) + '</span></td><td>' + esc(a.owner) + '</td><td class="n">' + esc(a.target) +
          '</td><td>' + esc(a.evidence) + '</td></tr>';
      });
      html += '</table></div>';
    }
    html += '</div><div class="card"><h3>' + t('bySub') + '</h3><div class="tablewrap"><table>' + sumHead(t('subdomain')) +
      D.subdomains.filter(function (x) { return r.sub[x.id].applicable; })
        .map(function (x) { return sumRow(x.id, name(x), r.sub[x.id], other(x)); }).join('') + '</table></div></div>';
    el.innerHTML = html;
    $('#printBtn', el).addEventListener('click', function () { window.print(); });
    $('#csvBtn', el).addEventListener('click', downloadCsv);
    $('#backupBtn', el).addEventListener('click', downloadBackup);
    $('#both', el).addEventListener('change', function (e) { state.bothLangs = e.target.checked; save(); renderReport(); });
    if ($('#baseOnly', el)) $('#baseOnly', el).addEventListener('change', function (e) { state.baselineOnly = e.target.checked; save(); renderReport(); });
    function kpi(v, l) { return '<div class="kpi"><div class="v"><span class="ltr">' + esc(v) + '</span></div><div class="l">' + esc(l) + '</div></div>'; }
  }

  // ------------------------------------------------------------ help
  function renderHelp() {
    var meaning = ORDER.map(function (k) {
      return '<li><strong>' + esc(statusName(k)) + ':</strong> ' + t('m_' + k) + '</li>';
    }).join('');
    $('#tab-help').innerHTML = '<div class="card"><h2>' + t('helpTitle') + '</h2><ol>' +
      [1, 2, 3, 4, 5].map(function (n) { return '<li>' + t('help' + n) + '</li>'; }).join('') + '</ol>' +
      '<h3>' + t('statusMeaning') + '</h3><ul>' + meaning + '</ul></div>' +
      '<div class="card"><h3>' + t('glossary') + '</h3><dl class="gloss">' + D.glossary.map(function (g) {
        return '<dt>' + esc(g.term) + '</dt><dd>' + esc(state.lang === 'ar' ? g.ar : g.en) + '</dd>';
      }).join('') + '</dl></div>';
  }

  // ------------------------------------------------------------ files
  function download(name, text, type) {
    var blob = new Blob([text], { type: type });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
  }
  function stamp() { return (state.setup.date || new Date().toISOString().slice(0, 10)); }
  function backupObject() {
    return { format: 'otcc-assessment-kit', version: 1, setup: state.setup, answers: state.answers };
  }
  function downloadBackup() {
    download('otcc-assessment-' + stamp() + '.json', JSON.stringify(backupObject(), null, 1), 'application/json');
  }
  function csvCell(v) {
    var s = String(v == null ? '' : v);
    if (/^[=+\-@\t\r]/.test(s)) s = "'" + s; // keep spreadsheet apps from running it as a formula
    return '"' + s.replace(/"/g, '""') + '"';
  }
  function csvText() {
    var level = lvl();
    var head = ['ID', 'Domain', 'Subdomain', 'Control (EN)', 'الضابط (AR)', 'Required for levels 1 to',
      'Status', 'الحالة', 'Gap', 'Evidence', 'Owner', 'Target date', 'Notes'];
    var lines = [head.map(csvCell).join(',')];
    D.controls.forEach(function (c) {
      if (!applies(c, level)) return;
      var a = state.answers[c.id] || {}, st = a.status;
      var dom = D.domains.filter(function (d) { return d.id === SUB[c.sub].domain; })[0];
      lines.push([c.id, dom.id + ' ' + dom.en, c.sub + ' ' + SUB[c.sub].en, c.en, c.ar, c.max,
        st ? D.statuses[st].en : 'Not assessed', st ? D.statuses[st].ar : 'لم يُقيّم',
        (st === 'partial' || st === 'not_implemented') ? 'Yes' : '', a.evidence, a.owner, a.target, a.notes].map(csvCell).join(','));
    });
    return '\ufeff' + lines.join('\r\n') + '\r\n';
  }
  window.__otccCsv = csvText;
  function downloadCsv() { download('otcc-gap-report-' + stamp() + '.csv', csvText(), 'text/csv;charset=utf-8'); }

  function loadBackup(obj) {
    if (!obj || obj.format !== 'otcc-assessment-kit' || !obj.answers) throw new Error('not an otcc-assessment-kit file');
    var setup = obj.setup || {}, answers = {}, n = 0;
    Object.keys(obj.answers).forEach(function (id) {
      if (!CTRL[id]) return;
      var a = obj.answers[id], clean = {};
      if (a.status && D.statuses[a.status]) clean.status = a.status;
      ['evidence', 'owner', 'notes'].forEach(function (k) { if (a[k]) clean[k] = String(a[k]); });
      if (a.target && /^\d{4}-\d{2}-\d{2}$/.test(a.target)) clean.target = a.target;
      if (Object.keys(clean).length) { answers[id] = clean; n++; }
    });
    var level = Number(setup.level);
    state.setup = {
      organization: String(setup.organization || ''), site: String(setup.site || ''),
      level: [1, 2, 3].indexOf(level) >= 0 ? level : null, assessor: String(setup.assessor || ''),
      date: /^\d{4}-\d{2}-\d{2}$/.test(setup.date || '') ? setup.date : ''
    };
    state.answers = answers;
    save(); renderAll();
    return n;
  }
  window.__otccLoad = loadBackup;

  // ---- reading the filled Excel workbook (.xlsx is a zip of XML files)
  function readStream(stream) {
    var reader = stream.getReader(), chunks = [], len = 0;
    return (function pump() {
      return reader.read().then(function (r) {
        if (r.done) {
          var out = new Uint8Array(len), o = 0;
          chunks.forEach(function (c) { out.set(c, o); o += c.length; });
          return out;
        }
        chunks.push(r.value); len += r.value.length; return pump();
      });
    })();
  }
  function inflate(bytes) {
    if (typeof DecompressionStream === 'undefined') return Promise.reject(new Error('this browser cannot open .xlsx files; use a current Chrome, Edge, Firefox or Safari'));
    var src = new ReadableStream({ start: function (c) { c.enqueue(bytes); c.close(); } });
    return readStream(src.pipeThrough(new DecompressionStream('deflate-raw')));
  }
  function unzip(buf) {
    var dv = new DataView(buf), i = buf.byteLength - 22;
    while (i >= 0 && dv.getUint32(i, true) !== 0x06054b50) i--;
    if (i < 0) throw new Error('not a zip / xlsx file');
    var count = dv.getUint16(i + 10, true), off = dv.getUint32(i + 16, true), files = {};
    var dec = new TextDecoder('utf-8');
    for (var k = 0; k < count; k++) {
      if (dv.getUint32(off, true) !== 0x02014b50) throw new Error('damaged xlsx file');
      var method = dv.getUint16(off + 10, true), csize = dv.getUint32(off + 20, true);
      var nlen = dv.getUint16(off + 28, true), elen = dv.getUint16(off + 30, true), clen = dv.getUint16(off + 32, true);
      var lho = dv.getUint32(off + 42, true);
      var fname = dec.decode(new Uint8Array(buf, off + 46, nlen));
      files[fname] = { method: method, csize: csize, lho: lho };
      off += 46 + nlen + elen + clen;
    }
    return function read(fname) {
      var f = files[fname];
      if (!f) return Promise.resolve(null);
      var start = f.lho + 30 + dv.getUint16(f.lho + 26, true) + dv.getUint16(f.lho + 28, true);
      var data = new Uint8Array(buf, start, f.csize);
      var p = f.method === 0 ? Promise.resolve(data) : f.method === 8 ? inflate(data) : Promise.reject(new Error('unsupported compression'));
      return p.then(function (b) { return new DOMParser().parseFromString(dec.decode(b), 'application/xml'); });
    };
  }
  function els(node, tag) { return Array.prototype.slice.call(node.getElementsByTagNameNS('*', tag)); }
  function textOf(node) {
    return els(node, 't').filter(function (x) { return !(x.parentNode && x.parentNode.localName === 'rPh'); })
      .map(function (x) { return x.textContent; }).join('');
  }
  function readSheet(doc, shared) {
    var cells = {};
    els(doc, 'c').forEach(function (c) {
      var ref = c.getAttribute('r'), typ = c.getAttribute('t'), v = els(c, 'v')[0], val = null;
      if (typ === 's' && v) val = shared[Number(v.textContent)];
      else if (typ === 'inlineStr') val = textOf(c);
      else if (v) val = (typ === 'str' || typ === 'e' || typ === 'b') ? v.textContent : Number(v.textContent);
      if (val !== null && val !== '') cells[ref] = val;
    });
    return cells;
  }
  function matchStatus(v) {
    if (v == null) return null;
    var s = String(v).trim(), low = s.toLowerCase(), hit = null;
    ORDER.forEach(function (k) { if (D.statuses[k].label === s) hit = k; });
    if (hit) return hit;
    if (low.indexOf('not applicable') === 0 || s.indexOf('لا ينطبق') >= 0) return 'na';
    if (low.indexOf('not implemented') === 0 || s.indexOf('غير مطبق') >= 0) return 'not_implemented';
    if (low.indexOf('partial') === 0 || s.indexOf('جزئ') >= 0) return 'partial';
    if (low.indexOf('implemented') === 0 || s.indexOf('مطبق') >= 0) return 'implemented';
    return null;
  }
  function serialToIso(v) {
    if (typeof v === 'number' && v > 20000 && v < 80000) return new Date(Date.UTC(1899, 11, 30) + Math.round(v) * 864e5).toISOString().slice(0, 10);
    if (typeof v === 'string' && /^\d{4}-\d{2}-\d{2}/.test(v)) return v.slice(0, 10);
    return '';
  }
  function importXlsx(buf) {
    var read = unzip(buf), shared = [], rels = {}, sheets = {};
    return read('xl/sharedStrings.xml').then(function (doc) {
      if (doc) shared = els(doc, 'si').map(textOf);
      return read('xl/_rels/workbook.xml.rels');
    }).then(function (doc) {
      els(doc, 'Relationship').forEach(function (r) {
        var tg = r.getAttribute('Target');
        rels[r.getAttribute('Id')] = tg.charAt(0) === '/' ? tg.slice(1) : 'xl/' + tg;
      });
      return read('xl/workbook.xml');
    }).then(function (doc) {
      els(doc, 'sheet').forEach(function (s) {
        var rid = s.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships', 'id') || s.getAttribute('r:id');
        sheets[s.getAttribute('name')] = rels[rid];
      });
      if (!sheets.Assessment) throw new Error('no "Assessment" sheet; use the workbook from this kit');
      return Promise.all([read(sheets.Assessment), sheets.Start ? read(sheets.Start) : null]);
    }).then(function (docs) {
      var a = readSheet(docs[0], shared), st = docs[1] ? readSheet(docs[1], shared) : {};
      var colOf = { id: 'A', status: 'E', evidence: 'F', owner: 'G', target: 'H', notes: 'I' };
      var heads = { id: /^ID/, status: /^Status/, evidence: /^Evidence/, owner: /^Owner/, target: /^Target/, notes: /^Notes/ };
      Object.keys(a).forEach(function (ref) {
        var m = /^([A-Z]+)1$/.exec(ref);
        if (!m) return;
        Object.keys(heads).forEach(function (k) { if (heads[k].test(String(a[ref]))) colOf[k] = m[1]; });
      });
      var answers = {}, row;
      for (row = 2; row < 1000; row++) {
        var id = a[colOf.id + row];
        if (id == null) { if (row > 400) break; continue; }
        id = String(id).trim();
        if (!CTRL[id]) continue;
        var ans = {}, s = matchStatus(a[colOf.status + row]);
        if (s) ans.status = s;
        ['evidence', 'owner', 'notes'].forEach(function (k) { if (a[colOf[k] + row] != null) ans[k] = String(a[colOf[k] + row]); });
        var tgt = serialToIso(a[colOf.target + row]);
        if (tgt) ans.target = tgt;
        answers[id] = ans;
      }
      return {
        format: 'otcc-assessment-kit', version: 1, answers: answers,
        setup: { organization: st.C4 || '', site: st.C5 || '', level: st.C6, assessor: st.C7 || '', date: serialToIso(st.C8) }
      };
    });
  }
  window.__otccImportXlsx = importXlsx;

  function handleFile(file) {
    var isX = /\.xlsx$/i.test(file.name);
    var fr = new FileReader();
    fr.onload = function () {
      var p = isX ? importXlsx(fr.result) : Promise.resolve(JSON.parse(fr.result));
      p.then(function (obj) {
        var n = loadBackup(obj); toast(t('imported', { n: n })); showTab(state.setup.level ? 'report' : 'setup');
      }).catch(function (e) { toast(t('importFail', { e: e.message })); });
    };
    fr.onerror = function () { toast(t('importFail', { e: 'read error' })); };
    if (isX) fr.readAsArrayBuffer(file); else fr.readAsText(file);
  }

  // ------------------------------------------------------------ start
  $('#lang').addEventListener('click', function () {
    state.lang = state.lang === 'ar' ? 'en' : 'ar'; save(); renderAll();
  });
  $$('.tabs button').forEach(function (b) { b.addEventListener('click', function () { showTab(b.dataset.tab); }); });
  $('#importFile').addEventListener('change', function (e) {
    if (e.target.files[0]) handleFile(e.target.files[0]);
    e.target.value = '';
  });
  window.addEventListener('beforeprint', function () { if (lvl() != null) renderReport(); });
  renderAll();
})();
