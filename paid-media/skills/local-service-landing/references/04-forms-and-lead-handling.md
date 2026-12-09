# 4. Form, backend and lead handling

A lead that nobody calls back within the hour is mostly wasted spend. The form is half the job;
the other half is getting the lead to a person fast and recording where it came from.

## Form design

Default form for trades (one step, inside the hero card):

| Field | Type | Required | Why |
|---|---|---|---|
| I am | select: owner-occupier / landlord / property manager or owners' association / commercial / other | no | Routes the call and tells you which audience the ads bring |
| Object | select: apartment / house / apartment building / commercial | no | Qualifies size |
| Units or devices | number | no | Qualifies size; optional so it doesn't block |
| District or address | text | no | Area check |
| Name | text | yes | |
| Phone | tel | yes | Trades close on the phone; email optional |
| Email | email | no | Needed for enhanced conversions if present |
| What's it about? | textarea with an example placeholder | no | |
| Honeypot | hidden text | — | Spam filter without CAPTCHA |

Rules:
- Two required fields. Qualifiers are optional selects with sensible defaults.
- The submit button says what happens ("Send request"), the card subtitle repeats the response
  promise ("We reply within an hour on working days").
- Consent note under the form with a link to the privacy policy. No pre-ticked boxes.
- Inline success message instead of a redirect to a thank-you page on another URL (keeps the tag
  in the same page context and the visitor on the page with the phone number).
- On failure, show the phone number.

**Multi-step forms.** Vendor case studies report big lifts from splitting a form into steps, and
CXL documents the opposite result for a removed-fields test. For a 6-8 field trades form the
one-step card is a sane default; test multi-step only when the form grows beyond that or the
card is pushed below the fold on mobile. Judge by qualified leads, not raw submits.

## Backend without a server

Static pages can't send mail. Options, in order of preference:
1. **Automation webhook** (Make, Zapier, n8n): `POST` the form as URL-encoded data → write a row
   to the lead log → send an alert to the person who calls back (email, messenger) → optional
   autoreply to the lead. Keep the webhook URL in one constant at the top of the script.
2. **Form service** (Formspree, Basin, Netlify Forms) when the client wants zero automation.
3. **The client's CRM form endpoint** if it accepts cross-origin posts.

Notes:
- `fetch(..., {mode: 'no-cors'})` resolves even when the webhook errors, so the page can't know
  the lead failed. Monitor the scenario's error log and run a daily heartbeat test, or use a
  backend that returns CORS headers so you can check the status.
- Send the page URL with the lead, plus `gclid`, `gbraid`, `wbraid` and `utm_*` read from the
  landing URL and stored in `sessionStorage` (see [analytics](05-analytics.md)).
- Spam: honeypot field plus a minimum fill time (reject submits < 3 s after load). Add a CAPTCHA
  only if spam actually arrives.

## Lead log (one sheet, one row per lead)

`received_at | source (form/call/messenger) | page | gclid | utm_source | utm_campaign | utm_term |
role | object | units | district | name | phone | email | message | test? | called_back_at |
outcome (no answer / not a fit / site visit booked / quote sent / won / lost) | value | notes`

- Mark test leads (`TEST_` prefix in the name) so they never count.
- The client fills `outcome` weekly, or you ask on the phone. Without outcomes you optimise for
  cheap junk.
- This sheet is the source for offline conversion uploads later.

## Speed to lead

- The alert goes to whoever answers the phone, not to a shared inbox.
- Promise on the page only the response time the business actually keeps.
- The HBR study of 1.25 million leads (see [cases](08-cases-and-benchmarks.md)) is the reason the
  response promise is in the hero: speed is a conversion lever the client controls for free.
- For calls: half of home-service calls in a large US benchmark were not answered by a person.
  Ads hours = staffed hours. If calls go to voicemail, turn off the call asset in those hours.
