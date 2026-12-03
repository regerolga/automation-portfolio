/**
 * Synthetic account so the watchdog can be tried without any ad account.
 * Deterministic (seeded). The numbers are invented; the defects are planted
 * on purpose so every block of the output has something to show:
 *  - markets differ several-fold in cost, and the cheapest concept differs by market;
 *  - one market × concept keeps costing about 2.6× its market and keeps getting budget;
 *  - some rows have no country, two rows have the wrong one;
 *  - some lead rows have spend but no result row;
 *  - an awareness campaign and one campaign that breaks the naming convention.
 */

function seededRandom_(seed) {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => (s = (s * 16807) % 2147483647) / 2147483647;
}

const SAMPLE_MARKETS = { DE: 48, FR: 41, ES: 22, IT: 27, PL: 15, NL: 52, SE: 63, PT: 18 }; // base cost per qualified lead
const SAMPLE_CONCEPTS = ['SpeedProof', 'PeerStory', 'CostCalc', 'FounderNote', 'BeforeAfter', 'Checklist'];
const SAMPLE_FORMATS = ['video', 'image', 'carousel'];

/** Weekly rows (date = Monday) for `months` months ending with the month of `asOf`. */
function generateSampleRaw_(asOf, months) {
  const rnd = seededRandom_(20261203);
  const end = new Date(asOf + 'T00:00:00Z');
  const start = new Date(Date.UTC(end.getUTCFullYear(), end.getUTCMonth() - (months - 1), 1));
  while (start.getUTCDay() !== 1) start.setUTCDate(start.getUTCDate() + 1);

  // Concept strength per market: a shared component plus a local one, so winners differ.
  const shared = { SpeedProof: 0.78, PeerStory: 0.95, CostCalc: 0.9, FounderNote: 1.05, BeforeAfter: 1.0, Checklist: 1.15 };
  const strength = {};
  Object.keys(SAMPLE_MARKETS).forEach(m => {
    strength[m] = {};
    SAMPLE_CONCEPTS.forEach(c => (strength[m][c] = shared[c] * (0.7 + rnd() * 0.6)));
  });
  strength.PL.FounderNote = 2.6; // the planted, persistent overspend

  const rows = [];
  let i = 0;
  for (let d = new Date(start); d <= end; d.setUTCDate(d.getUTCDate() + 7)) {
    const date = d.toISOString().slice(0, 10);
    const yyyymm = date.slice(0, 4) + date.slice(5, 7);
    const lastMonth = monthKey_(date) === monthKey_(asOf);
    Object.keys(SAMPLE_MARKETS).forEach(m => {
      SAMPLE_CONCEPTS.forEach((c, ci) => {
        // Checklist only launches in the last month: small spend, should stay "learning".
        if (c === 'Checklist' && !lastMonth) return;
        const base = SAMPLE_MARKETS[m];
        const spend = c === 'Checklist' ? base * (2 + rnd() * 2) : base * (9 + rnd() * 6);
        const cpq = base * strength[m][c] * (0.85 + rnd() * 0.3);
        const qualified = Math.max(0, Math.round(spend / cpq));
        const leads = Math.round(qualified / (0.22 + rnd() * 0.18));
        let country = m;
        i++;
        if (i % 13 === 0) country = '';
        if (i % 29 === 0) country = 'unknown';
        if (i === 50 || i === 777) country = 'AT';
        rows.push({
          date: date,
          campaign_name: [m, 'core', 'leads', 'bofu'].join('_'),
          ad_name: [m, yyyymm, c, SAMPLE_FORMATS[ci % 3], ci % 2 ? 'StartFree' : 'BookDemo'].join('_'),
          country: country,
          spend: Math.round(spend * 100) / 100,
          leads: leads,
          qualified: i % 41 === 0 ? '' : qualified,
        });
      });
      rows.push({ date: date, campaign_name: [m, 'core', 'reach', 'tofu'].join('_'), ad_name: [m, yyyymm, 'BrandFilm', 'video', 'LearnMore'].join('_'), country: m, spend: Math.round(SAMPLE_MARKETS[m] * 4 * 100) / 100, leads: '', qualified: '' });
    });
    rows.push({ date: date, campaign_name: 'copy of DE campaign', ad_name: 'new ad', country: 'DE', spend: 35, leads: 1, qualified: 0 });
  }
  return rows;
}
