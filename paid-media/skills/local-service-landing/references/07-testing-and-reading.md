# 7. Testing the page and reading the result

## The honest constraint

A local service account spends €10-50 a day and gets 5-25 clicks. Detecting a conversion-rate
difference with the usual 95% confidence / 80% power needs this many clicks **per variant**:

| Baseline conversion rate | +25% relative | +50% | +100% (double) |
|---|---|---|---|
| 2% | 13,800 | 3,800 | 1,140 |
| 3% | 9,100 | 2,500 | 750 |
| 5% | 5,300 | 1,470 | 430 |
| 8% | 3,200 | 880 | 260 |

(Two-sided two-proportion test; `python3 scripts/sample_size.py 0.03 0.5` reproduces a cell.)

At 15 clicks a day, even "detect a doubling from 3%" is about 100 days for both arms together.
So for small accounts the test is not a significance test. It is a **pre-registered decision
rule**: a spend gate, a success metric and an action for each outcome, written down before the
switch.

## Choosing the test design

| Design | How | When | Caveats |
|---|---|---|---|
| **Sequential (before/after)** | Old destination period vs new page period, same campaigns, same bids | Default for small accounts; saves impressions because ads don't split | Seasonality, ad review resets, competitor changes. Keep everything else frozen; compare equal weekdays |
| **Google Ads custom experiment** | Experiment campaign with the new final URL, 50/50 search-based split | ≥ 30 clicks/day per campaign and ≥ 4 weeks | A 50/50 split controls auction eligibility, not equal spend. Small campaigns may not split cleanly |
| **Ad-level split in one ad group** | Two ads, two final URLs | Not possible across domains (one website per ad group) | Only for two pages on the same domain |
| **Geo split** | Region A → new page, region B → old | Multi-region accounts | Rarely possible for a single-city business |

## Test plan template (write before launch)

```
Page:            <url>
Replaces:        <old final URL> in <campaign / ad groups>
Start:           <date, time>             Frozen during test: bids, budgets, keywords, ad copy*
Spend gate:      €<X> on the affected ad groups (≈ 2-3 x the CPA the client can afford)
Primary metric:  qualified leads (form + calls from ads ≥ 60 s), from the lead log
Guardrails:      CTR not down > 30%; Landing page experience not worse; no disapprovals
Leading signals: engaged-session rate, form starts, phone clicks (secondary, not decisive)
Decision at gate:
  ≥ 2 qualified leads        → keep the page, build the next one
  1 lead                     → keep, extend gate by 50%, fix the weakest block
  0 leads, signals improved  → one iteration (hero + form), new gate
  0 leads, signals flat      → roll back; problem is likely offer/keywords, not the page
Rollback:        re-enable the original ad group(s), pause the copies
* Ad copy may change only to match the page's H1; log it.
```

## Reading the result

- **Leads first, rates second.** With 1-5 leads, report counts and cost per lead, not
  "conversion rate up 140%".
- **Check every lead** in the log: source, time, content. Remove tests and spam before counting.
- **Landing page experience** in the keyword report updates with a delay of days to weeks; a move
  from Below average to Average is a real win for CPC even if leads are still few.
- **Search terms during the test**: if the new page gets clicks from irrelevant searches, it's a
  keyword problem, not a page problem.
- **Mix effects**: if spend moved between ad groups during the test, compare per ad group.
- **One change at a time** on the page during the test window; each change goes into the change
  log with a timestamp.

## After the decision

- Write the result in one paragraph: hypothesis, numbers, decision, what we'd test next.
- If the page wins, it becomes the default destination and the next page targets the next job
  cluster from the message map.
- If calls dominate and forms are rare, the next lever is call handling (answer rate, hours), not
  the page.
