---
name: ad-account-audit
description: Two-step paid media audit for a prospect or a new account. Step 1 reads the market from the outside (who is advertising, who wins the searches, competitors, SWOT, first five tests); step 2 audits the ad account itself once view access is granted. Use when asked for an ad audit, a paid growth review, a competitor ad scan, or a take-home case about a company's paid acquisition.
---

# Ad account audit

Two documents, same method every time, so audits stay comparable across accounts and the
quality doesn't depend on how much time there was that week.

## Core principle: show the homework

- The reader is the product owner or their team. Don't tell them what they know about
  themselves: company history, owners, org chart, their pricing. That is working context for
  you, not content.
- Run the "so what?" test on every block. If a block leads to no decision or action for paid
  media, cut it. No big tables of industry benchmarks, no funnel models built without the
  client's own data.
- The value is what the team can't see from inside: what is running for them and their
  competitors right now, who takes their search queries, where the open windows are, what to
  test first. Conclusions come from live observation (ad libraries, transparency centers, the
  live SERP), not from summarised articles.
- Every finding is a fact with a consequence ("on query X, competitor Y's ad sits above
  yours"), not a generic recommendation.
- Build in at least two "wow" elements (list below).
- If a strong conclusion needs a paid tool (keyword tools for competitor paid keywords, a
  traffic intelligence tool, extra SEO API units), say exactly what it would add and let the
  user decide whether to pay for it.

## Two steps

| Step | What we do | Input | Output |
|---|---|---|---|
| 1. Market | Ads and search right now, competitors, SWOT, first tests | Website, a creative or link from the client | Document (plus PDF on request) |
| 2. Account | Campaign structure, targeting, creative, tracking, cost per funnel step, recommendations and hypotheses | View access plus funnel numbers | Second document (or a second tab) |

Don't start step 2 without access.

## Before starting (ask if unknown)

- Document language(s). Several languages means one document per language with identical
  structure. Write each like a native speaker, not as a literal translation.
- Market / country (drives the ad library, transparency center and SERP checks).
- What is known beyond the website: correspondence, channels, budget. For an interview case,
  the job description and what was discussed.

Don't infer targeting from where you happened to see an ad. A screenshot is a creative
example, not a fact about geo targeting.

## Step 1: document structure

Title along the lines of "<Client / market> - Paid Growth Review: Ads, Search, Competitors".
Byline: date and author. Sections:

1. **Summary.** Four numbered findings: a bold one-line finding plus 2-3 sentences with the
   observation and its consequence. Under the list, one line: date and location of the
   check, and "search ads rotate, this is a snapshot, not a share-of-voice measurement".
2. **What is running right now.** Lead paragraph with the main finding about the client's own
   creative (for example "most active ads sell a side product, not the core offer"). Table:
   Player | Meta, active ads | Google, ads in country | Main messages and offers | What's
   missing. Player name links to its ad library page. A short "What this means" block (2-3
   points) and a caveat about keyword-based library search.
3. **Who wins <client>'s searches.** Five live queries on the local Google domain: the
   client's brand(s), 1-2 main generic queries, one trend query (new regulation, season), one
   question about the product's main promise. Table: Query | Paid results top to bottom (with
   the offer quoted) | Client present? | Window. If there are no ads, note who ranks
   organically. Close with a paragraph "Two findings stand out".
4. **Competitors.** Lead with the free position in the market. Compact table: Competitor |
   Entry / main price | Current hook | Window for the client. 5-7 rows, name links to the
   pricing page. One line on market size with a source.
5. **SWOT.** A drawn 2x2 diagram, not a two-column table: a headline that states the
   conclusion, four boxes in status colours (good / warning / neutral / critical, light fill),
   four points each, max ~44 characters, each a fact. Caption: "top row is inside the
   company, bottom row is the market". One sentence under it: which weaknesses media can fix
   without product changes. Screenshot-check the diagram after publishing.
