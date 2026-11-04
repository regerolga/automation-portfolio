---
name: weekly-paid-dashboard-from-exports
description: Build and update a paid-channel performance dashboard when the ad platform has no API connector, from a manual search ads platform export plus web analytics pulled through a connector. Covers closed comparison windows and period-over-period deltas, a product switcher for accounts that sell more than one product, conversion-goal hygiene, a hypothesis backlog with one spec document per task, and a decision log. Use when asked to build or refresh such a dashboard, to compare the last N days with the previous N, or to set up the goal rules and backlog for a multi-product account.
---

# Paid-channel dashboard from manual exports

One HTML file with a **product switcher** (one view per product the account sells). It
answers: how much was spent, what it produced, where money goes without results, what
organic is doing, and what to do next.

This setup exists for accounts where the ad platform has no connector to your data tooling
and no scheduled report delivery (Yandex Direct is one example: export only, no scheduled
email reports). The person brings the export into the chat; web analytics (Yandex Metrica,
GA4 or similar) and Search Console come through a connector.

## Configuration (per account, kept outside the skill)

| Parameter | Meaning |
|---|---|
| `PRODUCTS` | Products shown in the switcher, each with its domain and analytics property |
| `TARGET_GOAL[product]` | The one conversion goal that counts for that product |
| `LOOKALIKE_GOALS` | Other goals with similar names that must never be used instead |
| `EXCLUDED_CAMPAIGNS` | Non-product campaigns (rule below) |
| `CAMPAIGN_PAIRS` | Old → new campaign names after relaunches, to keep history continuous |
| `BRAND_TOKENS` | Tokens that mark a query as brand |
| `WINDOW_DAYS` | Length of the operational window (usually 30) |
| `WORKING_DAY_CALENDAR` | Public holiday calendar used for month-end projections |
| `DASHBOARD_URL` | The one published URL the dashboard is updated in |

## Sources

| Block | Source | How it arrives |
|---|---|---|
| Spend, clicks, impressions, platform conversions | Search ads platform report builder | Manual export, one per ad account, **daily** rows with all needed slices |
| Organic, goals by source, landing pages | Web analytics | Connector, ideally into a sheet via a scheduled destination |
| Google queries and pages | Search Console | Connector |

### What each source can and can't do

- **Web analytics has no spend, impressions or clicks from the ad platform**, so no CPC, CPA
  or ROAS. Never compute cost per conversion from analytics data. Spend comes from one source:
  the platform export.
- Some analytics connectors work through a raw logs API: `get_data` returns visit-level rows,
  and a query without a unique field collapses rows into unique combinations instead of
  counting them. Include the visit ID and count visits and goals yourself.
- Raw-logs connectors written into Google Sheets arrive **as text**. `sum()` in a `QUERY`
  over those columns fails with `#VALUE!`; use `count()` and separate conditional queries.
  Goal IDs arrive as an array string (`[123,456]`), so filter with `contains '<goal id>'`.
  Device categories may arrive as codes; map them.
- A connector date preset may cap at 30 days; use the destination's backfill for history.
- The first request against a logs API can time out because the export is asynchronous.
  Retry before calling it broken.
- **Search Console is Google only.** In markets where another search engine carries a large
  share of organic, that half is invisible here. Say so on the organic block.
- Search Console's `branded_vs_nonbranded` flag is unreliable for brand names in non-Latin
  script or transliteration. Classify brand yourself with `BRAND_TOKENS`.
- **Conversions by search query don't exist anywhere.** Search engines don't pass the query,
  so neither Search Console nor analytics can give "top queries by conversions". Collapse
  brand into one row, list non-brand by clicks, and take organic conversions as a separate
  line from analytics.
- Before saying a source is connected, check the connector list, not what was agreed. "The
  person has access" and "the connector is set up" diverge regularly.
- When the connector is down: don't update the Search Console block, keep the previous data
  and label the block "not updated". Don't fill gaps with estimates.

### Export size and shape

- A full-year export with every slice (city, keyword, ad group) can run to hundreds of
  thousands of rows and won't fit in a Google Sheet. If the export must land in a sheet, drop
  city, keyword and group: Day x Campaign x Device x Placement is a few tens of thousands of
  rows per account and still gives monthly charts and N-day windows.
