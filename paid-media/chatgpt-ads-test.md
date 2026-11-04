# Testing a new ad channel: ChatGPT Ads

![Test flow](../assets/diagrams/chatgpt-ads-test.svg)

I ran one of the early ChatGPT Ads tests for a subscription web product in the US, in August 2026: about three weeks, a few hundred dollars, four ad groups. The money was small. What I wanted was a clear answer on whether this traffic pays, plus a list of the traps so the next test costs less.

The channel changes fast. Everything below is dated, and some of it was already out of date by the end of the test.

## How the test was set up

- **One campaign, one ad group per angle.** Each angle (a use case or a switch-from-competitor story) got its own ad group with its own context hints and its own `utm_content`, so the readout could compare angles and not just the channel.
- **Success metric fixed before launch:** paid subscriptions, not registrations and not in-chat engagement.
- **Spend cap through the end date.** At the time the API could not set an end date, so it went in by hand in the ad manager. Daily budget × days is the real cap. Check that the two agree.

## What I learned about the channel

**Targeting is geo, device and context hints.** No audiences, retargeting, lookalikes or placement choice. Custom audiences exist only as bid modifiers. Device targeting arrived mid-August; before that there was none. Ads were shown only to logged-in Free and Go users in the US.

**Context hints decide delivery more than the ad does.** Same creative, same copy structure, and CTR still differed 3–5× between ad groups. The difference came from how the hints matched conversations. Treat hints the way you treat keywords: they are the targeting.

**Copy limits are a two-line clamp, not a character count.** The API accepted longer text, and the card silently cut it with an ellipsis. Safe lengths on the card width we saw: headline up to about 28 characters, body up to about 50.

**The card is tiny.** Typographic images with words on them are unreadable. Bold graphics without text worked. You cannot replace the image on an existing ad through the API: recreate the ads with the new file and keep the old ones paused as a rollback.

**Reporting lags about a day.** Zero impressions "today" meant nothing. Compare the platform with web analytics with a one-day offset. When I panicked and simplified the hints after a "zero" day, I had to roll the change back the next morning.

**Conversion-optimised buying appeared during the test.** It needs a pixel that already receives events. I ran manual CPC, then registration-optimised, then trial-optimised campaigns. Mistake to avoid: all three used the same `utm_campaign`, so analytics could only split them by date. Give every campaign its own tag.

## The pixel: where most of the time went

1. **The command is `oaiq("measure", ...)`, not `track`.** Each event also needs the right data shape from the platform's event reference. With the wrong command, GTM shows the tag as fired and nothing arrives.
2. **"Tag fired" in GTM Preview proves nothing.** Check that the event reaches the platform: DevTools → Network, filter by the platform's collection host, *Preserve log* on. Or type `typeof oaiq` in the console on production.
3. **A missing `</script>` in the base tag** made the pixel work in Preview and fail on the live site.
4. **Map the platform event to the real payment event.** The product fired a near-namesake event at the checkout screen. Wiring the pixel to it would have counted every checkout view as a subscription, roughly 60 times too many.

## How I read the result

I compared the channel with paid search **on the same analytics base and the same window**, step by step through the funnel. Each step got a significance test (chi-square, Fisher's exact for small counts), so a lucky week could not decide anything.

The pattern: clicks and registrations were much cheaper than search, and visitors registered at the same rate. They then stopped. The drop from registration to the payment screen and to trial was large and significant. The traffic was curious, not buying.

Before calling it, I checked the measurement itself. Analytics saw about half of the paid subscriptions the ad platforms reported and missed post-trial charges for both paid channels. I compared conversion *rates* inside one source, not absolute counts across sources.

## Files

- Event setup reference: [`skills/tracking-qa`](../analytics-tracking/skills/tracking-qa/SKILL.md) covers the GTM checks used here.