6. **First 90 days: five tests.** Table: # | Test | Why now (link to the finding) | Success
   metric | Stop rule. Metrics are downstream (payment, activation, KYC passed), target
   numbers in [brackets] from the client's unit economics. One line about the weekly rhythm
   (dashboard plus decision log).
7. **For a client: "What we need for step 2"** as a checklist (`- [ ]`): access, 2-3 months of
   funnel data, unit economics, budget. **For an interview case: "Questions for the next
   round"**, five questions that grow out of the findings.
8. **Sources.** What was checked and when, and what was not checked.

Optional, only if it produces a finding: landing page / funnel teardown (Step | Now | What
blocks | What we propose), tracking and consent seen from outside, traffic estimates, segments
and ad angles (especially for a client with no ads of their own), one short scenario table,
only with reliable data.

## Wow elements (at least two per case)

- The client's and competitors' ads from the ad library / transparency center, with specific
  messages and gaps.
- Who intercepts the client's brand in search, and what position the client holds.
- A query about the product's main promise where the client doesn't appear.
- Mismatch between the client's own brands or products in ads.
- Mystery-shopping the funnel and tracking from the outside (pixels firing before consent,
  which events fire).
- Review mining (Trustpilot, App Store, Google Play) turned into creative angles and
  objections.
- A backlog of five tests, each with a metric and a stop rule.
- In step 2 (Meta): the kill/scale map of every ad, module below.

## Collection mechanics (browser)

- **Meta Ad Library:**
  `facebook.com/ads/library/?active_status=active&ad_type=all&country=<CC>&q=<brand>&search_type=keyword_unordered`.
  Browser tool output gets cut after roughly 1000 characters, so scroll in JS, split
  `innerText` on `Library ID: `, collect "date|advertiser|text" rows into a `window.__ads`
  array and read it in chunks of 6-10. The total is the `~N results` line. Check the domain
  separately with an exact-phrase search (`keyword_exact_phrase`).
- **Google Ads Transparency Center:** `adstransparency.google.com/?region=<CC>&domain=<domain>`.
  Take `~N ads` and the verified advertiser name from the page text. The advertiser name is
  often a finding on its own (an old legal entity, a different country). The counter is all
  time; label it that way.
- **Google SERP:** `google.<tld>/search?q=<query>&hl=<lang>&gl=<country>`. Paid blocks:
  `document.querySelectorAll('[data-text-ad]')`; organic: `#search h3` plus the link host.
  If your browser sits in a different country from the target market, say the results may
  differ.
- Competitors, prices and market size can run in parallel in a sub-agent: a table, a source
  for every number, and a list of what was not verified.

## Quality rules

- Every number links to an open page or carries the date of a live check. No data means "not
  checked", not an estimate dressed up as a fact.
- "So what?" on every block; nothing the client already knows about themselves.
- Before delivery, re-check every claim against the collected data (counts like "2 of 5",
  "half", SERP positions).
- Client language: short sentences, tables and diagrams instead of bullet piles, business
  register. Run the text through `human-text-check`: it goes out under a person's name.
- In step 1, claim nothing about the client's account beyond public ad library, transparency
  center and SERP data.
- Don't name competitors inside recommended ad copy.

## Order of work

1. Client website: product, brands, domains, the main promise.
2. In parallel: a sub-agent on competitors; you on the ad library, transparency center and
   the five live queries.
3. Write the four main findings before writing the document.
4. Document: skeleton with eight placeholder sections, fill one at a time; SWOT as a diagram
   plus a screenshot check. A second language is a separate document after the first is
   approved.
5. PDF export if needed; check the pages visually (e.g. `pdftoppm`) before sending.
6. If it goes out by email, the user approves the email text first. Attach the PDF; don't
   send links to private documents.

## Step 2: account audit (draft structure)

