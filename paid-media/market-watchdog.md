# Market-relative watchdog for a multi-market account

![Flow](../assets/diagrams/market-watchdog.svg)

This started as a take-home assignment for a performance marketing role: a big lead-gen account taken over from someone else, many markets, everything done by hand. How do you make it more local and catch the expensive parts sooner without more hours in the week?

Working through the data, four things decided the design:

- **Markets differ several-fold in cost per qualified lead.** Comparing a cell with the account average says more about the market than about the ad.
- **The cheapest concept overall was the cheapest in only a minority of markets.** Running one "winning" concept everywhere leaves money on the table in most of them.
- **Ads were rebuilt every month under new names.** The creative refreshed, the learning did not: the only thing that carried over from month to month was the naming convention. So the convention became the input.
- **The export had holes:** rows with no country, lead campaigns with spend and no result. A watchdog that trusts its input repeats those holes as findings.

## How it works

- **Daily control.** Every market × concept cell, month to date, against the rolling median of its own market. Twice the local rate or more is `over`; a cell that was `over` last month and still gets budget is flagged again, with what it has paid above the market rate. Below a volume threshold a cell is `learning` and is not judged.
- **Monthly concept choice.** Over the last closed months, which concept to lead with in each market, the runner-up, and how wide the gap is between the best and the worst.
- **Data quality first.** What was filled in from the names, what conflicted, what spend has no result row. Those numbers sit next to the findings so nobody acts on a hole.
- **People decide.** The script writes no changes to the account. Decisions go into a log the script never overwrites.

## Files

- [`market-watchdog-template/`](market-watchdog-template/): Google Apps Script template, synthetic sample account, 12 tests. Written from scratch; no data from the assignment is in it.

## What I would add on a real account

- A holdout before trusting the monthly pick: keep one market on its old concept for a month.
- Creative-level fields (format, length, call to action) as a second cut, once the concept level is stable.
- Writing the decision log back as a change log, so the weekly report can show what changed next to what moved ([campaign change log](campaign-change-log.md)).
