---
name: economy-check
description: Looks for a cheaper way to the same result before the work starts, in tokens and in automation credits. Use before a long series of automation runs, before creating or changing a scheduled job, before bulk edits, and when the user says "this is expensive", "can we do it cheaper" or "audit what my automations cost".
---

# Economy check

Goal: the **same result** for less. Two modes: a quick check before a task, and an audit on request.

## Mode 1: quick check

Done silently, without a report and without extra calls just for the check.

1. Estimate the price: number of runs × credits per run. The run history shows credits per run.
2. Go through the list below and take the cheaper way.
3. Above the limit, tell the user the price and the cheaper option in one line before starting. Below
   it, just do it the cheap way. Set the limit to what the user cares about; 100 credits per task is a
   workable start.

### Automations

- **Does it need to run at all?** Reading a sheet or the run history through a connector often doesn't
  need a scenario.
- **How often?** Every day? On weekends too?
- **Do two automations do the same thing?**
- **Can the filter come first?** Every item that passes a loop multiplies the cost.
- **One write instead of fifty?** Send rows in one batch.
- **Fewer steps in the jobs that run most.** Merge consecutive variable steps.
- **Edit instead of delete and recreate.**
- **One check at the end**, not one after every step.

### Tokens

- Save large tool outputs to a file and pull out the fields you need.
- Send independent calls together. Every turn rereads the whole context.
- Don't read again what is already in the conversation.
- Repeated calculations go into a script.
- When the conversation has become long, suggest a new one.

## Mode 2: audit

1. Take the plan limit, the amount used and the reset date.
2. Used ÷ days since the reset = daily rate. Remaining ÷ rate = the day the limit runs out. Compare it
   with the next reset.
3. Rank the automations by cost over the last 30 days. If the schedule changed in that time, count only
   the days after the change.
4. Open the three to five most expensive and apply mode 1.

Output: a table with automation, credits per month, what to change, saving. At most five proposals,
largest first. A saving is an estimate until a test run confirms it. If there is nothing to save, say so.

## Limits

- Don't save on what protects the result: the final check, duplicate protection, the look before
  something is sent.
- A worse result for less money needs the user's yes.
- Change, pause or reschedule running automations only after a yes, then do one test run.
- Don't propose an optimisation that costs more than it saves in a month.
