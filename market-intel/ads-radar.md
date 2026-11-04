# Ads Radar: what changed in the ad platforms this week

![Flow](../assets/diagrams/ads-radar.svg)

Meta, Google and OpenAI change their ad products every week: new features, betas visible in some accounts, outages, policy updates. Reading twelve sites every morning does not survive a busy week. This setup splits the job in two: a cheap daily collector and a weekly LLM pass that does the reading and judging.

## How it works

- **Daily collector (Make, 05:47).** Twelve public RSS feeds in English, German and Russian: trade media, platform blogs, newsrooms. Each run reads items from the last 26 hours (a two-hour overlap, so nothing falls between runs). A filter keeps items that mention ad products. Every hit becomes one row: collected, published, source, language, title, link, snippet.
- **Weekly analysis (Monday morning).** An LLM task reads the week's rows and checks practitioner communities and the platforms' status pages through web search. It merges duplicates, opens one primary source per story to verify it, and sends one email with a block per platform: launched, testing, outages and complaints, policy.

## Rules that keep the digest honest

- **A community signal counts only with two independent sources** or a visible wave of complaints. One angry post is not a trend.
- **Every bullet links to its primary source** and is marked "officially confirmed" or "practitioner observations".
- **The digest checks its own input.** If no rows arrived from the core feeds this week, the first line of the email says the collector looks broken. A quiet week and a dead scenario look the same otherwise.
- **A "nothing material" email still goes out,** so silence always means a problem.

## Files

- [`ads-radar-rss-to-sheet`](make/ads-radar-rss-to-sheet.blueprint.json): the daily collector with the feed list and keyword filter
- [`ads-radar-weekly-analysis.prompt.md`](ads-radar-weekly-analysis.prompt.md): the weekly prompt, usable in any LLM scheduler
