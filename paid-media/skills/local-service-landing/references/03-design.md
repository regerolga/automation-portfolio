# 3. Design

The page should look like it belongs to the client's main site, load fast on a phone, and make
the phone number impossible to miss. It is not a creative showcase.

## Borrow the brand, don't invent one

- Take logo, primary colour, accent colour and font from the main site (inspect its CSS). A
  visitor who clicks "main site" should not feel they changed company.
- If the main site has no clear system: one dark brand colour for text and headings, one warm
  accent for buttons and small marks, a near-white section background, grey lines.
- Check the button colour against white text at WCAG AA (4.5:1). A bright brand orange often
  fails; darken it for the button and keep the bright one for thin accents.

## Layout rules that held up

- **Hero split** on desktop: text left, form card right. On mobile the form follows the CTA.
- **Fact bullets in two columns** with a check mark in the accent colour; one column on mobile.
- **Card grids with thin borders** for triggers and process steps, numbered `01–04`.
- **One dark section** (cost / why us) to break the rhythm and hold the most important argument.
- **Sticky header** with phone; **sticky bottom bar** on phones with "Call" in the accent colour.
- **FAQ as `<details>`**: no JS, accessible, crawlable.
- **Generous spacing** (≈100 px between sections on desktop, ≈70 px on mobile). Cramped pages
  read as cheap.
- Width 1200 px max, 16-17 px body text, line height 1.6+.

## Typography and assets

- **Self-host the font** (woff2, `font-display: swap`, preload). Loading Google Fonts from
  Google's CDN sends visitor IPs to Google; in 2022 a German court (LG München I) awarded a visitor damages against a site owner for
  exactly that.
  Self-hosting is also faster.
- Icons as inline SVG strokes in the accent colour; no icon fonts.
- Photos: only real ones (real jobs, real team, real vans). Compress to WebP/AVIF, set width and
  height, lazy-load below the fold. No photo is better than a stock "smiling plumber".

## Performance budget

| Metric | Target |
|---|---|
| Total page weight | < 300 KB without photos, < 800 KB with |
| Requests before consent | HTML, font, logo; no third-party scripts |
| LCP on mid-range mobile (4G) | < 2.5 s |
| CLS | < 0.1 (set image dimensions, reserve space for the cookie banner) |
| JS | inline, < 10 KB, no frameworks |

Speed matters for lead forms specifically: in a Google-commissioned study, a 0.1 s faster mobile
site moved more people to the form page on lead-gen sites (see [cases](08-cases-and-benchmarks.md)).

## Accessibility and trust details

- Labels on every field, visible focus state, `autocomplete` on name, phone, email.
- `tel:` links in international format (`tel:+49…`), visible number in local format.
- Logo `alt` with the legal company name.
- Footer with legal name, address and registration or guild number.
- The cookie banner doesn't cover the phone bar (offset it on mobile).

## Visual QA before launch

- Screenshots at 390 px, 768 px and 1440 px. No horizontal scroll, nothing overlapping.
- Read the page top to bottom on a real phone: can you call within one thumb tap from anywhere?
- Squint test: the CTA and the phone are the two most visible things above the fold.
