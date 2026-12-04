# Test-and-learn framework for B2B paid

![Framework](../assets/diagrams/experiment-framework.svg)

With one person on paid media and a sales cycle measured in months, you cannot test everything. This framework decides what gets budget, how long it gets, and when it stops. Leadership agreed to it before the first test ran, which mattered more than any of its details.

## The rules

- **One card per hypothesis.** Audience, angle, channel, expected effect, budget, window. If it does not fit on a card, it is two tests.
- **A hard gate on cost per meeting,** agreed with finance. Not cost per lead: in our data the region with the cheapest leads converted worst to sales-qualified, so a lead-based gate would have funded the wrong market.
- **Kill criteria written before launch.** "We stop if, after N impressions or X spend, cost per meeting is above the gate and the leading signal (engaged sessions, form starts) is below Y." Written down early so nobody argues about it later.
- **Two tests a month.** Fewer and you learn nothing; more and none of them gets enough spend to read.
- **Weekly read against the gate.** Three outcomes only: scale, rework the angle (back to the backlog with a note), kill.
- **Decisions go to a log** with the reason, so the same idea does not come back three months later as new.

## Angle-level decisions, not just channel-level

The most useful kills were angles inside a channel. On paid social, "benchmark" and "specificity" angles were paused while others continued. On an always-on awareness line, three emotional angles were pruned on bounce and session-duration data before they had spent much. A channel average would have hidden both.

## Paid traffic is rarely last-click

Most sales-qualified deals had a paid touch somewhere in the path even when the last click was organic or direct. Reporting only paid-sourced deals undercounts the channel. Reporting every touched deal overcounts it. I reported both numbers side by side and named which one I was making decisions on.

## What it changed

Business figures stay out of this repo, so these are ratios and directions.

- **Budget moved between regions.** One region brought about 70% of inbound leads at the lowest cost per lead, but only about 6% of its MQLs became SQLs. In Europe it was about 25%. I took the calculation to leadership instead of defending the region's budget and proposed moving money to Europe. Cost per MQL went up, the SQL target for the half-year was met, and the proposal was accepted.
- **Brand search kept, with evidence.** The question was whether paid brand search only bought clicks we would get organically anyway. We paused the brand campaign in the UK for two weeks and kept it running in the US as the control, with the KPI and stop rule set in advance. Paid brand clicks moved to organic, but conversions in the UK fell by about 20%, so the campaign went back on.
- **Counting held meetings, not requested ones.** When the CRM stage for requested meetings was taken out of the gate, blended cost per meeting for that month more than doubled, and some channel and region cells that had looked ready to scale had no held meetings at all. Their scale decisions went back to "rework".

## Files

- Change tracking that makes the weekly read possible: [`campaign-change-log`](campaign-change-log.md)
