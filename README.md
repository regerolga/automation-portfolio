# Marketing Automation — Olga Reger

For the past four years I ran performance marketing as a one-person team: paid search, paid social, tracking, reporting and SEO. The only way to keep up was to hand the routine checks to automation: is spend on pace, what changed in the accounts, why the dashboard looks off this morning, what the competition is doing.

This repo collects the patterns that held up in real use. They run on Make.com, the Claude API, Google Apps Script and Windsor.ai. It is written for other marketers: every case starts with a diagram and a plain description, and the files underneath are templates you can import and adapt.

Everything was built for an employer or clients, so company names, account data and business numbers are left out. Blueprints and skills are sanitized copies: keys, account IDs, sheet IDs and client names are replaced with placeholders, so they import and read as working templates. The two Apps Script templates are the exception: written from scratch, they run on synthetic data and come with tests.

**New:** [Skill bodyguards](ops-patterns/skill-bodyguards.md), nine Claude skills to add once you have more than 10 of your own.

## Cases

| Area | Case | What it shows |
|---|---|---|
| **Experiments & measurement** | [Test-and-learn framework](paid-media/experiment-framework.md) | Gates, kill criteria and a decision log for B2B paid, plus what it changed: a budget shift between regions and a brand-search geo holdout |
| | [Intent signals → BDR tasks](crm-abm/intent-signals-to-bdr.md) | Accounts showing buying signals become call tasks with a brief, measured against a holdout |
| | [Testing ChatGPT Ads](paid-media/chatgpt-ads-test.md) | An early test of a new channel: setup, pixel traps, how to read the result |
| **Paid media** | [Cross-channel spend pacing](paid-media/spend-pacing.md) | Daily month-to-date spend across four platforms, one sheet and one email |
| | [Campaign change log](paid-media/campaign-change-log.md) | Every budget, bid and tracking change logged, then shown next to KPI shifts |
| | [Ad account audit](paid-media/ad-account-audit.md) | **Working template with tests:** export in, findings by severity, and a draft in which every number is checked |
| | [Landing pages for local services](paid-media/local-service-landing.md) | A one-file page built outside the client's stack: tracking, legal basics, QA script and a test rule for small budgets |
| | [Competitor conquesting playbook](paid-media/competitor-conquesting.md) | 14 tactics ranked by effect, cost and risk, where the line is, plus a [hack bank](paid-media/hack-bank.md) |
| | [Market-relative watchdog (Apps Script)](paid-media/market-watchdog.md) | **Working template with tests:** each market × concept against its own market, daily, with a monthly concept pick |
| **Analytics & tracking** | [LLM-assisted GTM tagging](analytics-tracking/llm-gtm-tagging.md) | A plain-English request becomes GTM variables, triggers and tags |
| **Reporting** | [Regional dashboard (Apps Script)](reporting-dashboards/regional-dashboard.md) | **Working template with tests:** spend by region joined to the CRM funnel |
| | [Weekly dashboard with a watchdog](reporting-dashboards/weekly-dashboard-watchdog.md) | Staggered ingests and an alert before a broken dashboard reaches the client |
| | [Weekly dashboard from exports](reporting-dashboards/weekly-paid-dashboard-from-exports.md) | When there is no API: exports, goal hygiene, hypothesis backlog, decision log |
| **CRM & ABM** | [LinkedIn ABM → CRM](crm-abm/linkedin-abm.md) | Engaged companies → decision makers → CRM → Conversation Ad |
| **SEO & AEO** | [Technical SEO audit package](seo-aeo/technical-seo-audit.md) | A crawl triaged into a workbook and one ticket developers can act on |
| | [AI-answer visibility](seo-aeo/ai-answer-visibility.md) | Share of voice in ChatGPT, Perplexity and AI Overviews, turned into outreach |
| **Market intelligence** | [Ads Radar](market-intel/ads-radar.md) | Platform news collected three times a week, a weekly LLM digest, and a [monthly roll-up skill](market-intel/skills/ads-radar-monthly-digest/SKILL.md) |
| | [Competitor hiring monitor](market-intel/competitor-hiring-monitor.md) | Competitors' new marketing roles from public job boards |
| | [Demand index for marketing roles](market-intel/role-demand-index.md) | A weekly count of open roles from a public job API |
| | [Competitive one-pager](market-intel/competitive-one-pager.md) | A domain and its competitors on one page of charts, in hours |
| **How I work** | [Skill bodyguards](ops-patterns/skill-bodyguards.md) | Nine skills that protect all the others, for any topic: upkeep, audit, repair, tests, secrets, cost |
| | [Operating discipline](ops-patterns/operating-discipline.md) | Registry, cost model, targeted writes, secret scan |

## How the repo is organised

One folder per function. Inside each one:

```
<area>/<case>.md               what it does, with a diagram. Start here
<area>/skills/<name>/SKILL.md  Claude skills
<area>/make/*.blueprint.json   Make.com scenarios
<area>/<case>-template/        code with tests
```

`assets/` holds the pictures, `tools/` the diagram generator and the secret scan.

## How to use the files

- **Make.com blueprints** (`make/*.blueprint.json`): in Make, *Create a new scenario → ⋯ → Import Blueprint*. Reconnect your own connections and replace every `YOUR_…` placeholder before the first run.
- **Claude skills** (`skills/*/SKILL.md`): add the folder as a skill in Claude, or paste the file into a project's instructions. Each one says when it should be used.
- **Diagrams** (`assets/diagrams/`) are generated by [`tools/diagrams.py`](tools/diagrams.py). Edit the spec there and rerun to change them.
- **[`tools/scan_secrets.py`](tools/scan_secrets.py)** is the pre-commit check I run on everything before it leaves a private workspace. Use it on your own exports too.

**Stack:** Make.com · Claude API · Google Apps Script · Windsor.ai · Google Ads / Meta / LinkedIn / X / ChatGPT Ads · GTM / GA4 · HubSpot · Ahrefs · Google Sheets · Python

Licensed under [MIT](LICENSE).
