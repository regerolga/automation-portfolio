/**
 * Pure logic: no Apps Script services here, so everything is unit-tested in Node.
 */

// ---------- small helpers ----------

function monthKey_(date) {
  const s = date instanceof Date ? date.toISOString() : String(date);
  const m = s.match(/^(\d{4})-(\d{2})/);
  if (!m) throw new Error('Bad date: ' + date);
  return m[1] + '-' + m[2];
}

function addMonths_(mk, n) {
  const y = Number(mk.slice(0, 4)), m = Number(mk.slice(5, 7)) - 1 + n;
  const yy = y + Math.floor(m / 12), mm = ((m % 12) + 12) % 12;
  return yy + '-' + String(mm + 1).padStart(2, '0');
}

function median_(values) {
  const v = values.filter(x => typeof x === 'number' && isFinite(x)).sort((a, b) => a - b);
  if (!v.length) return null;
  const mid = Math.floor(v.length / 2);
  return v.length % 2 ? v[mid] : (v[mid - 1] + v[mid]) / 2;
}

function num_(v) {
  if (v === '' || v === null || v === undefined) return null;
  const n = Number(v);
  return isFinite(n) ? n : null;
}

function round_(v, d) {
  if (v === null || !isFinite(v)) return null;
  const f = Math.pow(10, d || 0);
  return Math.round(v * f) / f;
}

function parseName_(name, fields, sep) {
  const parts = String(name || '').trim().split(sep);
  if (parts.length !== fields.length || parts.some(p => p === '')) return null;
  const out = {};
  fields.forEach((f, i) => (out[f] = parts[i]));
  return out;
}

// ---------- normalisation and data quality ----------

/**
 * Turns raw export rows into analysis rows and counts what was wrong with the input.
 * Country comes from the naming convention when the country column is empty;
 * if both exist and disagree, the name wins and the conflict is counted.
 */
function normalizeRows_(raw, cfg) {
  const q = {
    rows_in: raw.length, rows_used: 0, total_spend: 0,
    country_filled_from_name: 0, country_conflicts: 0,
    unparsed_names: [], unparsed_spend: 0,
    non_lead_spend: 0, lead_rows_without_result: 0, unmeasured_spend: 0,
  };
  const unknown = cfg.UNKNOWN_COUNTRY.map(s => s.toLowerCase());
  const rows = [];
  raw.forEach(r => {
    const spend = num_(r.spend) || 0;
    q.total_spend += spend;
    const c = parseName_(r.campaign_name, cfg.CAMPAIGN_FIELDS, cfg.SEPARATOR);
    const a = parseName_(r.ad_name, cfg.AD_FIELDS, cfg.SEPARATOR);
    if (!c || !a) {
      if (q.unparsed_names.indexOf(r.campaign_name + ' / ' + r.ad_name) < 0) q.unparsed_names.push(r.campaign_name + ' / ' + r.ad_name);
      q.unparsed_spend += spend;
      return;
    }
    const country = String(r.country || '').trim();
    if (unknown.indexOf(country.toLowerCase()) >= 0) q.country_filled_from_name++;
    else if (country.toUpperCase() !== c.market.toUpperCase()) q.country_conflicts++;
    if (cfg.LEAD_OBJECTIVES.indexOf(c.objective) < 0) { q.non_lead_spend += spend; return; }
    const qualified = num_(r.qualified);
    if (qualified === null) { q.lead_rows_without_result++; q.unmeasured_spend += spend; return; }
    q.rows_used++;
    rows.push({
      month: monthKey_(r.date), market: c.market.toUpperCase(), concept: a.concept,
      format: a.format, cta: a.cta, spend: spend, leads: num_(r.leads) || 0, qualified: qualified,
    });
  });
  ['total_spend', 'unparsed_spend', 'non_lead_spend', 'unmeasured_spend'].forEach(k => (q[k] = round_(q[k], 2)));
  return { rows: rows, quality: q };
}

// ---------- cells: month × market × concept ----------

function buildCells_(rows) {
  const map = {};
  rows.forEach(r => {
    const k = r.month + '|' + r.market + '|' + r.concept;
    const c = map[k] || (map[k] = { month: r.month, market: r.market, concept: r.concept, spend: 0, leads: 0, qualified: 0 });
    c.spend += r.spend; c.leads += r.leads; c.qualified += r.qualified;
  });
  return Object.keys(map).map(k => {
    const c = map[k];
    c.cpq = c.qualified > 0 ? c.spend / c.qualified : null;
    return c;
  });
}

/** Rolling median cost per qualified lead of the market's own cells. */
function marketReference_(cells, market, month, cfg) {
  const from = addMonths_(month, -(cfg.REFERENCE_WINDOW_MONTHS - 1));
  return median_(cells
    .filter(c => c.market === market && c.month >= from && c.month <= month && c.qualified >= cfg.MIN_CELL_QUALIFIED)
    .map(c => c.cpq));
}

function statusFor_(cell, ref, cfg) {
  if (ref === null) return 'no reference';
  if (cell.spend < cfg.MIN_QUALIFIED_TO_JUDGE * ref) return 'learning';
  if (cell.cpq === null) return 'over'; // judged on volume and bought nothing
  const ratio = cell.cpq / ref;
  if (ratio >= cfg.OVER_RATIO) return 'over';
  if (ratio >= cfg.WATCH_RATIO) return 'watch';
  return 'ok';
}

