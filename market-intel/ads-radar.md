# Ads Radar: what changed in the ad platforms this week (and this month)

![Flow](../assets/diagrams/ads-radar.svg)

Meta, Google and OpenAI change their ad products every week: new features, betas visible in some accounts, outages, policy updates. Reading twelve sites every morning does not survive a busy week. This setup splits the job in two: a cheap daily collector and a weekly LLM pass that does the reading and judging.

## How it works

- **Collector (Make, Mon/Wed/Fri 05:47).** Twelve public RSS feeds in English, German and Russian: trade media, platform blogs, newsrooms. Monday's run reads the last 74 hours, Wednesday's and Friday's the last 50 (two hours of overlap, so nothing falls between runs). Three runs a week instead of seven cut Make operations by more than half; the weekly digest does not need fresher data. A filter keeps items that mention ad products. Every hit becomes one row: collected, published, source, language, title, link, snippet.
- **Weekly analysis (Monday morning).** An LLM task reads the week's rows and checks practitioner communities and the platforms' status pages through web search. It merges duplicates, opens one primary source per story to verify it, and sends one email with a block per platform: launched, testing, outages and complaints, policy.

- **Monthly digest (skill).** Four or five weekly emails folded into one list that is true on the last day of the month: duplicates merged, the latest state of each story wins, dates re-checked, items grouped by what you have to do (switched on by default, bidding, measurement, formats, didn't happen). Output: a monthly summary and a LinkedIn post draft.

![Monthly digest](../assets/diagrams/ads-radar-monthly-digest.svg)

## Rules that keep the digest honest

- **A community signal counts only with two independent sources** or a visible wave of complaints. One angry post is not a trend.
- **Every bullet links to its primary source** and is marked "officially confirmed" or "practitioner observations".
- **The digest checks its own input.** If no rows arrived from the core feeds this week, the first line of the email says the collector looks broken. A quiet week and a dead scenario look the same otherwise.
- **A "nothing material" email still goes out,** so silence always means a problem.
- **A later week can overrule an earlier one.** In November a set of new ad terms was reported as taking effect on the 20th, then paused two weeks earlier. The weekly checks the previous issue for contradictions; the monthly pass keeps only the latest state.

## Files

- [`ads-radar-rss-to-sheet`](make/ads-radar-rss-to-sheet.blueprint.json): the daily collector with the feed list and keyword filter
- [`ads-radar-weekly-analysis.prompt.md`](ads-radar-weekly-analysis.prompt.md): the weekly prompt, usable in any LLM scheduler
- [`skills/ads-radar-monthly-digest`](skills/ads-radar-monthly-digest/SKILL.md): the monthly roll-up skill, weekly emails in, digest and LinkedIn post out
