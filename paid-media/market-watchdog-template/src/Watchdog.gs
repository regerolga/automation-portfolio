/**
 * Sheet I/O: menu, run, rendering. All calculations live in Core.gs.
 *
 * RAW_ADS is filled from outside: a scheduled connector export (Windsor.ai,
 * Supermetrics, the platform's own scheduled report) or a pasted CSV.
 * The script never changes the ad account. It measures and proposes;
 * people decide and write the decision into DECISION_LOG.
 */

const RAW_HEADER = ['date', 'campaign_name', 'ad_name', 'country', 'spend', 'leads', 'qualified'];
const SAMPLE_MONTHS = 6;

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Watchdog')
    .addItem('Run now', 'runWatchdog')
    .addSeparator()
    .addItem('Load sample data', 'loadSampleData')
    .addItem('Set alert e-mail', 'promptAlertEmail')
    .addItem('Install daily trigger', 'installDailyTrigger')
    .addToUi();
}

function promptAlertEmail() {
  const ui = SpreadsheetApp.getUi();
  const res = ui.prompt('Alert e-mail', 'Leave empty to switch e-mails off.', ui.ButtonSet.OK_CANCEL);
  if (res.getSelectedButton() !== ui.Button.OK) return;
  PropertiesService.getScriptProperties().setProperty(CONFIG.ALERT_EMAIL_PROP, res.getResponseText().trim());
}

function installDailyTrigger() {
  ScriptApp.getProjectTriggers()
    .filter(t => t.getHandlerFunction() === 'runWatchdog')
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('runWatchdog').timeBased().everyDays(1).atHour(CONFIG.TRIGGER_HOUR).create();
  SpreadsheetApp.getActive().toast('Daily run at ' + CONFIG.TRIGGER_HOUR + ':00 installed.');
}

function loadSampleData() {
  const asOf = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'yyyy-MM-dd');
  writeRaw_(generateSampleRaw_(asOf, SAMPLE_MONTHS));
  runWatchdog();
}

function runWatchdog() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(30000)) throw new Error('Another run is in progress.');
  const started = new Date();
  try {
    const sheet = SpreadsheetApp.getActive().getSheetByName(CONFIG.SHEETS.RAW);
    if (!sheet) throw new Error('No ' + CONFIG.SHEETS.RAW + ' sheet. Paste an export or load sample data first.');
    const raw = readObjects_(sheet);
    if (!raw.length) throw new Error(CONFIG.SHEETS.RAW + ' is empty.');
    // The data decides what "now" is: an export can lag behind the calendar.
    const asOfMonth = raw.map(r => monthKey_(r.date)).sort().pop();

    const norm = normalizeRows_(raw, CONFIG);
    const cells = buildCells_(norm.rows);
    const control = dailyControl_(cells, asOfMonth, CONFIG);
    const choice = conceptChoice_(cells, asOfMonth, CONFIG);

    renderControl_(control, asOfMonth);
    renderChoice_(choice);
    renderQuality_(norm.quality);
    ensureDecisionLog_();

    const alert = alertSummary_(control);
    if (alert) sendAlert_(alert, asOfMonth);
    logRun_(started, 'ok', raw.length + ' rows, ' + (alert ? alert.count + ' over' : 'nothing over'));
  } catch (e) {
    logRun_(started, 'error', e.message);
    throw e;
  } finally {
    lock.releaseLock();
  }
}

// ---------- rendering ----------

function resetSheet_(name) {
  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheetByName(name) || ss.insertSheet(name);
  sh.clear();
  sh.setConditionalFormatRules([]);
  return sh;
}

function writeBlock_(sh, row, values) {
  if (!values.length) return row;
  sh.getRange(row, 1, values.length, values[0].length).setValues(values);
  return row + values.length;
}

function renderControl_(control, month) {
  const sh = resetSheet_(CONFIG.SHEETS.CONTROL);
  const over = control.filter(r => r.status === 'over');
  const above = over.reduce((s, r) => s + r.paid_above_market, 0);
  let row = writeBlock_(sh, 1, [
    ['Daily control · ' + month + ' to date', '', '', '', '', '', '', '', '', '', ''],
    ['Each market × concept against the rolling median of its own market. Decisions go to ' + CONFIG.SHEETS.DECISIONS + '.', '', '', '', '', '', '', '', '', '', ''],
    ['Over: ' + over.length + ' · paid above market rate: ' + round_(above, 2), '', '', '', '', '', '', '', '', '', ''],
  ]);
  sh.getRange(1, 1).setFontWeight('bold').setFontSize(13);
  row = writeBlock_(sh, row + 1, [['market', 'concept', 'status', 'repeat', 'spend', 'qualified', 'cost per qualified', 'market reference', 'ratio', 'judged from spend', 'paid above market']]);
  sh.getRange(row - 1, 1, 1, 11).setFontWeight('bold').setBackground('#f3f3f3');
  writeBlock_(sh, row, control.map(r => [r.market, r.concept, r.status, r.repeat ? 'yes' : '', r.spend, r.qualified, r.cpq, r.market_ref, r.ratio, r.judge_from_spend, r.paid_above_market]));
  if (control.length) {
    const range = sh.getRange(row, 9, control.length, 1);
    sh.setConditionalFormatRules([
      SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThan(CONFIG.OVER_RATIO - 0.001).setFontColor('#c62828').setRanges([range]).build(),
      SpreadsheetApp.newConditionalFormatRule().whenNumberLessThan(1).setFontColor('#2e7d32').setRanges([range]).build(),
    ]);
  }
  sh.setFrozenRows(row - 1);
}

