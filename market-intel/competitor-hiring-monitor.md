# Competitor hiring monitor

![Flow](../assets/diagrams/competitor-hiring-monitor.svg)

Job boards are a free competitive signal. A first performance hire in a new country, a "Head of Paid Social", three lifecycle roles at once: you see the strategy months before the ads show up. This flow reads competitors' public job boards every morning and writes new marketing roles to a sheet.

## How it works

- **A company list with each board's ATS and slug.** Most tech companies use Greenhouse or Ashby, which publish open JSON endpoints:
  - `https://boards-api.greenhouse.io/v1/boards/{slug}/jobs`
  - `https://api.ashbyhq.com/posting-api/job-board/{slug}`
- **One HTTP call per company,** then an iterator over the `jobs` array.
- **Filters** on title keywords (performance, growth, demand gen, paid, acquisition), seniority words to exclude, and locations.
- **Dedup by job URL** against what is already in the sheet, so the sheet only grows by genuinely new roles.
- **A second scenario for companies without a standard ATS.** Workday boards accept a POST to their `cxs` endpoint with country facets and paging. A router route for heavy boards runs only on Mondays (see [make-patterns](../ops-patterns/skills/make-patterns/SKILL.md)).

## Things that cost me time

- **Slugs are not always the company name.** Numbers get appended, case matters on some platforms, and companies switch ATS. A 404 means "find the right slug", not "no jobs".
- **`handleErrors` does not catch a 404 in Make.** Add an error route with *Ignore* on the HTTP module, otherwise one dead board stops the run.
- **Workday returns `total` reliably only on the first page.** Stop paging when a page comes back short, not when you reach `total`.
- **Facet IDs** (countries, job families) come from the `facets` array of a request with empty filters. Do not guess them.
- **Cost is predictable:** about 2 operations per company per run, plus 2 per new role. Set the schedule from that number, not from habit.

## Files

- [`competitor-hiring-monitor-ats`](make/competitor-hiring-monitor-ats.blueprint.json): Greenhouse and Ashby boards → filters → dedup → sheet
- [`competitor-hiring-monitor-workday`](make/competitor-hiring-monitor-workday.blueprint.json): Workday and custom career APIs, with a Monday-only route