- **Keep it daily.** A monthly export breaks the "last N days vs previous N" window; it can't
  be rebuilt from months.
- Take semantics as a second, small report for the window: Campaign x Keyword.
- Fields like "strategy type" and "campaign status" are the campaign's **current**
  attributes, stamped on every row of the period. You can't date a strategy change from the
  export; infer it from CPC and volume by week.
- There is often no landing-page field in the platform export; landing pages come from
  analytics (entry URL).
- Daily snapshots overlap. When stitching, the newest snapshot wins for each day, and you
  reconcile the overlap against the previous snapshot and the export's totals row. If the
  person brings a period-comparison report from the platform, the stitched previous window
  must match it to the unit.

Ways to automate the export later, by effort: (1) the person drops the file into the chat
(the default, a deliberate choice); (2) a Drive folder that an automation picks up and writes
to a sheet; (3) the platform's API through an HTTP module, which needs an OAuth app and API
access approval. Don't propose "scheduled email report → parser" for a platform that has no
scheduled email reports.

## Windows

- **Operational window: last N closed days vs the previous N.** The last closed day is
  yesterday; the export day is incomplete and dropped. If the export doesn't cover exactly N
  closed days, shorten both windows and change every "N days" label in the template to the
  actual number.
- **Weekly issue:** same logic on closed weeks. WoW = last closed week (Monday to Sunday) vs
  the one before; the current week is never in the comparison. At low volume, show the
  N-day window as the headline and WoW as context, because one week of a handful of
  conversions is noise.
- **Charts: 12 closed months plus the current month.** Current month: solid for actuals, a
  dashed overlay for the full-month projection **by working days** (spend, clicks and
  conversions x total working days / elapsed working days; CPA and CR from actual days). Same
  for organic. Year-over-year charts show the current month as actuals only.
- Label the start date of any source whose history is shorter than the chart.
- All top lists (campaigns, keywords, pages, slices, geo) are for the window and **ranked by
  target conversions**, with a "previous" column next to each.
- Weekly timeline: 52 weeks up to the last closed Sunday, with change events marked, plus an
  event table "4 weeks before / after".

## Conversion-goal hygiene (breaking one invalidates the dashboard)

