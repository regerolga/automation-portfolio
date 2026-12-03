// Runs the Apps Script sources in a Node VM with a minimal mock of the Apps Script services.
// Usage: node tests/run.js
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');

// ---- minimal Apps Script mocks ----
function makeSheet(name) {
  const cells = [];
  const sheet = {
    name, cells, rules: [], frozen: 0,
    clear() { cells.length = 0; },
    getRange(r, c, h = 1, w = 1) {
      const range = {
        setValues(vals) {
          assert.strictEqual(vals.length, h, `rows mismatch in ${name}`);
          vals.forEach((row, i) => { assert.strictEqual(row.length, w, `cols mismatch in ${name}`); cells[r - 1 + i] = cells[r - 1 + i] || []; row.forEach((v, j) => (cells[r - 1 + i][c - 1 + j] = v)); });
          return range;
        },
        setFontWeight() { return range; }, setFontSize() { return range; }, setBackground() { return range; },
      };
      return range;
    },
    getDataRange() { return { getValues: () => cells.map(row => (row || []).slice()) }; },
    appendRow(row) { cells.push(row); },
    getLastRow() { return cells.length; },
    setConditionalFormatRules(r) { sheet.rules = r; },
    setFrozenRows(n) { sheet.frozen = n; },
  };
  return sheet;
}
const sheets = {};
const props = {};
const mails = [];
const ruleBuilder = () => { const b = { whenNumberGreaterThan: () => b, whenNumberLessThan: () => b, setFontColor: () => b, setRanges: () => b, build: () => ({}) }; return b; };
const ctx = {
  console,
  SpreadsheetApp: {
    getActive: () => ({ getSheetByName: n => sheets[n] || null, insertSheet: n => (sheets[n] = makeSheet(n)), toast() {} }),
    newConditionalFormatRule: ruleBuilder,
  },
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => props[k] || null, setProperty: (k, v) => (props[k] = v) }) },
  LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock() {} }) },
  Session: { getScriptTimeZone: () => 'UTC' },
  Utilities: { formatDate: () => '2026-11-26' },
  MailApp: { sendEmail: (to, subject, body) => mails.push({ to, subject, body }) },
};
vm.createContext(ctx);
for (const f of ['Config.gs', 'Core.gs', 'SampleData.gs', 'Watchdog.gs']) {
  vm.runInContext(fs.readFileSync(path.join(__dirname, '..', 'src', f), 'utf8'), ctx, { filename: f });
}
const g = expr => vm.runInContext(expr, ctx);
let passed = 0;
const test = (name, fn) => { fn(); passed++; console.log('ok -', name); };

// ---- helpers ----
test('addMonths_ crosses year boundaries', () => {
  assert.strictEqual(g("addMonths_('2026-01', -1)"), '2025-12');
  assert.strictEqual(g("addMonths_('2026-11', 3)"), '2027-02');
  assert.strictEqual(g("addMonths_('2026-03', -14)"), '2025-01');
});
test('median_ ignores nulls, handles even counts', () => {
  assert.strictEqual(g('median_([3, null, 1, 2])'), 2);
  assert.strictEqual(g('median_([4, 1, 3, 2])'), 2.5);
  assert.strictEqual(g('median_([null])'), null);
});
test('parseName_ needs the exact number of tokens', () => {
  assert.strictEqual(g("parseName_('DE_202606_SpeedProof_video_BookDemo', CONFIG.AD_FIELDS, '_').concept"), 'SpeedProof');
  assert.strictEqual(g("parseName_('copy of DE campaign', CONFIG.CAMPAIGN_FIELDS, '_')"), null);
  assert.strictEqual(g("parseName_('DE__leads_bofu', CONFIG.CAMPAIGN_FIELDS, '_')"), null);
});

