# 5. Analytics and conversion tracking

Goal: every lead that came from an ad is counted once, in the right conversion action, with the
click ID attached, and the count can be checked against the lead log.

## Event spec

| Action on page | GA4 event | Google Ads conversion | Ads role | Notes |
|---|---|---|---|---|
| Form submitted successfully | `generate_lead` (+ `form_id`) | Lead form (Submit lead form), with enhanced conversions | **Primary** | Fire only after the backend accepted the post |
| Call from the ad's call asset, ≥ 60 s | — | Calls from ads | **Primary** | Needs the call asset with call reporting on |
| Click on a `tel:` link | `contact_phone_click` | Phone click | Secondary | On desktop it's a click, not a call. Use as a signal, never as a bid target |
| Click on a messenger link | `whatsapp_click` (or the messenger's name) | — or Secondary | Secondary | Real conversations happen outside the page |
| Click on `mailto:` | `contact_email_click` | — | — | Rare, informational |
| Lead qualified by the business | — | Qualified lead (offline / enhanced conversions for leads) | Primary once volume allows | From the lead log, uploaded daily or weekly |
| Job won | — | Converted lead, with value | Primary for value bidding later | Same path |

One primary conversion per real-world action. If GA4 imports and the Ads tag both count the form,
one of them is secondary. Decide before launch and write it in the change log.

## Implementation pattern (no tag manager)

The template does it in ~40 lines of inline JS:
1. Consent banner. Until "accept", no Google script loads.
2. On accept: set consent to granted, load `gtag.js` with the Ads ID, `config` the Ads ID with
   `allow_enhanced_conversions: true` and the GA4 measurement ID.
3. Listeners on `a.tel`, `a[href*="wa.me"]`, `mailto:`.
4. On form success: `gtag('set','user_data',{email, phone_number})`, then the Ads conversion with
   the form label, then `generate_lead` to GA4.

Use the client's **existing** Ads tag ID and GA4 property so the new page's data sits next to the
old destination's. Add the new domain to the Google tag's domain list (cross-domain) if visitors
can move between the landing page and a form on the main site.

## Click IDs and UTMs

- Auto-tagging on in the Ads account.
- On landing, read `gclid`, `gbraid`, `wbraid`, `utm_source`, `utm_medium`, `utm_campaign`,
  `utm_term` from the URL, store in `sessionStorage`, and send them with the form.
- Use a final URL suffix on campaign level for UTMs (`utm_source=google&utm_medium=cpc&utm_campaign={campaignid}&utm_term={keyword}`)
  so every ad carries them without editing ads.
- The lead log keeps the `gclid`; that row can later become an offline conversion.

## Consent: what it costs and what to choose

- **Basic mode** (template default): tags don't load until consent. Visitors who reject are
  invisible to Ads and GA4. Google models some of the gap with a general model.
- **Advanced mode**: tags load with consent denied and send cookieless pings, which allows an
  advertiser-specific conversion model. Google's own documentation describes the difference.
- Practical point for small local accounts: advertiser-specific modeling needs a traffic
  threshold that third-party guides put at about 700 ad clicks in 7 days per country and domain.
  A €20-30/day account never gets there, so advanced mode buys little and adds legal debate.
  Start with basic; revisit if the account grows.
- Whatever you choose, the reject button is as visible as accept. A German administrative court
  confirmed this in 2025 (see [cases](08-cases-and-benchmarks.md)). This is not legal advice;
  the client's privacy counsel has the final word.
- Read the consent gap: Ads clicks vs GA4 `google / cpc` sessions per day. A ratio of 3-5x is
  typical for a German site with a fair banner; a sudden change means the banner or tag broke.

## Calls

- **Calls from ads**: call asset with call reporting; counts calls ≥ the length you set (60 s is a
  good default for trades). Works without touching the page.
- **Website call conversions** with a Google forwarding number swapped onto the page: only where
  the feature is available in the client's country; it replaces the visible number for ad
  visitors. Clients often dislike unfamiliar numbers; ask first.
- **Third-party call tracking** (number pools): when calls are the main channel and volume
  justifies the cost. Not needed for a first test.
- Asset report trap: "clicks" on the call or messenger asset in the Assets report are clicks on
  ads that showed the asset, not taps on the button. Real taps: Campaigns → Segment → Click type
  (Mobile clicks-to-call, Messages).

## Offline outcomes (when leads start coming)

- Create **Qualified lead** and **Converted lead** conversion actions (Google's recommended goal
  categories for lead gen) and feed them from the lead log: by `gclid` (offline conversion
  import) or, preferably, with **enhanced conversions for leads** (hashed email/phone matched to
  the form's `user_data`). Google recommends regular, ideally daily, uploads.
- Upload paths change: Google moved offline imports and enhanced-conversions-for-leads uploads to
  the Data Manager API in June 2026. Check the current path before building an automation.
- Switch bidding to the qualified-lead action only when it has enough volume (rule of thumb:
  15-30 per month per campaign or portfolio). Until then it's a reporting column.

## Verification before launch (all must pass)

1. Page loads with no Google requests before consent (DevTools → Network, filter `google`).
2. Accept → `gtag/js?id=AW-…` loads; GA4 `collect` request fires `page_view`.
3. Reject → no Google requests at all; reload keeps the choice; footer link reopens the banner.
4. Click the phone link (desktop): `contact_phone_click` in GA4 Realtime, Ads conversion request
   with the phone label in Network.
5. Submit a test lead named `TEST_<date>`: row in the lead log, alert received, Ads conversion
   request with the form label and `em`/`pn` (hashed) parameters, `generate_lead` in Realtime.
6. Tag Assistant / Ads conversion diagnostics show the tag active on the new domain within 24 h.
7. Mark the test lead as test in the log; tell the client a test lead may reach them.

## Reading the numbers later

- Decide on conversions in **Google Ads** (one tag sees ad clicks and leads), use GA4 for
  landing behaviour (engaged sessions, scroll, time) and for leads from non-ad sources.
- Expect GA4 to show fewer ad sessions than Ads clicks (consent, ad blockers, quick bounces).
- Any lead: check source, time and content in the log before celebrating. Direct + long session
  + office hours on launch day is usually the client testing the form.