- **One target action per product.** Before any calculation, confirm the report builder has
  exactly the right goal selected, not "all goals". Look-alike goals (a second "demo
  requested" with a slightly different name) give plausible but wrong numbers. A full-year
  audit and its spec once had to be redone because they were built on the look-alike goal.
- **Different products' goals are never summed.** "Demo request" for one product and
  "workspace request" for another are different actions. A combined CPA is reference only,
  with a caveat, and is not shown by default.
- **Analytics goals and platform conversions don't match and shouldn't.** Different
  attribution models; analytics counts all channels. Don't reconcile the "Ads" row in
  analytics against the platform as if it were an error. But if the direction diverges for
  several windows in a row (platform up, site down), that is a finding; write it.
- **Exclude non-product campaigns** from CPA:
  1. campaigns that sell services rather than the product, measured by a goal they can't
     logically produce;
  2. campaigns with zero target conversions in a year.
  The money doesn't disappear: show excluded spend separately so it stays visible, and flag
  any direction that has no goal of its own as an open measurement task.
- Once the owner says a campaign group is out of scope, it stays excluded and is not
  mentioned in findings, recommendations or specs. If a backlog task touches it together with
  other campaigns, handle only the in-scope part.
- **Brand masks blended CPA.** Always show brand and non-brand CPA separately.
- **Relaunches:** when new campaigns replace old ones, map them in `CAMPAIGN_PAIRS`. In the
  campaign table the new and old campaign share one row with a note; "previous" uses the old
  one's numbers. Confirm pairs with the owner when names change.
- **Data-quality flag:** a day with conversions at least double the clicks and a gap of at
  least three events is an anomaly, not attribution. A small excess is normal (the platform
  credits the click day and can count the conversion later). This is how a wrong goal gets
  caught: on the correct goal those days disappear.
- **Keyword sums are below campaign spend** when autotargeting and audience targeting run
  without keywords. Normal; label it.
- **Low volume:** at a few hundred target actions a year (a handful a week), one week is
  unreadable. Call something a drop only after comparing windows and checking volume; when a
  conclusion rests on a window difference, show a binomial or Poisson test.

## Dashboard blocks (default template)

1. Header: product, analytics property, target action, both windows.
2. **In one line:** four bullets, not a paragraph. Written last.
3. **What changed:** 5-7 cards marked up / down / warn.
4. Tile row, window vs previous: spend, clicks, CPC, impressions, CTR, target actions, CPA, CR.
5. Two monthly charts: spend with CPA; target actions with CR, with event markers.
6. Year view: search, display network and brand, two charts.
7. Weekly change timeline and the "4 weeks before / after" event table.
8. Organic by month (per search engine where available) and goals by source for both windows.
9. Campaigns.
10. Paid keywords.
11. Landing pages by target actions and Google queries, side by side.
12. Slices and geography.
13. **Recommendations:** 5-7 hypotheses, each with an amount or a threshold. Check what
    happened to last issue's recommendations and write the result.
14. Caveats: three points.

Blocks the owner asked to remove stay removed. New blocks only on request.

## Hypothesis backlog and spec docs

- Recommendations that the owner accepts become backlog tasks with an ID (e.g. `D1`, `D2`).
- **One spec document per task**, in a shared folder: hypothesis, the finding it comes from,
  exact change, success metric with a number, stop rule, horizon, who executes. The task ID
  is the document title prefix, so specs, the dashboard and the decision log cross-reference
  by ID.
- A rule that applies to all calculations (such as the exclusion rule above) is written once
  as its own task spec and referenced by ID everywhere.
- When a task's premise turns out wrong (wrong goal, wrong scope), mark the spec for
  recalculation; don't quietly patch the numbers.
- Check folder sharing against what the automation can read: a folder shared with a different
  account than the one connected to your automation is invisible to it.

## Decision log

- Every executed change (campaign launch or pause, budget, strategy, keywords, tracking) and
  every owner decision with lasting effect gets a row: date live, product, campaign, action,
  old → new, reason, expected effect with a metric and horizon, task ID.
- The log feeds the event markers on the charts and the "before / after" table. The date must
  be the date the change went live, not the logging date; a wrong date moves the marker to a
  week where the change couldn't have caused anything.
- Next issue's recommendation review reads from the log: did the change ship, and did the
  expected effect show up.

## Build

1. Stage the new exports. Load script: point it at the files and set each snapshot's date
   range (newest wins). Reconcile against the totals row and the previous snapshot's overlap.
2. Pull the analytics summary (sheet CSV export, parsed locally; the CSV can be hundreds of KB,
   keep it out of the chat context) and the visit-level history needed for weekly timelines.
3. Prep script: window constants, months, working days elapsed / total, campaign pairs →
   `data.json`.
4. Events script: new events from the decision log → `events.json`.
5. Build script: copy last issue's build script and HTML as the starting template; update
   bullets, change cards, recommendations, caveats and label replacements. A string
   replacement fails if last issue already replaced that string, so rewrite the replacement
   list against the current template.
6. Check with Playwright: `pageerror`s, table row counts, `scrollWidth` at 1280 and 390 px,
   screenshots; look at the charts.
7. Publish to the same `DASHBOARD_URL`, then save exports, scripts and HTML back to the
   project folder with a line in the exports README.

## Technical traps

- Chart.js from a CDN plus an inline base64 fallback. In a sandbox the CDN is blocked; the
  fallback takes over.
- `.grid2 > * { min-width: 0 }`, or long keywords stretch the page.
- `minmax(min(430px,100%),1fr)` in the slices grid, or the page scrolls sideways on a phone.
- Dark theme: tokens on `:root`, redefined under `@media (prefers-color-scheme: dark)` with
  `:root:not([data-theme="light"])` and under `:root[data-theme="dark"]`. Chart colours read
  via `getComputedStyle`; re-render on theme change.
- Use a pluralisation helper for languages with case endings; `tabular-nums` on numbers.
- A CSS rule like `.box b{display:block}` breaks every bold number inside paragraph text; use
  `.box>b:first-child`.

## Delivery

Publish the dashboard to one URL with live link sharing, so viewers see the new version after
each republish without re-sharing. After each publish, check that sharing still points at the
latest version rather than a pinned one.

A permanent no-export setup would be a sheet-backed web app; it depends on getting the
platform data into the sheet, which is exactly what's missing when there's no connector and no
scheduled report.