function renderChoice_(choice) {
  const sh = resetSheet_(CONFIG.SHEETS.CHOICE);
  const w = choice.markets.length + 1;
  const pad = a => a.concat(new Array(Math.max(0, w - a.length)).fill(''));
  let row = writeBlock_(sh, 1, [
    pad(['Concept choice for next month · closed months ' + choice.from + ' to ' + choice.to]),
    pad(['Cell = concept cost per qualified ÷ market median (below 1 is cheaper). Empty = not enough spend to judge.']),
    pad(['Globally cheapest concept: ' + (choice.globalBest || '—') + ' · local winner in ' + choice.globalBestWonIn + ' of ' + choice.globalBestRanIn + ' markets where it had enough volume']),
  ]);
  sh.getRange(1, 1).setFontWeight('bold').setFontSize(13);
  row = writeBlock_(sh, row + 1, [['concept'].concat(choice.markets)]);
  sh.getRange(row - 1, 1, 1, w).setFontWeight('bold').setBackground('#f3f3f3');
  const matrix = choice.concepts.map(c => [c].concat(choice.markets.map(m => {
    const p = choice.perMarket[m].concepts.find(x => x.concept === c);
    return p && p.eligible ? p.ratio : '';
  })));
  const first = row;
  row = writeBlock_(sh, row, matrix);
  row = writeBlock_(sh, row, [
    ['pick'].concat(choice.markets.map(m => choice.perMarket[m].pick || '')),
    ['runner-up'].concat(choice.markets.map(m => choice.perMarket[m].runner_up || '')),
    ['best → worst spread'].concat(choice.markets.map(m => choice.perMarket[m].spread === null ? '' : choice.perMarket[m].spread)),
  ]);
  sh.getRange(row - 3, 1, 1, w).setFontWeight('bold');
  if (matrix.length) {
    const range = sh.getRange(first, 2, matrix.length, choice.markets.length);
    sh.setConditionalFormatRules([
      SpreadsheetApp.newConditionalFormatRule().whenNumberLessThan(1).setFontColor('#2e7d32').setRanges([range]).build(),
      SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThan(CONFIG.OVER_RATIO - 0.001).setFontColor('#c62828').setRanges([range]).build(),
    ]);
  }
}

function renderQuality_(q) {
  const sh = resetSheet_(CONFIG.SHEETS.QUALITY);
  const rows = [
    ['Data quality', ''],
    ['rows in export', q.rows_in],
    ['rows used for cost per qualified', q.rows_used],
    ['total spend', q.total_spend],
    ['country empty → taken from the campaign name', q.country_filled_from_name],
    ['country column disagrees with the name (name wins)', q.country_conflicts],
    ['spend outside lead campaigns (not judged)', q.non_lead_spend],
    ['lead rows with spend but no result', q.lead_rows_without_result],
    ['spend in those rows (left out of every ratio)', q.unmeasured_spend],
    ['spend under names that break the convention', q.unparsed_spend],
    ['names that break the convention', q.unparsed_names.join('\n')],
  ];
  writeBlock_(sh, 1, rows);
  sh.getRange(1, 1).setFontWeight('bold').setFontSize(13);
}

function ensureDecisionLog_() {
  const ss = SpreadsheetApp.getActive();
  if (ss.getSheetByName(CONFIG.SHEETS.DECISIONS)) return;
  const sh = ss.insertSheet(CONFIG.SHEETS.DECISIONS);
  sh.appendRow(['date', 'market', 'concept', 'decision (pause / cut / keep / rebuild)', 'reason', 'who']);
  sh.setFrozenRows(1);
}

function sendAlert_(alert, month) {
  const to = PropertiesService.getScriptProperties().getProperty(CONFIG.ALERT_EMAIL_PROP);
  if (!to) return;
  const body = [
    alert.count + ' market × concept cells cost at least ' + CONFIG.OVER_RATIO + '× their own market in ' + month + '.',
    'Paid above market rate so far: ' + alert.paid_above_market + '.',
    '',
  ].concat(alert.lines).concat(['', 'Nothing was changed in the account. Open the CONTROL tab to decide.']).join('\n');
  MailApp.sendEmail(to, 'Watchdog: ' + alert.count + ' cells over their market in ' + month, body);
}

// ---------- raw I/O ----------

function writeRaw_(rows) {
  const sh = resetSheet_(CONFIG.SHEETS.RAW);
  writeBlock_(sh, 1, [RAW_HEADER].concat(rows.map(r => RAW_HEADER.map(h => (r[h] === undefined ? '' : r[h])))));
  sh.setFrozenRows(1);
}

function readObjects_(sheet) {
  const values = sheet.getDataRange().getValues();
  if (values.length < 2) return [];
  const header = values[0].map(h => String(h).trim());
  return values.slice(1).filter(r => r.some(v => v !== '' && v !== null)).map(r => {
    const o = {};
    header.forEach((h, i) => (o[h] = r[i] instanceof Date ? Utilities.formatDate(r[i], Session.getScriptTimeZone(), 'yyyy-MM-dd') : r[i]));
    return o;
  });
}

function logRun_(started, status, message) {
  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheetByName(CONFIG.SHEETS.LOG) || ss.insertSheet(CONFIG.SHEETS.LOG);
  if (sh.getLastRow() === 0) sh.appendRow(['started', 'seconds', 'status', 'message']);
  sh.appendRow([started.toISOString(), (new Date() - started) / 1000, status, message]);
}