Summary → Campaign and budget structure → Targeting → Creative and copy (for Meta, the kill/scale
map below) → Tracking and conversions (`tracking-qa`) → Cost per funnel step → Quick wins →
Hypothesis backlog with stop criteria → Visual summaries. Data through a connector when access
allows, otherwise from platform exports.

### Step 2 module: Meta kill/scale ad map

Use when the Meta account has 30+ ads with spend and a reliable target event. It is a fast
way to move blended CPA by redistributing spend, not a creative optimisation.

**Data (ad level).** ad_id, ad name, campaign, ad set, effective_status, format (video /
static / carousel / catalog), funnel stage (from naming, UTM or campaign tags), lifetime spend,
spend in the last 30 days, target conversions (purchase / lead / SQL), add-to-cart (or the
intermediate step), revenue, first and last delivery date. Plus the same metrics for the last
14-30 days. Source: a connector into Sheets / CSV, or an Ads Manager export (ad level, no
breakdown). Fix the attribution window and state it in the document.

**Inclusion threshold:** lifetime spend of at least 100 in account currency (or at least
0.5x target CPA for high-ticket products).

**Map:** X = log lifetime spend, Y = CPA (toggle to cost per add-to-cart / intermediate step).
Filled dot = live (spend in the last 30 days), outline = paused. Ads with zero conversions or
CPA above the chart ceiling go into a separate list under the chart, so they don't get lost.

**Four lines:** account blended CPA; target CPA (from the client's unit economics; without
it, blended minus 15%, labelled as a provisional target); kill line = 1.5x target; scale
line = 0.7x target.

**Filters:** live / not live; format; stage (TOF / MOF / BOF); metric (CPA / cost per
add-to-cart).

**Decision rules:**
- Not live, below the scale line, 3+ conversions, not a one-off promo or launch: relaunch
  candidate (better as a duplicate in a new ad set than switching the old ad back on).
- Live, above the kill line, outside the test budget: switch off.
- Live, spend above 50% of AOV (or above 1x target CPA for lead gen) with zero conversions:
  switch off.
- Live, below the scale line: budget up 20% in steps, add variations and placements; stop
  when CPA crosses target.
- Compare within a format (video with video, static with static): switch off the worst in
  each format, scale the best, feed the lessons into the next creative brief.
- Judge TOF on cost per add-to-cart (intermediate step), BOF on CPA.

**Corrections the method needs, or it lies:**
- Lifetime CPA hides fatigue. For live ads, show 14-30 day CPA next to it; don't scale a dot
  in the scale zone whose CPA has risen over the last two weeks.
- Small samples: a CPA built on 1-2 conversions is noise. Scale and relaunch only from 3+
  conversions; kill on small data only via the "spend with no conversions" rule.
- Selection bias: Meta already gives spend to the ads its model rates best. The left side of
  the chart is more often under-delivered than losing.
- Attribution: ad-level CPA is Meta's model (click plus view). For decisions, reconcile with
  the backend / web analytics / CRM, and don't change the window mid-analysis.
- Budget lives at ad set or campaign level (CBO, Advantage+), not at ad level. "Scale an ad"
  means moving it into its own ad set or campaign, or raising the budget of a single-creative
  ad set.
- Mass switch-offs reset learning: change in one batch, then 3-5 days with no edits, and log
  every change in the decision log.
- "CPA down 15% in a week" is mostly a mix effect from redistribution. Check blended CPA
  together with conversion volume: CPA can fall along with volume.
- B2B and lead gen: purchase becomes qualified lead / SQL, add-to-cart becomes lead or form
  start, target comes from cost per SQL. Without CRM reconciliation the map optimises for
  cheap junk leads.

**Output:** an interactive HTML map (filters as above, line legend written out as "1 - kill
line..."), a decision table (Ad | Zone | Rule | Action | Expected effect), and the expected
change in blended CPA and volume. In someone else's account, recommendations only; changes
are made by the client, or by you on an explicit yes.
