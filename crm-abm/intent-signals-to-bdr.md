# Intent signals → BDR tasks, with a holdout

![Flow](../assets/diagrams/intent-signals-to-bdr.svg)

From a take-home growth plan for a B2B product company: more pipeline for a new product with a small budget and no new headcount. One of the initiatives was not a channel at all. The company already had sales development reps and already collected product and website signals; nobody joined the two. The proposal: route accounts that show buying signals to the existing reps every morning, with a short brief, and keep a holdout so the effect can be measured instead of assumed.

## How it works

**The score lives in the CRM, not in the scenario.** HubSpot calculates `signal_score` per company from what it already has: product events synced from the app (workspace created, teammates invited, a plan limit reached), pricing-page visits in the last 7 days, third-party intent where available (G2 Buyer Intent), and fit (size, industry). A text property `signal_reasons` lists what fired, in plain words. Keeping the rule in the CRM means sales can read it and argue with it.

**The scenario runs on weekdays at 07:30:**

1. Searches companies above the score threshold that are not customers and were not routed in the last 90 days, sorted by score. The daily limit equals what the reps can actually call that day.
2. **Holdout accounts** (a fixed slice, see below) are logged and marked, and get no task.
3. **Accounts with an owner** go to Claude for a one-line brief: why now, which role is likely to care, an opening sentence. The prompt allows only the facts passed in and forbids mentioning tracking. The brief and the raw signals become a HubSpot call task for the owner, due tomorrow.
4. **Accounts without an owner** are logged for RevOps instead of being dropped.
5. Every account gets `signal_routed_at`, and every row goes into a log sheet: date, group, company, score, signals, owner, brief.

## Measuring it

- **Holdout.** A HubSpot workflow sets `holdout_group = true` for about 10% of companies when they are created (for example, record ID ending in 0). Fixed at creation, so nobody picks which accounts "deserve" a call.
- **Readout every two weeks:** meetings booked within 30 days of the signal date, routed vs holdout, from the log sheet joined to the CRM's meeting records.
- **Kill line, written before launch:** if after about 150 routed accounts the routed group books no more meetings than the holdout, the score is wrong or the brief does not help. Stop and look at which signals the booked meetings actually had before changing anything else.
- The brief is judged by the reps, not by me: one question in the weekly sales sync, "did the brief change what you said?"

## What has to exist first

| Property (company) | Type | Set by |
|---|---|---|
| `signal_score` | number | HubSpot score property |
| `signal_reasons` | single-line text | workflow, from the same events |
| `signal_routed_at` | date | this scenario |
| `holdout_group` | boolean | workflow at creation |

Plus a HubSpot private app token with read access to companies and write access to companies and tasks, an Anthropic API key, and a log sheet with eight columns.

## Files

- [`intent-signals-to-bdr-tasks.blueprint.json`](make/intent-signals-to-bdr-tasks.blueprint.json): the Make scenario. Built for this portfolio from the plan, not exported from a running account: import it, replace every `<…>` placeholder, reconnect Google Sheets, and run it once with a limit of 1.

## Limits

- The score is a rule, not a model. It is meant to be replaced once there are enough booked meetings to learn from.
- HubSpot's search API returns at most 100 records per call; with a daily limit sized to rep capacity that never matters, but a bulk backfill would need paging.
- If the task call fails, the run stops before the account is marked, so it comes back the next morning. A failed brief call does the same.
