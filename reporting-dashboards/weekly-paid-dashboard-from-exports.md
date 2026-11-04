# Weekly paid dashboard from exports

![Flow](../assets/diagrams/weekly-paid-dashboard-from-exports.svg)

Not every ad platform has a connector. When the search ads data only comes as a manual export, the dashboard still has to be weekly, comparable and honest. This is how I built one for two products sharing one team: exports on Monday, web analytics through a connector daily, one dashboard with a product switcher.

## What holds it together

- **Closed windows only.** The current week is never compared; WoW runs on the last full week against the one before. Month-end projections use working days, not calendar days.
- **One target action per product.** Two products had different conversion goals. They are never summed into one "conversions" number.
- **Check the goal before the trend.** Early on, my analysis for one product used the wrong conversion goal, and every cost-per-demo figure had to be recalculated. A sudden jump in conversions with flat traffic is now flagged as a possible goal problem before anyone celebrates.
- **Non-product campaigns are excluded before any CPA.** Service-line campaigns that cannot produce the target action by design would otherwise drag the average.
- **Hypothesis backlog with one spec document per task.** Each spec stands on its own: a contractor can execute it without reading the others.
- **Decision log.** Results of each tested hypothesis go into a tab, and a short weekly note goes to the team.

## Files

- [`skills/weekly-paid-dashboard-from-exports`](skills/weekly-paid-dashboard-from-exports/SKILL.md): sources and their limits, windows, goal hygiene, dashboard blocks, backlog and decision log
- [`decision-log-to-telegram`](../ops-patterns/make/decision-log-to-telegram.blueprint.json): writes the decision log tab and posts the weekly note
