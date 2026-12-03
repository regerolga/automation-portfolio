# Competitor conquesting playbook for B2B

![Playbook](../assets/diagrams/competitor-conquesting.svg)

Fourteen ways to take demand that already exists for a competitor, ranked by effect, cost and risk. Tactics that break platform rules or GDPR are not in the ranking; they sit in a separate table at the end, so the line is explicit.

I put this together after one more "steal your competitor's leads" post went viral on LinkedIn. Checking it against the platform docs showed the mechanics did not do what the post promised. That check is the first section, because it is the habit the whole playbook is built on.

Effect ratings are my judgement, not measured on a particular account. Numbers from agency blogs are marked as unverified.

## The myth worth taking apart first

The tactic: put a competitor's thank-you page URL into a Google Ads custom segment, submit a form there with a throwaway email so the page "exists", and you are now targeting people who just converted on their site.

- **What custom segments actually do.** A URL in a custom segment means "people who browse sites similar to these". Google states it is not a visitor list and not a placement on that URL ([Google Ads Help](https://support.google.com/adwords/answer/9069938)). The audience is modelled, not deterministic.
- **The thank-you URL adds almost nothing.** It has close to zero traffic, so the model leans on the site's topic. A product page URL gives the same or a stronger signal.
- **The throwaway email does nothing for targeting.** Its only effect is a fake lead in the competitor's CRM. That is the dirty part, not the targeting.
- **What is worth keeping:** a separate segment per competitor, and "we switched from X" testimonials in the creative. Both are in P1 below.

## Ranking

- **P1:** high effect, low risk, one person can launch it in 1–2 weeks.
- **P2:** works under conditions: a data budget, someone to watch the signals, the right category.
- **P3:** support and research. Feeds P1 with copy and timing, does not bring leads itself.
- **Risk:** L = no legal or reputational questions; M = depends on wording or region; H = breaks rules (none of those in this table).

| # | Tactic | Channel | Priority | Effect | Cost | Risk |
|---|---|---|---|---|---|---|
| 1 | Competitor brand + modifiers (alternative, vs, pricing, reviews) | Google / Microsoft Search | P1 | High | Medium | M (EU) |
| 2 | Comparison landing page per intent | Website | P1 | High | Medium | L |
| 3 | Company list of the competitor's customers | LinkedIn, Meta, Google | P1 | High | Medium | L |
| 4 | Custom segment per competitor: URLs + their branded searches | Demand Gen, YouTube, Display, PMax | P1 | Medium | Low | L |
| 5 | Negative keyword on the bare competitor brand | Search | P1 | Medium | Low | L |
| 6 | G2 Buyer Intent → LinkedIn Matched Audiences | LinkedIn | P2 | High | High | L |
| 7 | Trigger: competitor changes pricing | Search, social | P2 | Medium | Low | L |
| 8 | Trigger: competitor outage | Search | P2 | Medium | Low | M |
| 9 | YouTube placements on category review channels | YouTube | P2 | Medium | Medium | L |
| 10 | YouTube placements on the competitor's own channel | YouTube | P3 | Low | Low | L |
| 11 | Intent platforms (Bombora, 6sense) | ABM | P3 | Medium | High | L |
| 12 | Reddit threads and comments under competitor ads | Research | P3 | Insight | Low | L |
| 13 | Ad libraries: LinkedIn company Ads tab, Meta Ad Library, Google Ads Transparency Center | Research | P3 | Insight | Low | L |
| 14 | Auction Insights and Similarweb | Research | P3 | Insight | Low | L |

## P1: launch first

The five work as one system: the competitor search campaign lands on comparison pages, and the company list and custom segments follow the same people on social and YouTube.

**1. Competitor brand with modifiers.**
- Own campaign, one ad group per competitor, exact and phrase match. Split by intent: pricing, alternative, vs, reviews.
- In the EU and UK, keep the competitor's trademark out of the ad text. Under the Interflora test, even bidding on the brand can infringe if the ad leaves it unclear who the advertiser is. Your own brand goes in a headline.
- Set the kill line before launch: a cost per lead and a lead-to-SQL rate relative to your non-brand campaigns. Competitor clicks are expensive and turn into pipeline slowly.

**2. Comparison pages.**
- One page per competitor and intent. Pricing intent gets a total-cost table, problem intent gets a migration guide, validation intent gets review badges and quotes from customers who switched.
- Agency blogs quote 7.5%+ conversion for comparison pages, citing a landing-page vendor. Unverified; a reference point, not a target.
- Every claim about the competitor is a checkable fact with a date (price, feature). EU rules on comparative advertising require it.

**3. Company list of the competitor's customers.**
- Sources: a technology-lookup export for the competitor's product, plus the logos on their customers page and case studies, which cost nothing.
- LinkedIn needs 300 matched members to serve; the recommended list size is 1,000+ companies ([LinkedIn Marketing API docs](https://learn.microsoft.com/en-us/linkedin/marketing/usecases/matched-audiences/company-lists)). Layer job function and seniority on top.
- Exclude your own customers and the competitor itself.
- Creative: a switching story, a migration offer, a quote from a customer who left that competitor.

**4. Custom segment per competitor.**
- 5–7 specific product URLs of one competitor, not the home pages of ten sites.
- A separate segment built from searches: competitor brand + "alternative". It uses real queries and sits closer to intent than URLs.
- One segment, one ad group. Otherwise you cannot tell which segment worked.

**5. Negative on the bare competitor brand.**
- A search for the brand name alone is mostly people heading to their login or support page. Add it as an exact-match negative; test it only with a hard spend cap.

## P2: add when the conditions are there

**6. G2 Buyer Intent → LinkedIn.** Retarget on LinkedIn the accounts that viewed your G2 profile, your category, or ran a comparison with a competitor ([G2](https://company.g2.com/news/g2-integrates-with-linkedin-matched-audiences)). This is the honest version of the viral promise: the signal is observed, not modelled. Needs a G2 presence, traffic in the category, and a paid Buyer Intent subscription.

**7. Pricing-change trigger.** Watch competitor pricing pages (a page-change monitor, or a small Make scenario). A same-day alert is the reason to update ads and the comparison page. They raised prices: lead with total cost and price stability. They cut prices: lead with value, do not start a price war.

**8. Outage trigger.** A status-page aggregator sends alerts. During the outage, raise bids and budget on "[competitor] alternative" and "[competitor] down". Do not mention the outage in the copy; an ad about reliability and SLAs works, mocking someone's bad day comes back at you.

**9. Category review channels on YouTube.** Placements on channels that compare tools in your category. Unlike B2B brand channels, they usually have monetisation on. Use a short comparison or demo, not a brand film.

## P3: research that feeds P1

**10. The competitor's YouTube channel.** Only works if the channel is monetised, which B2B brand channels often are not. If it is, and the campaign will not run on a single placement, add the channel plus nine of its videos as separate placements.

**11. Bombora, 6sense.** Account-level intent on topics and competitors. Expensive and noisy at small budgets; makes sense with ABM across hundreds of accounts.

**12. Reddit.** Reddit ads have comments, and people often complain about the competitor under the competitor's own ads. Searching the competitor's name in the relevant subreddits gives you the pain points, in buyers' words, for the comparison page.

**13. Ad libraries.** The Ads tab on a LinkedIn company page shows live ads, and "why am I seeing this ad" reveals part of the targeting. Meta Ad Library and Google Ads Transparency Center do the same for their platforms. An ad that has run for months is a candidate for a working offer and angle, but check reach before you trust it (see the [hack bank](hack-bank.md#9-competitor-targeting-and-reach-from-the-eu-view-of-meta-ad-library)).

**14. Auction Insights and Similarweb.** Auction Insights on your own brand campaign is a ready-made list of who bids on you, which is the competitor list for tactic 1. Similarweb shows where a competitor's referral traffic comes from, so where they actually spend.

## Where the line is

Two questions draw the line: is the platform tool used for what it was built for, and does a third party get hurt? This is not legal advice; check disputed EU cases with a lawyer.

| Zone | Tactic | Why |
|---|---|---|
| Fair | All 14 tactics above | Public signals and standard platform tools |
| Grey | Competitor trademark in EU ad text | Interflora test: risk if it is unclear who advertises |
| Grey | "Better than X" without data | EU comparative advertising must be objective and verifiable |
| Grey | Mentioning a competitor's outage in copy | Legal, but hurts the advertiser's reputation |
| Out | Fake leads in a competitor's form | Pollutes their CRM and wastes their sales team's time |
| Out | Fake "employee" profile to export a company page's followers | Breaks LinkedIn's terms, the ad account can be banned |
| Out | Scraping followers' personal data into a contact list | No legal basis under GDPR in the EU; a list of company domains is fine |

## Use it as an audit checklist

- [ ] A separate competitor campaign, split by intent
- [ ] The bare competitor brand is a negative
- [ ] Competitor traffic lands on comparison pages, not the home page
- [ ] No third-party trademarks in EU ad text
- [ ] Custom segments split per competitor and measured per ad group
- [ ] A LinkedIn company list of the competitor's customers
- [ ] Auction Insights checked: who bids on the brand, and is it protected
- [ ] Pricing pages and status pages of the main competitors are monitored

## Files

- [`hack-bank.md`](hack-bank.md): fourteen less obvious tricks for Search Console, Google Ads, Meta, LinkedIn, Microsoft Ads and GA4, each checked against current documentation, plus the popular ones I threw out
- The account audit that uses this checklist: [`ad-account-audit`](ad-account-audit.md)

## Sources

Platform documentation first; agency blogs for tactics, with their numbers treated as unverified.

- [Google Ads Help: about custom segments](https://support.google.com/adwords/answer/9069938)
- [LinkedIn Marketing API: company lists](https://learn.microsoft.com/en-us/linkedin/marketing/usecases/matched-audiences/company-lists)
- [G2: LinkedIn Matched Audiences integration](https://company.g2.com/news/g2-integrates-with-linkedin-matched-audiences)
- [Search Engine Land: Google Ads placements guide](https://searchengineland.com/google-ads-placements-guide-websites-apps-youtube-462050)
- [Social Media Examiner: researching competitors' LinkedIn campaigns](https://www.socialmediaexaminer.com/linkedin-ads-how-to-research-competitors-campaigns/)
- [SaaS Hero: competitor conquesting for B2B SaaS](https://www.saashero.net/google-ppc/competitor-conquesting-strategy-b2b-saas/)
- [SaaSRise: targeting a competitor's customers](https://www.saasrise.com/blog/competitor-customer-targeting)
- [Dataslayer: competitor URLs in PMax custom segments](https://www.dataslayer.ai/blog/performance-max-custom-segments-competitor-urls)
- [AdMapix: competitor keywords in Google Ads](https://admapix.com/blog/best-practices/competitor-brand-keywords-google-ads)
