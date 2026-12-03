# Hack bank: less obvious tricks that hold up

Companion to the [competitor conquesting playbook](competitor-conquesting.md). Fourteen tricks collected from r/PPC, trade blogs and LinkedIn posts, each checked against the platform's own documentation or a recent source in November 2026.

- **In:** not obvious, works in the current interface, and gives data or a lever you do not get by default.
- **Out:** basic account hygiene, anything against platform rules, and anything whose effect rests on one vendor's number. Those are listed at the end with the reason.

## Search Console, SEO and GEO

### 1. Long queries that look like prompts
- **How:** Performance → Search results → Add filter → Query → Custom (regex) → `^(?:\S+\s+){7,}\S+$` (queries of 8+ words). Take the ones with many impressions and a low CTR, and add a direct answer to the page that already ranks.
- **Why it works:** AI Mode logs the first prompt and the follow-ups as search queries, and they show up in the report ([Practical Ecommerce](https://www.practicalecommerce.com/filter-ai-mode-prompts-in-search-console)).
- **Limit:** Google anonymises rare queries, and conversational ones are almost always rare, so the sample is understated ([SEJ](https://www.searchenginejournal.com/how-to-track-google-ai-mode-traffic-in-search-console/586194/)). These are Google queries, not ChatGPT: this does not measure visibility in other LLMs.

### 2. Non-branded filter + a comparison regex
- **How:** turn on the Non-branded queries filter in Performance and add Query → Custom (regex) → `\b(vs|versus|alternative|alternatives|compare|comparison|competitor)\b`. You get comparison demand where the site already shows up: the topic list for comparison pages.
- **Status:** the branded filter launched on 20 Nov 2025 ([Google](https://developers.google.com/search/blog/2025/11/search-console-branded-filter)) and has been available to all eligible sites since March 2026. It needs a domain property and enough query volume.
- **Limit:** the brand classification is done by AI and can be wrong. Search Console regex is RE2: no lookahead, no backreferences, and a broken pattern quietly returns zero rows with no error.

### 3. AI Overviews and AI Mode impressions report
- **How:** Performance → Generative AI features. See which pages get impressions in AI answers and compare with their normal clicks.
- **Status:** announced 3 Jun 2026, rolled out in stages ([Google](https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports)). Breakdowns by page, country, device and date.
- **Limit:** no queries in the report, and the data is not in the API or bulk export (checked 11 Aug 2026). Trick 1 stays the only way to see the wording.

### 4. Bulk export to BigQuery instead of 1,000 rows
- **How:** Settings → Bulk data export → Google Cloud project ID. The service account `search-console-data-export@system.gserviceaccount.com` needs both BigQuery Job User and Data Editor. With one role the export fails silently.
- **What you get:** the UI gives 1,000 rows, the API and Looker Studio up to 50,000 a day, bulk export every row except anonymised ones ([Google](https://developers.google.com/search/blog/2023/02/bulk-data-export)). The long tail from trick 1 becomes visible in full.
- **Limit:** the export is free, BigQuery storage and queries are not. History starts on the day you set it up, so set it up early.

## Google Ads

### 5. Separate AI Max traffic in analytics and the CRM
- **How:** add the new ValueTrack parameter `{search_term_matchtype}` to the tracking template next to `{matchtype}`. `matchtype` = e/p/b with `search_term_matchtype` = a means an AI Max expansion, not your keyword ([PPC News Feed](https://ppcnewsfeed.com/ppc-news/2026-11/new-value-track-parameter-isolates-ai-max-traffic/)).
- **What you get:** lead quality from AI Max judged in the CRM, not in Google's report. In B2B that is the argument for or against AI Max.
- **Status:** the parameter appeared in November 2026; the API has the AI_MAX value in `SearchTermMatchType` ([Google Ads API](https://developers.google.com/google-ads/api/reference/rpc/v25/SearchTermMatchTypeEnum.SearchTermMatchType)). Data collects only from the day the template changes.

### 6. Performance Max search terms and negatives
- **How:** pull the PMax search terms report weekly and add campaign-level negatives, up to 10,000 per campaign. Check the channel report for where the money goes.
- **Status:** negatives and the search terms report are available to all PMax campaigns, including through the API ([Google](https://support.google.com/google-ads/answer/16451273)).
- **Limit:** negatives apply to Search and Shopping only, not Display or YouTube. The report does not show every query.

### 7. Paid & organic: where you pay for what you already rank for
- **How:** link Search Console to Google Ads (Tools → Data manager → Search Console) and open the Paid & organic report ([Google](https://support.google.com/google-ads/answer/7529561)). Look for queries where the site is top in organic and still buys the click, and the reverse.
- **What you get:** candidates for a cannibalisation test, and SEO briefs from paid queries that convert.
- **Limit:** organic data starts on the link date, no history. Stop bidding on what you find only through a test (trick 8).

### 8. Conversion Lift from $5,000
- **How:** run a Conversion Lift study on Search or PMax. With the switch to a Bayesian method the minimum dropped from roughly $100,000 to $5,000 ([PPC Land](https://ppc.land/google-lowers-incrementality-testing-threshold-to-5-000-for-advertisers/)).
- **What you get:** incrementality of brand search and PMax without a manual geo split.
- **Limit:** needs at least 1,000 observed conversions ([Search Engine Land](https://searchengineland.com/google-opens-conversion-lift-to-search-and-performance-max-494195)), and a read needs 150 conversions in the test group and 65 in control ([Google](https://support.google.com/google-ads/answer/16627074)). In B2B with an expensive lead, the conversion floor bites before the budget floor.

## Meta Ads

### 9. Competitor targeting and reach from the EU view of Meta Ad Library
- **How:** pick an EU country in Meta Ad Library and open the details of a competitor ad. For any ad shown in the EU you get the selected targeting (age, gender, included and excluded locations), estimated EU reach and the payer. This is a DSA Article 39 requirement.
- **What you get:** which countries and ages a competitor actually runs a creative against, and which markets they exclude. High-reach creatives tell you more than long-running ones (see the list at the end).
- **Limit:** outside the EU, commercial ads show neither reach nor spend. Custom and lookalike audiences are not disclosed. Budget from reach × frequency × CPM is an order of magnitude at best.

### 10. Incremental attribution as a second column
- **How:** without changing optimisation, Ads Manager → Columns → Compare attribution settings → Incremental Attribution. Delivery stays the same; the report adds Meta's estimate of conversions caused by the ad.
- **What you get:** retargeting and warm-audience campaigns usually lose the most. A fast way to find what deserves a real lift test.
- **Limit:** it is Meta's model, not an independent test. In tests published by a measurement vendor, optimising for incremental attribution beat the standard setting in 43% of cases ([Haus](https://haus.io/blog/meta-is-changing-its-attribution-settings-heres-what-you-need-to-know)). Do not switch optimisation on blind.

## LinkedIn and Microsoft Ads

### 11. Competitor impressions and targeting in LinkedIn Ad Library
- **How:** search a competitor's ads in LinkedIn Ad Library filtered by an EU country, even if your market is elsewhere. For ads whose targeting includes the EU you see run dates, an impression range, the split by country and the chosen targeting. Non-EU countries, such as the US share, appear in that split too.
- **What you get:** not just the creative but where the impressions go.
- **Limit:** ranges, not exact numbers. Ads that do not target the EU carry none of this.

### 12. Thought Leader Ads with posts from people outside the company
- **How:** in Campaign Manager, find any member's post (a customer, an expert, a partner) by name or URL and request permission to sponsor it. The author approves or declines.
- **What you get:** a customer's review in their own post, shown to your ICP, reading like organic. Available since March 2024; most B2B advertisers still only sponsor their CEO's posts.
- **Limit:** a paid author must add a partnership label. The "1.7–5× higher CTR" figures from vendor blogs are a hypothesis to test, not an expectation.

### 13. LinkedIn data in Microsoft Ads search
- **How:** in Microsoft Ads search campaigns, add LinkedIn profile targeting: company, industry, job function and, since June 2026, seniority (ten levels, CXO to Entry). Bid up for the segments you want, down for the rest.
- **What you get:** search intent plus a professional profile, which Google Ads does not offer. Seniority became available to everyone in August 2026 ([Microsoft](https://preview-about.ads.microsoft.com/en/blog/post/august-2026/ai-max-for-search-and-other-product-news-for-august-2026)).
- **Limit:** in Search, DSA and Shopping this is only a bid adjustment; the ad still shows to everyone. Restricting delivery is possible only in Audience campaigns. Vendor claims of "+64% conversions" are not confirmed independently.

## Analytics

### 14. Raw GA4 events in BigQuery for free
- **How:** Admin → Product links → BigQuery links, daily export. Exclude noisy events in the link settings to stay under the limit.
- **What you get:** unsampled event-level data, a join to the CRM on client_id and UTM, history beyond GA4's 14-month retention. Without it, trick 5 cannot be tied to lead quality.
- **Limit:** a standard property can export 1 million events a day. If it keeps going over, the export stops and missed days are not backfilled ([Google](https://support.google.com/analytics/answer/9823238)). No history before the link; streaming export has no limit but costs money.

## Thrown out

| What people recommend | Why it is not here |
|---|---|
| Turn off search partners, use Presence-only location, clean negatives regularly | Account hygiene, not a trick. Already on the audit checklist in the playbook |
| Duplicate a strong ad inside the same Meta ad set | One opinion on r/PPC, nothing to back it |
| Device bid adjustments of −30…−40% under Smart Bidding | Disputed in the same thread: with Smart Bidding only −100% is guaranteed to apply |
| "An ad running 60+ days is a winner" | Overstated. With a campaign-level budget an ad can stay active for months with almost no impressions, and a long retargeting run proves nothing. In the EU, reach is the better signal (trick 9) |
| A competitor's exact budget from Ad Library | Commercial ad spend is not published. Any exact figure from a tool is a model |
| Performance Max or "raise your Ad Rank" as a hack | Listicle advice with no mechanics |
| Antidetect browsers, bought ad accounts, fake leads at a competitor | Dishonest and against platform rules. See "Where the line is" in the playbook |