// ---- normalisation ----
test('normalizeRows_: country from the name, conflicts, unmeasured and non-lead spend', () => {
  ctx.__raw = [
    { date: '2026-10-05', campaign_name: 'DE_core_leads_bofu', ad_name: 'DE_202610_A_video_X', country: '', spend: 100, leads: 10, qualified: 4 },
    { date: '2026-10-05', campaign_name: 'DE_core_leads_bofu', ad_name: 'DE_202610_A_video_X', country: 'AT', spend: 50, leads: 5, qualified: 2 },
    { date: '2026-10-05', campaign_name: 'DE_core_leads_bofu', ad_name: 'DE_202610_A_video_X', country: 'DE', spend: 70, leads: 3, qualified: '' },
    { date: '2026-10-05', campaign_name: 'DE_core_reach_tofu', ad_name: 'DE_202610_Film_video_X', country: 'DE', spend: 40, leads: '', qualified: '' },
    { date: '2026-10-05', campaign_name: 'copy of DE campaign', ad_name: 'new ad', country: 'DE', spend: 9, leads: 1, qualified: 0 },
  ];
  const r = g('normalizeRows_(__raw, CONFIG)');
  assert.strictEqual(r.rows.length, 2);
  assert.ok(r.rows.every(x => x.market === 'DE' && x.month === '2026-10'));
  const q = r.quality;
  assert.strictEqual(q.country_filled_from_name, 1);
  assert.strictEqual(q.country_conflicts, 1);
  assert.strictEqual(q.lead_rows_without_result, 1);
  assert.strictEqual(q.unmeasured_spend, 70);
  assert.strictEqual(q.non_lead_spend, 40);
  assert.strictEqual(q.unparsed_spend, 9);
  assert.strictEqual(q.total_spend, 269);
});

// ---- control logic on hand-made cells ----
// Market X: reference cells cost 10 per qualified. Cell "Bad" costs 25 (2.5×).
function cell(month, market, concept, spend, qualified) { return { month, market, concept, spend, leads: 0, qualified, cpq: qualified ? spend / qualified : null }; }
ctx.__cells = [
  cell('2026-10', 'X', 'A', 300, 30), cell('2026-10', 'X', 'B', 300, 30), cell('2026-10', 'X', 'Bad', 500, 20),
  cell('2026-11', 'X', 'A', 300, 30), cell('2026-11', 'X', 'B', 330, 30), cell('2026-11', 'X', 'Bad', 500, 20),
  cell('2026-11', 'X', 'New', 60, 2), cell('2026-11', 'X', 'Dead', 400, 0),
  // Market Y is 5× more expensive; its cells must not look bad next to X.
  cell('2026-11', 'Y', 'A', 1500, 30), cell('2026-11', 'Y', 'B', 1650, 30),
];
test('marketReference_ is the rolling median of the market\'s own cells', () => {
  assert.strictEqual(g("marketReference_(__cells, 'X', '2026-11', CONFIG)"), 10.5); // [10,10,25,10,11,25] → 10.5
  assert.strictEqual(g("marketReference_(__cells, 'Y', '2026-11', CONFIG)"), 52.5);
});
test('dailyControl_: over / learning / ok, repeat flag and money above market', () => {
  const c = g("dailyControl_(__cells, '2026-11', CONFIG)");
  const by = k => c.find(r => r.market + r.concept === k);
  assert.strictEqual(by('XBad').status, 'over');
  assert.strictEqual(by('XBad').repeat, true);
  assert.strictEqual(by('XBad').paid_above_market, 290); // 500 − 20 × 10.5
  assert.strictEqual(by('XNew').status, 'learning');  // 60 < 20 × 10.5
  assert.strictEqual(by('XDead').status, 'over');     // judged on volume, bought nothing
  assert.strictEqual(by('XDead').paid_above_market, 400);
  assert.strictEqual(by('XA').status, 'ok');
  assert.strictEqual(by('YA').status, 'ok');          // expensive market, fine against itself
  assert.strictEqual(c[0].status, 'over');            // sorted by severity first
  assert.strictEqual(c[0].paid_above_market, 400);    // then by money
});
test('conceptChoice_: per-market pick from closed months, global best vs local winners', () => {
  ctx.__cc = [
    cell('2026-10', 'X', 'A', 400, 40), cell('2026-10', 'X', 'B', 400, 20),
    cell('2026-10', 'Y', 'A', 1000, 25), cell('2026-10', 'Y', 'B', 1000, 40),
    cell('2026-11', 'X', 'B', 9999, 999), // current month: ignored
  ];
  const ch = g("conceptChoice_(__cc, '2026-11', CONFIG)");
  assert.strictEqual(ch.from, '2026-08');
  assert.strictEqual(ch.to, '2026-10');
  assert.strictEqual(ch.globalBest, 'A');        // 1400/65 vs B 1400/60
  assert.strictEqual(ch.perMarket.X.pick, 'A');
  assert.strictEqual(ch.perMarket.Y.pick, 'B');  // the global best loses locally
  assert.strictEqual(ch.globalBestRanIn, 2);
  assert.strictEqual(ch.globalBestWonIn, 1);
  assert.strictEqual(ch.perMarket.X.spread, 2);
});
test('alertSummary_ is null when nothing is over', () => {
  assert.strictEqual(g("alertSummary_([{status:'ok'}])"), null);
});

