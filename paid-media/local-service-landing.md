# Landing pages for local service businesses

![Flow](../assets/diagrams/local-service-landing.svg)

Search ads for trades and local services often send a high-intent search like "replace gas
boiler" to a homepage that never mentions gas boilers. The contact form sits on another page or
another domain, and nobody can say whether a call came from an ad. Quality Score marks the page
"below average", clicks get more expensive, and the account looks like it doesn't work.

The client usually can't fix the main site fast: no developer, an agency holds the CMS, or the
owner is on a building site all day. So the page is built outside their stack. It is one static
file in their brand, on a domain the marketer controls, with tracking that works from the first
visit, and it is tested against the old destination under a stop rule agreed before launch.

![Template, desktop](../assets/screens/local-service-landing-template.png)

## What the skill covers

| Module | What it decides |
|---|---|
| [Brief and message map](skills/local-service-landing/references/01-brief.md) | Which job gets a page, which facts are verified, what the business doesn't do |
| [Page anatomy and copy](skills/local-service-landing/references/02-page-anatomy-and-copy.md) | Seven blocks in a fixed order, copy rules, optional dynamic H1 from a whitelist |
| [Design](skills/local-service-landing/references/03-design.md) | Borrow the brand, phone first, self-hosted font, performance budget |
| [Form and lead handling](skills/local-service-landing/references/04-forms-and-lead-handling.md) | Two required fields, webhook backend, lead log, speed to lead |
| [Analytics](skills/local-service-landing/references/05-analytics.md) | Event spec, primary vs secondary, consent mode trade-off, calls, offline outcomes, a verification checklist |
| [Hosting and launch](skills/local-service-landing/references/06-hosting-and-launch.md) | Where to host (and where not to), HTTPS, German legal basics, pre-launch QA |
| [Testing](skills/local-service-landing/references/07-testing-and-reading.md) | Why small accounts can't run significance tests, and the decision rule that replaces them |
| [Cases and benchmarks](skills/local-service-landing/references/08-cases-and-benchmarks.md) | The evidence behind the rules, each with its caveat |

## Rules that came out of real launches

- Write the stop rule before switching traffic. At 3% conversion and 15 clicks a day, detecting
  even a doubling takes about 100 days, so the test is a spend gate with an action for each
  outcome, not a p-value.
- For trades the phone is the main conversion: header, hero, sticky mobile bar. The form stays on
  the same page.
- Only verified facts go on the page: guild membership with its number, response times the
  business actually keeps, regulations with the date they apply from. The page also says what the
  business doesn't do, which filters out calls that waste the owner's time.
- GitHub Pages is fine for a preview, but GitHub's terms exclude sites run for commercial
  purposes. Paid traffic goes to Cloudflare Pages: free, unlimited bandwidth. Netlify's free plan
  pauses a project when its monthly credits run out, which is a bad surprise for a page with live ads.
- When ads move to a new domain, copy the ad group with only the new ads and pause the original.
  Paused ads pointing to the old domain got the new ones disapproved.

## Files

- [`skills/local-service-landing`](skills/local-service-landing/SKILL.md): the workflow and eight modules
- [`assets/template.html`](skills/local-service-landing/assets/template.html): one-file page with
  consent banner, Ads + GA4 events, enhanced conversions, click-ID capture and a webhook form,
  with `{{PLACEHOLDERS}}` for the brief
- [`scripts/qa_landing.py`](skills/local-service-landing/scripts/qa_landing.py): static
  pre-launch check (placeholders, tags before consent, legal links, tel: links, headings, images)
- [`scripts/sample_size.py`](skills/local-service-landing/scripts/sample_size.py): how many clicks
  a real A/B test would need

The first pages built this way went live in December 2026 for a heating and plumbing firm. The
result will be added when they reach the spend gate.
