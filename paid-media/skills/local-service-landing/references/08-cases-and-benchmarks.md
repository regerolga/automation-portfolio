# 8. Cases and benchmarks

What the rules in this skill rest on. Each entry says what was measured, what it supports, and why
it shouldn't be over-read. Re-check numbers before quoting them to a client; most of these are
vendor studies.

## Conversion rate benchmarks

| Source | Finding | Use it for | Caveat |
|---|---|---|---|
| Unbounce Conversion Benchmark Report 2024 (41K pages, 57M conversions) | Median landing page conversion rate 6.6% across industries; commercial and professional services 6.1%, with repair and maintenance pages converting almost 3x better than home renovation pages | Setting expectations: repair-type intent converts better than renovation-type intent | Unbounce customers only, mostly US, all conversion types mixed. Not a target for a single small account |
| Unbounce 2020 report, home improvement | Median 2.6%, top quartile 19.5% | Shows how wide the spread is | Older data, different method from 2024 |

https://unbounce.com/conversion-benchmark-report/ · https://unbounce.com/industry/home-improvement/

## Calls matter more than forms in home services

| Source | Finding | Use it for | Caveat |
|---|---|---|---|
| Invoca Home Services Lead Conversion Benchmarks, July 2026 | 52% of calls to home service businesses answered by a person; about 40% of answered calls are real job opportunities; 45% of those convert on the call. Lifting each by 5 points gives ~38% more conversions at the same call volume | Arguing for staffed ad hours and call handling before more spend | US data from a call-tracking vendor |
| Invoca, older industry stats page | Calls convert to 10-15x more revenue than web leads | Why the phone is the primary CTA | Widely repeated, original source old; use as direction only |

https://invoca.com/reports/the-invoca-home-services-lead-conversion-benchmarks-report-2026

## Speed to lead

| Source | Finding | Use it for | Caveat |
|---|---|---|---|
| Oldroyd, McElheran, Elkington, "The Short Life of Online Sales Leads", HBR 2011 (1.25M leads, 42 companies) | Firms trying to contact a lead within an hour were nearly 7x as likely to qualify it as firms trying an hour later, and 60x+ as likely as firms waiting 24 h | Putting the response promise in the hero and routing alerts to whoever answers | 2011, US, mostly larger firms. The direction has held up; the multipliers are dated |

## Page speed

| Source | Finding | Use it for | Caveat |
|---|---|---|---|
| Deloitte / 55 for Google, "Milliseconds Make Millions" (37 brands, EU + US, 4 weeks) | 0.1 s faster mobile site: on lead-gen sites more users reached the form submission page (+21.6%) and bounce on lead-gen information pages improved 8.3% | The performance budget: inline CSS/JS, self-hosted font, no frameworks | Commissioned by Google; correlational; large brands, not local trades |

https://web.dev/case-studies/milliseconds-make-millions

## Forms

| Source | Finding | Use it for | Caveat |
|---|---|---|---|
| Venture Harbour (multi-step forms) | Own consulting form 0.96% → 8.1% after switching to multi-step; BrokerNotes 11% → 46% | A test idea when the form is long | Venture Harbour sells a multi-step form tool; selected wins |
| CXL, "Should You Really Reduce Form Fields?" | Removing three of nine fields cut conversion by 14% in a documented test | Don't cut qualifying fields blindly; measure qualified leads | Single test, different industry |
| HubSpot analysis of 40K landing pages | Little drop in conversion as single-line text fields increase; multiple dropdowns associated with lower conversion | Keep selects optional and few | Correlation across very different pages |
| Optimizely field notes (B2B) | Fewer fields plus clearer hero: +42% leads; the team flagged a possible lead-quality cost of going from 9 to 3 fields | Same caveat as CXL: watch quality | B2B software, not trades |

## Reviews and trust

| Source | Finding | Use it for | Caveat |
|---|---|---|---|
| BrightLocal Local Consumer Review Survey 2026 | 97% of consumers read reviews for local businesses; expectations for star ratings and recent reviews rose; replying to reviews is expected | Show a real, current rating with a link; never invent one | US/UK consumer panel |

## Measurement and consent

| Source | Finding | Use it for |
|---|---|---|
| Google, consent mode overview (developers.google.com) | Basic mode blocks tags until consent and uses a general model; advanced mode loads tags with denied defaults and allows an advertiser-specific model | Choosing the consent mode |
| Third-party CMP guides (e.g. Enzuzo) | Advertiser-specific conversion modeling needs ~700 ad clicks in 7 days per country/domain | Why small accounts gain little from advanced mode |
| VG Hannover, 2025 (10 A 5385/22), reported by the Lower Saxony data protection authority | A cookie banner where rejecting is harder than accepting is unlawful; a visible "reject all" is required | Banner design in Germany |
| Google Ads help, enhanced conversions for leads | Recommended goals: Qualified lead / Converted lead; regular, ideally daily uploads; uploads moved to the Data Manager API from 15 June 2026 | Offline outcome pipeline |
| Google Ads help, custom experiments | A 50/50 split controls auction eligibility, not equal impressions or spend | Interpreting split tests |

## Hosting

| Source | Finding | Use it for |
|---|---|---|
| GitHub Docs, "GitHub Pages limits" | Pages is not meant to be used as free hosting for an online business or a site aimed at commercial transactions | Prototype on Pages, host paid-traffic pages elsewhere |
| Cloudflare Pages pricing | Free plan: unlimited bandwidth and requests, 500 builds/month, custom domains | Default production host |
| GitHub Docs, HTTPS for Pages | Enforce HTTPS becomes available after the certificate is provisioned; re-adding the domain restarts provisioning | Launch troubleshooting |

## Field notes from real launches (anonymised)

First case: a heating and plumbing firm in a large German city, December 2026. Two pages (pipe
riser replacement for apartment buildings; gas boiler replacement for homes and commercial
buildings) built from the brand of the main site, each on its own domain, hosted as static pages,
form posted to an automation webhook, Ads tag + GA4 with basic consent.

What happened at launch, and the rule it produced:
- The certificate for the second domain took longer than the first → don't switch ads before
  `https://` loads cleanly; schedule the check, don't wait for it.
- New ads were disapproved because paused ads in the same ad groups still pointed to the old
  domain → copy the ad group with only the new ads, pause the original.
- Mobile traffic had been cut by a bid adjustment before launch; restored for the test →
  freeze bid adjustments for the test window, otherwise the before/after comparison is broken.
- Headline punctuation reviewed by the account owner → house style rule in [copy](02-page-anatomy-and-copy.md).
- Results: test running against a pre-registered gate (€300 of spend, KPI 1-2 qualified calls or
  forms). To be added here when the gate is reached.
