---
name: local-service-landing
description: Build, track, launch and test a paid-search landing page for a local service business (trades, repairs, installations, B2B facility services) without the client's developer or CMS. Use when asked for a landing page for Google Ads, a test page on a separate domain, a page that should get calls and quote requests, a landing page audit, or when ads send traffic to a generic homepage and conversions are missing.
---

# Local service landing page

One page per buying intent, built as a single static HTML file, hosted on a domain you control,
measured end to end, and tested against the old destination with a stop rule written down before
launch. The client provides facts and answers the phone; nothing else is asked of them.

This skill exists because local service accounts usually fail in the same three places: ads send
high-intent searches to a generic homepage, the contact form lives on a page or domain where the
ad tag can't see it, and nobody knows whether a call came from the ad. A dedicated page fixes the
first two on the first day and makes the third measurable.

## When it is worth building

Build a page when at least two are true:
- Quality Score shows *Landing page experience: Below average* on the main keywords.
- The current destination does not contain the words people search for (the service name, the
  problem, the object type).
- The form or thank-you page sits on another domain or behind a consent banner the ad tag can't
  pass.
- One service brings most of the margin (a boiler swap, a pipe replacement, a commercial contract)
  and deserves its own message.
- The client can't change the main site quickly (no developer, agency lock-in, slow CMS).

Don't build one when the account has no budget to send at least ~€300 of clicks to it within the
test window, or when the business can't answer the phone during ad hours. Fix those first.

## Workflow

| # | Step | Output | Module |
|---|---|---|---|
| 1 | Brief: offer, area, what they don't take, verified facts, who answers | One-page brief | [brief](references/01-brief.md) |
| 2 | Message map: search intent cluster → promise → proof → next step | Table | [brief](references/01-brief.md) |
| 3 | Copy in the page anatomy | Text in the market's language | [copy](references/02-page-anatomy-and-copy.md) |
| 4 | Design from the client's brand, mobile first | `index.html` from the template | [design](references/03-design.md), [template](assets/template.html) |
| 5 | Form, backend and lead handling | Working form, lead log, alert | [forms](references/04-forms-and-lead-handling.md) |
| 6 | Measurement: events, conversion actions, consent, calls | Tracking spec, verified | [analytics](references/05-analytics.md) |
| 7 | Hosting, domain, legal, pre-launch QA | Live HTTPS page, QA passed | [launch](references/06-hosting-and-launch.md), [`scripts/qa_landing.py`](scripts/qa_landing.py) |
| 8 | Switch traffic and test | Test plan with spend gate and stop rule | [testing](references/07-testing-and-reading.md) |
| 9 | Read results, decide, log | Decision in the change log | [testing](references/07-testing-and-reading.md) |

Evidence behind the rules, with sources and caveats: [cases and benchmarks](references/08-cases-and-benchmarks.md).

## Hard rules

1. **One page, one intent.** Separate pages for separate jobs (pipe replacement vs boiler swap),
   not one page with tabs. The H1 repeats the core search phrase in plain words.
2. **Only verified facts.** Every claim on the page (certification, response time, warranty,
   ratings, prices, legal requirements) is confirmed by the client or a primary source, with a
   date for anything legal. What isn't confirmed stays off the page and out of the ads.
3. **Say what you don't do.** "No small jobs", "maintenance only for existing customers": an
   honest filter saves the client from calls that cost them time and cost you money.
4. **The phone is the main conversion.** Click-to-call in the header, the hero and a sticky
   mobile bar. The form is the second path, short and on the same page, no redirects.
5. **Tracking is part of the build, not a follow-up.** The page doesn't go live until a test lead
   has been seen in the ad platform's tag diagnostics and in the lead log.
6. **Consent before tags**, with a reject button as visible as accept. Legal pages (imprint,
   privacy) are linked from the page. Check the rules of the market you're in.
7. **Write the stop rule before launch.** Spend gate, success metric, what happens if it fails.
   Small accounts never reach statistical significance on conversion rate; decide by the rule,
   not by the mood of the week.
8. **Nothing that a reviewer could read as a fake.** No invented reviews, counters or stock
   "team" photos. The page names the real company, links to the real imprint and uses the real
   phone number.

## What to ask the user, once, before step 3

Only what isn't already in the brief, files or memory:
- Market language and legal country (drives copy, imprint, consent).
- Which keyword cluster or ad group the page is for, and the current destination URL.
- Phone, messenger, email, hours, and who picks up.
- Brand assets: logo URL or file, main colour, font, any photos of real work.
- Where leads should land (email, sheet, CRM, messenger) and who gets the alert.
- Domain: buy a new one, use a subdomain of the client's site, or a path on the main site.

## Output

- `index.html` (one file, inline CSS and JS, self-hosted font), `CNAME` if needed, assets folder.
- Tracking spec: events, conversion actions, primary/secondary, consent mode.
- Launch QA report from `scripts/qa_landing.py` plus the manual checks.
- Test plan: what changes, from when, spend gate, success metric, stop rule, rollback.
- A short note for the client in their language: what changed for them (usually nothing but the
  calls), and what we measure.

## After launch

- Day 1: ad review status, page reachable over HTTPS, a real visit visible in analytics.
- Day 2-3: search terms report, Landing page experience status, form and call events.
- Weekly: leads by source, cost per lead, lead quality from the client, decision log entry.
- At the spend gate: decide (keep, iterate, roll back) and write down why.
