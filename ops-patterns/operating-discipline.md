# Operating discipline

How the automations in this repo are kept running by one person.

- **Registry first.** Every automation gets a row (platform, schedule, data flow, status) before it is built.
- **Cost model before schedule.** In Make, operations per run are a simple formula: a fixed part plus a part per item. The schedule comes from that number, not from habit. A run with nothing new costs a known amount, so the operation count alone tells you whether anything happened.
- **Fixed-time runs.** Notifications arrive at set times of day, not around the clock.
- **Targeted writes only.** Addressed `values:batchUpdate` by a stable key, never clear-and-rewrite, so parallel runs do not overwrite each other.
- **Right tool for the load.** Move from Make.com to Apps Script when operations become the constraint.
- **Secret scan** on everything that leaves the private workspace ([`tools/scan_secrets.py`](../tools/scan_secrets.py)).
- **Decisions are logged.** Results of every tested hypothesis go into a decision log, and a short note goes to the team each week.

![Make patterns](../assets/diagrams/make-patterns.svg)

## Skills that maintain themselves

![Skill upkeep](../assets/diagrams/skill-upkeep.svg)

Claude skills hold the rules for each recurring job. When a session turns up something durable, such as a tool limit, a workaround or a mistake in an existing rule, the skill that owns that job is edited in the same session. Skills stay current without a separate documentation sprint.

Upkeep is one of nine. The full set is in [Skill bodyguards](skill-bodyguards.md).

## Files

- [`skills/make-patterns`](skills/make-patterns/SKILL.md): Make.com engineering patterns: scheduling windows, cost formulas, Sheets API quirks, error routes
- [`skills/skill-upkeep`](skills/skill-upkeep/SKILL.md): the meta-skill that keeps other skills up to date
- [`skills/human-text-check`](skills/human-text-check/SKILL.md): checks drafts for AI-sounding text before they go out
- [`decision-log-to-telegram`](make/decision-log-to-telegram.blueprint.json): rebuilds the decision log tab and posts the weekly note. It is the one deliberate exception to targeted writes: the tab is derived from the backlog, rebuilt whole, and only ever run on demand by one caller.
