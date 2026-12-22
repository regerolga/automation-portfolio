---
name: skill-audit
description: Scores the quality of one skill or a whole skill library on eight criteria and lists what to fix. Read-only, it never edits. Use when the user says "audit my skills", "score this skill", "which skills are bad", or when a library has grown past about ten skills. Not for fixing (skill-refine) and not for adding a rule learned today (skill-upkeep).
---

# Skill audit

A skill is worth as much as the correct action it causes in the next session. The audit looks
for places where a skill causes a wrong one: it fires at the wrong time, sends the agent down a
dead path, contradicts itself, or buries the rule under history.

This skill only judges. `skill-refine` does the repairs. Keeping the two apart stops the agent
from quietly rewriting rules while it is supposed to be looking for problems.

## 1. Scope

- One skill, a group on one subject, or the whole library.
- Only skills the user owns. Skip built-in skills and other people's plugins.
- Read each skill completely, including its reference files and scripts.
- For a library, take the inventory with a script, not by eye: name, size of SKILL.md in bytes,
  length of the description, number of files, date of the last edit.

## 2. Criteria, 0 to 3 each

0 = breaks the work, 1 = serious gaps, 2 = works with remarks, 3 = nothing to add.

1. **Trigger.** The description says when to use the skill, contains phrases the user really
   types, and says when not to use it if a neighbour is close. Within 1024 characters, no angle
   brackets.
2. **Boundaries.** One subject, one skill. For every overlapping pair, say whether it is a
   duplicate, a partial overlap or a deliberate split.
3. **Executability.** Steps can be checked: concrete paths, IDs, commands, and a way to verify
   the result. "Remember to check" scores low.
4. **Freshness.** No cancelled decisions, finished projects, renamed tools or dead paths.
5. **Consistency.** No two rules on the same thing with different values. If a newer decision
   replaced an older one, the older one is gone.
6. **Size.** Up to 15 KB is fine, 15 to 40 KB is a remark, above 40 KB is critical: the agent may
   not read it to the end. Changelogs and status lists are a sign that memory lives in the skill.
7. **Rule quality.** Key rules have an action, a reason and the case they came from.
8. **Safety.** No passwords, keys, account or document numbers. External actions such as sending,
   paying or deleting have a confirmation step where the user wants one.

Maximum 24. Judge by the worst criterion, not the sum: a skill with a zero on safety is not
"good overall".

## 3. Evidence from real work

Text alone hides the main thing: where the skill has already failed. If past conversations are
searchable, run up to two searches per skill, by its name or subject, and look for corrections:
"again?!", "I already told you", "not like this". A correction the user made twice and the skill
still doesn't contain is a finding. If nothing turns up, say so. Don't fill the gap with a guess.

## 4. Findings

Each finding gets an ID (`A-<skill>-01`) and:

- the criterion and severity: **critical** (causes a wrong action or outside harm), **important**,
  **cosmetic**;
- a short quote or the section;
- why it is a problem, with the case if there is one;
- the fix as concrete text or action: replace, delete, move to memory, split, merge;
- whether it needs the user's decision.

Don't suggest style edits that change neither meaning nor behaviour.

## 5. Output

- One skill: the eight scores in a table, then findings by severity.
- Library: a document with skill, score, worst criterion and number of critical findings; a map of
  overlaps; the ten most useful fixes; the full list. If there was an earlier audit, show how the
  scores moved.
- Last line: "Fix the critical ones, or give me the IDs." That is the input for `skill-refine`.

## 6. Don't

- Don't edit skills during the audit.
- Don't quote a secret you found. Name the skill and the section.
- Don't present a guess as a fact. "Probably outdated" and "outdated, replaced on 7 December" are
  different findings.