// ---- sample data ----
test('sample data is deterministic and contains the planted defects', () => {
  const a = JSON.stringify(g("generateSampleRaw_('2026-11-26', 6)"));
  assert.strictEqual(a, JSON.stringify(g("generateSampleRaw_('2026-11-26', 6)")));
  const q = g("normalizeRows_(generateSampleRaw_('2026-11-26', 6), CONFIG).quality");
  assert.ok(q.country_filled_from_name > 0 && q.country_conflicts === 2 && q.unmeasured_spend > 0 && q.unparsed_spend > 0 && q.non_lead_spend > 0);
});

// ---- end-to-end with mocked sheets ----
test('loadSampleData renders every tab, flags the planted cell, e-mails only when set', () => {
  g('loadSampleData()');
  for (const name of ['RAW_ADS', 'CONTROL', 'CONCEPT_CHOICE', 'DATA_QUALITY', 'DECISION_LOG', 'RUN_LOG']) assert.ok(sheets[name], 'missing sheet ' + name);
  const log = sheets.RUN_LOG.cells;
  assert.strictEqual(log[log.length - 1][2], 'ok');
  const control = sheets.CONTROL.cells;
  const header = control.findIndex(r => r && r[0] === 'market');
  const firstRow = control[header + 1];
  assert.deepStrictEqual([firstRow[0], firstRow[1], firstRow[2], firstRow[3]], ['PL', 'FounderNote', 'over', 'yes']);
  assert.ok(control.slice(header + 1).some(r => r[1] === 'Checklist' && r[2] === 'learning'), 'new concept should be learning');
  assert.strictEqual(mails.length, 0, 'no address set, no e-mail');
  const choice = JSON.stringify(sheets.CONCEPT_CHOICE.cells);
  assert.ok(choice.includes('Globally cheapest concept: SpeedProof'));
  const picks = sheets.CONCEPT_CHOICE.cells.find(r => r && r[0] === 'pick');
  assert.ok(new Set(picks.slice(1)).size > 1, 'local winners should differ between markets');
});
test('re-run keeps the decision log, does not stack rules, e-mails when set', () => {
  sheets.DECISION_LOG.appendRow(['2026-11-26', 'PL', 'FounderNote', 'pause', '2.6× market two months running', 'me']);
  const n = sheets.CONTROL.rules.length;
  props.ALERT_EMAIL = 'someone@example.com';
  g('runWatchdog()');
  assert.strictEqual(sheets.DECISION_LOG.cells.length, 2);
  assert.strictEqual(sheets.CONTROL.rules.length, n);
  assert.strictEqual(mails.length, 1);
  assert.ok(mails[0].body.includes('PL · FounderNote') && mails[0].body.includes('second month in a row'));
});
test('empty RAW fails loudly and is logged', () => {
  sheets.RAW_ADS.clear();
  assert.throws(() => g('runWatchdog()'), /is empty/);
  const log = sheets.RUN_LOG.cells;
  assert.strictEqual(log[log.length - 1][2], 'error');
});

console.log(`\n${passed} tests passed`);
