# 6. Hosting, domain, legal, launch QA

## Where to host

| Option | Cost | Good for | Watch out |
|---|---|---|---|
| **Cloudflare Pages** (Git or direct upload) | Free tier | Production landing pages | Unlimited bandwidth on the free tier, certificates issue automatically. An apex domain needs the domain's nameservers moved to Cloudflare; keep the old host live until the switch has propagated, so there is no downtime |
| **Netlify** | Free tier | Same, plus built-in form handling | Free plan is credit-based (300 credits/month, a production deploy costs 15); when credits run out the project is paused until the next cycle. Risky for a page that receives paid traffic |
| **GitHub Pages** | Free with public repos | Prototypes and previews | GitHub's terms say Pages is not meant to host a site that runs an online business or is aimed at commercial transactions. Fine for a demo; move paid traffic to Cloudflare Pages or Netlify |
| Path or subdomain on the client's site | — | When the client's host allows static uploads | You depend on their access and their consent banner |

Keep the page in a Git repo either way: every copy change is a commit, which is your change log.
If the repo is public, it contains nothing but the page: no keys, no client data, no notes.

## Domain

- **Own domain** (`brand-service.tld`): fastest to launch and fully under your control. The
  brand name in the domain keeps trust; a pure keyword domain looks like a lead-reseller.
- **Subdomain** (`service.client.tld`): best trust and keeps one cookie context, but needs a DNS
  record from the client.
- Register the domain in the name of whoever will own it after the test. Put a reminder to renew
  or cancel at the end of the test window.
- DNS for apex domains on static hosts: A/AAAA records (GitHub Pages) or a CNAME/flattened record
  (Cloudflare). Add `www` and let it redirect.

## HTTPS

- The certificate is issued after the DNS check passes; it usually takes minutes, sometimes up to
  about an hour. "Enforce HTTPS" can't be ticked before that.
- If it's stuck: remove and re-add the custom domain to restart provisioning; check for a CAA
  record that excludes Let's Encrypt; make sure a CDN proxy isn't in front of a host that needs
  to see the origin (on Cloudflare DNS: grey-cloud the records for GitHub Pages).
- Don't put the new URL into ads until `https://` loads without a warning. Ads with a broken URL
  get disapproved and lose their review time.

## Legal (Germany as the reference market; check local equivalents)

- **Imprint** (Impressum, § 5 DDG): a business site needs one, reachable in two clicks. Link to
  the client's existing imprint page if it covers the company; the landing page belongs to the
  same business.
- **Privacy policy**: link the client's policy and make sure it covers Google Ads, GA4, the form
  processor (webhook / form service) and the host. If it doesn't, the client updates it before
  launch.
- **Consent** (§ 25 TDDDG + GDPR): non-essential cookies and Google tags only after consent;
  reject as easy as accept.
- **Fonts and assets self-hosted** (see [design](03-design.md)).
- **Claims**: guild membership, certifications, ratings: only true and current. Regulatory
  statements dated and sourced.
- Not legal advice; when in doubt the client's lawyer decides.

## Indexing

- Ad landing pages that duplicate the main site's content: `noindex` is reasonable and avoids
  competing with the main site in organic search. AdsBot still crawls a `noindex` page for
  Quality Score. Don't block AdsBot in `robots.txt`.
- If the page is genuinely unique and the client wants organic traffic too: index it and link
  it from the main site.

## Pre-launch QA

Run `python3 scripts/qa_landing.py path/to/index.html` and fix every FAIL. Then by hand:

- [ ] 390 / 768 / 1440 px screenshots: no horizontal scroll, nothing overlaps, mobile bar
      doesn't hide the cookie buttons.
- [ ] Every `tel:` link dials the right number on a phone.
- [ ] Messenger link opens the right chat.
- [ ] Imprint, privacy, main-site links open (200, not 404).
- [ ] Tracking verification checklist in [analytics](05-analytics.md) passed, test lead logged.
- [ ] Page speed: PageSpeed Insights mobile, LCP < 2.5 s, CLS < 0.1.
- [ ] The final URL in each ad points to the new page, with the final URL suffix.
- [ ] Change log entry: what changed, when, which ads, rollback path.

## Switching ads to the new page

- Google allows one website per ad group: if paused ads in the group still point to another
  domain, new ads can be disapproved. Safest path: copy the ad group, keep only ads with the new
  URL in the copy, pause the original group. Rollback is re-enabling the original.
- Every edited ad goes back into review (usually < 1 working day). Plan the switch for the
  evening before a working day, not Friday afternoon.
- Account-level sitelinks still point to the old site; check they don't contradict the page.
