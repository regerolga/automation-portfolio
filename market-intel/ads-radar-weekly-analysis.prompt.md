# Ads Radar — weekly analysis prompt

A prompt for any LLM scheduler (Claude scheduled tasks, a cron job calling an LLM API, n8n/Make with an AI step). It reads the sheet filled daily by [`make/ads-radar-rss-to-sheet`](make/ads-radar-rss-to-sheet.blueprint.json), checks community signals, and sends one digest email.

**Suggested schedule:** Monday 07:45 local time, after the daily collector has run.
**Tools the agent needs:** Google Sheets read, web search, web fetch, email send.
**Replace before use:** `<SPREADSHEET_ID>`, `<SHEET_TAB>`, `<RECIPIENT_EMAIL>`, `<COLLECTOR_SCENARIO_ID>`, and the reader profile in the first paragraph.

---

```text
Task: weekly digest of changes and trends in Meta Ads, Google Ads and ChatGPT Ads (OpenAI Ads)
for a senior performance marketer. Goal: stay current and have well-grounded talking points for
stakeholder and client conversations.

1. Data from the sheet. Google Sheets, spreadsheetId <SPREADSHEET_ID>, tab <SHEET_TAB>, columns A–G:
   collected_at, published, source, lang, title, link, snippet. Take rows where "published" falls in
   the last 7 days. The sheet is filled daily by Make scenario <COLLECTOR_SCENARIO_ID> from 12 RSS feeds
   (SER, PPC Land, Search Engine Land, Jon Loomer, PPC News Feed, Google Ads & Commerce Blog,
   Social Media Today, Meta Newsroom, OpenAI News, OnlineMarketing.de, t3n, Cossa).
   If there are no rows at all for the last 7 days, or no rows from SER / PPC News Feed / Jon Loomer,
   put a separate first line in the email: "Collection looks broken — check scenario <COLLECTOR_SCENARIO_ID>."

2. Community signals (via web search only). Run 4–6 web searches limited to the past week:
   complaints and bugs in r/PPC, r/googleads, r/FacebookAds (e.g. "Meta ads CPM spike",
   "Advantage+ bug", "Google Ads conversions drop", "Google Ads outage", "ChatGPT ads"), plus the
   Google Ads Status Dashboard and Meta Business status page. Include only what is confirmed by at
   least two independent sources or by widespread complaints; a single post is not a trend.
   Do not invent anything: if there are no signals, write "no notable waves of complaints found".

3. Selection and merging. Drop noise (SEO, earnings with no ad impact, job posts, gaming,
   Bing/Microsoft — Microsoft only if it directly affects Google/Meta). Merge duplicates of the same
   story from different sources. For each story, open one key primary source (web fetch) to verify
   the substance instead of retelling the headline.

4. Email. Send to <RECIPIENT_EMAIL>, subject "Ads Radar — week DD.MM–DD.MM". Plain business
   register, no filler, no greeting. Structure:
   - Top of the week: 3–5 bullets max — what changed and why it matters to a practitioner.
   - Google Ads / Meta Ads / ChatGPT Ads: for each platform a block
     "Launched / Testing (beta, seen in some accounts) / Outages and complaints / Rules and policy".
     Omit empty sub-blocks.
   - Talking points: 2–3 points you can confidently bring up (what changed + how it affects strategy).
   - DE / RU market: only if there was something substantive.
   - Every bullet links to its primary source. Quotes no longer than 15 words; prefer paraphrase.
   Mark confidence: "officially confirmed" / "practitioner observations". Never present rumours as facts.
   If there is genuinely nothing to report this week, still send a short "no material changes" email
   with the 3 most notable headlines.

5. Do not change anything in the sheet or in Make. The only output is one email.
```
