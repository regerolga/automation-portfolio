# Account audit: 2026-05-02 to 2026-06-30

**Do not act on any cost per conversion yet.** Leads are probably being counted twice, so every cost per conversion here may be about half the real one [F2]. That puts the figures in [F3], [F7] and [F9] in doubt, as well as the account average used in [F4]. A separate gap in recorded conversions makes social_retargeting impossible to judge for now [F1]. The drop in click-through rate does not depend on conversion tracking [F8].

The account spent 44595 across 7 campaigns and recorded 864 conversions at 51.61 each. The data does not state the currency. Findings can overlap, so their costs should not be added together.

## 1. What makes the data unreliable

**Possible double counting (critical)**
- **Fact:** Two primary lead actions, form_submit and thank_you_page, recorded 512 and 505 [F2].
- **Why it matters:** One lead is probably counted twice, which makes results look cheaper than they are [F2].
- **First action:** Submit one test lead and see whether both actions fire. If they do, keep one as primary [F2].
- **Proved wrong if:** The two actions record different leads when matched against your lead records [F2].

**Conversion gap in social_retargeting (critical)**
- **Fact:** 236 clicks and 0 conversions from 2026-06-11 to 2026-06-18, when about 8 were expected [F1].
- **Why it matters:** Bids learned from these days, and the cause may be broken tracking [F1].
- **First action:** Check tag and site changes around those dates [F1].
- **Proved wrong if:** Tracking worked throughout and your lead records also show no leads from this campaign [F1].

**Silent demo_booked action (high)**
- **Fact:** This primary action last recorded on 2026-05-08, 53 days before the end of the export [F6].
- **Why it matters:** Bidding may still optimise towards it [F6].
- **First action:** Book a test demo. Then fix the tag or make the action secondary [F6].
- **Proved wrong if:** The tag fires correctly and your calendar shows no demos booked since that date [F6].

**Brand flatters the search average (medium)**
- **Fact:** Brand terms bring 54% of search conversions. Search costs 60.58 per conversion with brand and 122.74 without it [F7].
- **Why it matters:** The combined figure hides what non-brand search costs [F7].
- **First action:** Report the two separately and set targets on the figure without brand [F7].
- **Proved wrong if:** Terms were wrongly labelled as brand, and correcting them closes the difference [F7].

## 2. Where money may be lost

**search_generic_uk (high)**
- **Fact:** It spent 7634 for 18 conversions, at 424.11 each. That is 8.2 times the account average [F3].
- **Why it matters:** Unless its leads are better, this budget would work harder elsewhere [F3].
- **First action:** Compare its lead quality with other campaigns. If it is no better, cap it and move budget [F3].
- **Proved wrong if:** Its leads become customers often enough to justify the cost [F3].

**Search terms without conversions (high)**
- **Fact:** 5 terms spent 4180 with 0 conversions, 18% of search term spend in the export [F5]:
  - cloud computing course (1450)
  - cloud computing jobs (980)
  - free cloud storage (720)
  - free gpu for students (620)
  - what is a gpu (410)
- **Why it matters:** The wording suggests people looking for study, work or free services rather than to buy [F5].
- **First action:** Review the terms by meaning, then add negatives for those that do not fit your offer [F5].
- **Proved wrong if:** Your lead records show customers who came from these terms [F5].

**video_awareness_fr (high)**
- **Fact:** It spent 3242 with 0 conversions [F4].
- **Why it matters:** Either it has a different goal or the money is lost [F4].
- **First action:** Confirm the campaign's goal and choose the metric to judge it by [F4].
- **Proved wrong if:** It was meant for awareness and meets a target set for that [F4].

**Tired ad in social_prospecting_dach (medium)**
- **Fact:** Click-through rate on static_benchmark_v1 fell 42%, from 1.18% in the first 14 days to 0.68% in the last 14 [F8].
- **Why it matters:** The ad is losing its pull [F8].
- **First action:** Brief a new version of the same idea before switching this one off [F8].
- **Proved wrong if:** A change in audience or placement explains the fall [F8].

## 3. Where there is room to grow

**search_core_de (opportunity)**
- **Fact:** It hit its daily budget on 60 of 60 days, at 50.05 per conversion [F9].
- **Why it matters:** Budget may be holding back further conversions [F9].
- **First action:** Settle the double counting [F2], then raise budget in steps and watch the marginal cost [F9].
- **Proved wrong if:** Extra budget brings few conversions, or only at a much higher cost [F9].