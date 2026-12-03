---
name: ads-radar-monthly-digest
description: Fold a month of weekly Ads Radar digests (Google Ads, Meta Ads, ChatGPT Ads) into one monthly digest and a LinkedIn post. Use when asked for "what changed in paid media last month", a monthly roundup of ad platform updates, or a digest post for LinkedIn built from the weekly emails.
---

# Ads Radar: monthly digest

The weekly digest answers "what changed this week". A month later half of it is stale: a
date moved, a launch was paused, a beta went live for everyone. This skill turns four or five
weekly digests into one list that is true **as of the last day of the month**, grouped by what
a practitioner has to do about it.

Upstream (see [`../../ads-radar.md`](../../ads-radar.md)):
RSS feeds → Make collector → raw sheet → weekly LLM task → weekly email. This skill only reads
the weekly emails; it never touches the sheet or the Make scenario.

**Tools needed:** email search/read (or the folder where weekly digests are saved), web search,
web fetch.
**Replace before use:** `<DIGEST_SUBJECT>` (e.g. `Ads Radar — week`), `<MONTH>`.

## Steps

### 1. Collect the weeklies

- Search the mailbox for `subject:"<DIGEST_SUBJECT>"` covering every day of `<MONTH>`. Weeks
  cross month borders: take the week that started in the previous month if it ends inside
  `<MONTH>`, and the week that ends in the next month if it starts inside.
- Read every email in full, not the snippet. Some weekly emails keep the details only in the
  HTML part: read that part when the plain text says "details in the HTML version".
- Check for gaps: list the weeks found against the calendar. A missing week is written into
  the digest as a known gap, not silently skipped.

### 2. Merge stories across weeks

- One story = one change, whatever number of weeks it appeared in. Key it by platform +
  feature, not by headline.
- **The latest state wins.** If week 1 says "takes effect on the 20th" and week 3 says
  "paused, no new date", the digest says paused. Look for words like *correction*, *paused*,
  *delayed*, *rolled back*, *now available to all* in later weeks.
- For every date in the digest (takes effect, opt-out deadline, sunset), open the primary
  source once more and check that the date still stands on the day you write. Dates move more
  often than features.
- Keep the confidence mark from the weekly: **official** (help center, platform blog, email to
  advertisers, release notes) or **practitioners** (screenshots, a few accounts). Never upgrade
  a practitioner observation to official because it showed up in several weeks.

### 3. Pick and group

Rank by what the reader must do, in this order:

1. **Switched on by default.** Anything that changes live accounts unless someone opts out.
   Include the deadline if there is one. This group goes first every month.
2. **Bidding and budgets.** New strategies, retired strategies, learning-period rules.
3. **Measurement.** Pixels, tags, conversion counting, consent, server-side changes. Call out
   anything that can move reported CPA or ROAS without a real change in sales.
4. **Formats and placements.** Only if they are broadly available, not a single-account test.
5. **Didn't happen.** Announced changes that were paused or reversed during the month. Readers
   who saw the early news need the correction.

Drop: one-off outages that were fixed the same day, vendor studies with no independent check
(or keep one, clearly labelled as vendor data), anything only relevant to a market the reader
does not run.

Regional filter: mark items that exclude or only apply to the EU/EEA/UK. A Berlin- or
EU-based reader needs to know when "on by default" does not apply to them.

### 4. Write

Two outputs, written separately:

**Monthly digest (for yourself or the team).** Groups 1–5 above, one line per story: what
changed, the date, the action, the source link, the confidence mark. Then 2–3 talking points:
the trend behind several stories, said in one sentence each.

**LinkedIn post.** From the same list, 8–12 bullets maximum.

- First line: the month's pattern in one checkable sentence, not "Here is my November
  digest".
- Bullets grouped under short plain headers (the groups from step 3). Each bullet: the change
  + why a practitioner cares, under 30 words.
- One short "how this is built" block at the end, if the post is also about the automation.
- No source links in the post body. Links go to the first comment.
- No client data, no account numbers, nothing from paid newsletters quoted beyond a short
  phrase.
- Run the draft through an "does this sound like AI" check before handing it over: no
  "game-changer", no "let's dive in", no triple adjectives, no emoji walls.

### 5. Self-check before handing over

- Every date checked against a primary source today.
- Every "paused" or "delayed" item is in group 5, not still listed as upcoming.
- No item appears in two groups.
- Missing weeks are named.
- The post's numbers and dates match the digest exactly.

## Output

The monthly digest as text, the LinkedIn post, and a list of source links for the first
comment. Nothing is sent or published automatically: a person reads it and posts it.