/**
 * Daily control for one month (normally month to date).
 * "repeat" = the same market × concept was already "over" last month and is still getting money.
 * "paid_above_market" = what these qualified leads cost above the market's reference rate.
 */
function dailyControl_(cells, month, cfg) {
  const prev = addMonths_(month, -1);
  const statusOf = {};
  cells.filter(c => c.month === prev).forEach(c => {
    statusOf[c.market + '|' + c.concept] = statusFor_(c, marketReference_(cells, c.market, prev, cfg), cfg);
  });
  const order = { over: 0, watch: 1, learning: 2, 'no reference': 3, ok: 4 };
  return cells.filter(c => c.month === month).map(c => {
    const ref = marketReference_(cells, c.market, month, cfg);
    const status = statusFor_(c, ref, cfg);
    const above = status === 'over' && ref !== null ? Math.max(0, c.spend - c.qualified * ref) : 0;
    return {
      month: month, market: c.market, concept: c.concept,
      spend: round_(c.spend, 2), qualified: c.qualified, cpq: round_(c.cpq, 2),
      market_ref: round_(ref, 2), ratio: c.cpq !== null && ref ? round_(c.cpq / ref, 2) : null,
      judge_from_spend: ref !== null ? round_(cfg.MIN_QUALIFIED_TO_JUDGE * ref, 0) : null,
      status: status, repeat: status === 'over' && statusOf[c.market + '|' + c.concept] === 'over',
      paid_above_market: round_(above, 2),
    };
  }).sort((a, b) => order[a.status] - order[b.status] || b.paid_above_market - a.paid_above_market || (a.market + a.concept).localeCompare(b.market + b.concept));
}

/**
 * Concept choice for the next month: per market, pool each concept over the
 * closed months of the window and pick the cheapest one that has enough volume.
 * Also reports how often the globally cheapest concept is the local winner.
 */
function conceptChoice_(cells, currentMonth, cfg) {
  const to = addMonths_(currentMonth, -1), from = addMonths_(currentMonth, -cfg.CHOICE_WINDOW_MONTHS);
  const win = cells.filter(c => c.month >= from && c.month <= to);
  const pool = (list) => {
    const m = {};
    list.forEach(c => {
      const p = m[c.concept] || (m[c.concept] = { concept: c.concept, spend: 0, qualified: 0 });
      p.spend += c.spend; p.qualified += c.qualified;
    });
    return Object.keys(m).map(k => { const p = m[k]; p.cpq = p.qualified > 0 ? p.spend / p.qualified : null; return p; });
  };
  const markets = Array.from(new Set(win.map(c => c.market))).sort();
  const concepts = Array.from(new Set(win.map(c => c.concept))).sort();

  const global = pool(win).filter(p => p.cpq !== null).sort((a, b) => a.cpq - b.cpq);
  const globalBest = global.length ? global[0].concept : null;

  const perMarket = {};
  let ran = 0, won = 0;
  markets.forEach(mk => {
    const mcells = win.filter(c => c.market === mk);
    const ref = median_(mcells.filter(c => c.qualified >= cfg.MIN_CELL_QUALIFIED).map(c => c.cpq));
    const pooled = pool(mcells).map(p => {
      const eligible = ref !== null && p.cpq !== null && p.spend >= cfg.MIN_QUALIFIED_TO_JUDGE * ref;
      return { concept: p.concept, spend: round_(p.spend, 2), qualified: p.qualified, cpq: round_(p.cpq, 2), ratio: ref && p.cpq !== null ? round_(p.cpq / ref, 2) : null, eligible: eligible };
    });
    const ranked = pooled.filter(p => p.eligible).sort((a, b) => a.cpq - b.cpq);
    const pick = ranked.length ? ranked[0].concept : null;
    const spread = ranked.length > 1 ? round_(ranked[ranked.length - 1].cpq / ranked[0].cpq, 2) : null;
    perMarket[mk] = { ref: round_(ref, 2), concepts: pooled, pick: pick, runner_up: ranked.length > 1 ? ranked[1].concept : null, spread: spread };
    if (globalBest && pooled.some(p => p.concept === globalBest && p.eligible)) { ran++; if (pick === globalBest) won++; }
  });
  return { from: from, to: to, markets: markets, concepts: concepts, perMarket: perMarket, globalBest: globalBest, globalBestRanIn: ran, globalBestWonIn: won };
}

/** One line per finding for the alert e-mail and the toast. */
function alertSummary_(control) {
  const over = control.filter(r => r.status === 'over');
  if (!over.length) return null;
  const total = over.reduce((s, r) => s + r.paid_above_market, 0);
  const lines = over.map(r => `${r.market} · ${r.concept}: ${r.cpq === null ? 'no qualified leads' : r.ratio + '× market'}, ` +
    `${r.paid_above_market} above market rate${r.repeat ? ' (second month in a row)' : ''}`);
  return { count: over.length, paid_above_market: round_(total, 2), lines: lines };
}
