# 2. Page anatomy and copy

## Anatomy (top to bottom)

| # | Block | Job | Notes |
|---|---|---|---|
| 0 | Header | Brand + phone + one CTA | Logo links to the main site; a quiet "main site →" link keeps the page from feeling like a trap |
| 1 | Hero | Match the search, give the next step | Eyebrow (service · city), H1 with the search phrase, 2-3 sentence lead, 4-6 fact bullets, primary CTA + phone link, hours line. Form card on the right on desktop, below on mobile |
| 2 | Triggers | "Is this my situation?" | 3 cards: the symptoms or occasions that make people search |
| 3 | Cost or rules | Answer the question most people actually typed | What the price depends on, or what the current regulation says (with date). Next to it: "why us" in 4 dated, checkable facts |
| 4 | Process | Lower the fear of the unknown | 4 numbered steps from first call to finished job, with the time promises |
| 5 | FAQ | Handle objections and filter out bad leads | 4-6 questions, including at least one "No, we don't…" |
| 6 | CTA band | Last chance to act | One sentence, button, phone |
| 7 | Footer | Legal and trust | Legal name, address, registration or guild number, imprint, privacy, cookie settings |
| — | Mobile bar | Calls on phones | Sticky "Call / Request" bar under 640 px |

Things a local service page does not need: navigation menu, blog teasers, newsletter sign-up,
social icons, a carousel, a chatbot that the business can't staff.

## Copy rules

- **Write the visitor's words, not the trade's.** If people search "riser replacement", the H1
  says riser replacement, even if the trade calls it something else. Put the technical term in a
  subhead for the experts.
- **Facts beat adjectives.** "Quote within 24 hours after the site visit" beats "fast and
  reliable". Every bullet in the hero must be checkable.
- **Price honesty.** If there's no fixed price, say so and list what the price depends on. That
  block answers the "… cost" searches that are often the largest cluster.
- **Dated rules.** Laws and subsidies are written with the date they apply from and checked
  against the primary source before launch and when they change.
- **Say no on the page.** One FAQ answer and the hours line state what the business doesn't do.
- **Same promise as the ad.** The ad's strongest headline appears on the page above the fold.
- **No invented social proof.** Show the real rating only if it is current and linkable; otherwise
  leave it out rather than paraphrase it into "top rated".
- **Language.** Write natively for the market (formal "Sie" in German B2B and B2C trades). Keep
  sentences short; the reader is often on a phone, sometimes on a building site.
- **Punctuation rule (house style).** Full stops only in longer descriptions; headings,
  subheadings, card titles and short lines go without a final full stop. Join two short facts
  with a middle dot: "Mon–Fri 8–17 · No small jobs".
- **Run the human-text check** on everything that goes out under the client's name.

## Dynamic text replacement (optional)

For a page that serves several close keyword variants, the H1 can take a whitelisted value from
the URL (`?h=riser-replacement`) set in the ad's final URL suffix. Rules:
- Only values from a fixed dictionary in the page script; anything else falls back to the
  default H1. Never print raw URL text (injection and nonsense headlines).
- One variant per ad group, not per keyword.
- The default H1 must be good on its own: crawlers and Quality Score see the default.

## Ad copy that belongs with the page

- One headline repeats the H1 phrase.
- One headline carries the process promise (site visit first, quote time).
- One headline names the company, so the name is remembered.
- Sitelinks point to anchors on the page (`#process`, `#faq`, `#request`) only if those anchors
  exist; otherwise keep the account-level sitelinks.
- Final URL check after every edit: the visible path in the ad is decorative; the real final URL
  is in the ad editor.
