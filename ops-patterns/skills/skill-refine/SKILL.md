---
name: skill-refine
description: Repairs skills from the findings of skill-audit without losing the user's rules. Covers corrections, shortening, splitting, merging, and a check before and after. Use when the user says "fix the critical ones", "fix the skills from the audit" or gives finding IDs like A-name-01. Not for a single rule learned during normal work (skill-upkeep).
---

# Skill refine

Input: findings from `skill-audit`, or "fix everything in skill X". No audit yet? Run it first for
the skills in question.

## 1. Prepare

1. Read the current version of each affected skill again. If the quote from the finding is no
   longer in the text, mark the finding "already fixed".
2. Make one table: ID, skill, what changes, does it need the user's answer.

## 2. What is fixed at once, and what waits for a yes

At once:

- factual errors, dead paths, renamed tools;
- contradictions where a later decision by the user is on record: keep the later one, delete the
  earlier one;
- the description: triggers, length, "not for";
- history and statuses moved out of the skill into memory or a working sheet;
- secrets replaced with a pointer to where they are stored.

Only after an explicit yes, collected in one numbered list:

- deleting a rule of the user's that was never cancelled;
- changing a decision or preference;
- merging, splitting or creating a skill.

## 3. How to edit

- **Keep the meaning of decisions.** Wording can shrink. Conditions, thresholds, exceptions and
  dates can't.
- **Rewrite, don't append.** Two similar rules next to each other will contradict sooner or later.
- **Shortening a large skill:** turn the history into the final rule; move statuses out; keep long
  reference lists only if somebody acts on them. Target 15 KB. If rules would get lost, propose a
  split.
- **Splitting:** the new skill gets its own subject and a description that doesn't overlap. The old
  one keeps one pointer line.
- **Merging:** everything still valid from both goes into one. Tell the user which one to remove.

## 4. Check before handing over

1. Score the new text on the audit criteria: before → after. No criterion may stay at zero.
2. Compare the rules in the old and new version. Extract dates, numbers and thresholds with a
   script and explain every one that is missing.
3. If the description changed, run `skill-trigger-test`.
4. Run `skill-secret-guard` on the edited copy.
5. If the skill has control tasks in `skill-regression-test`, run them on both versions. A task that
   was right and is now wrong blocks the edit.

## 5. Report

A table: ID, skill, what changed, score before → after. Then the questions that wait for an answer.
Say plainly whether the edits are saved or only proposed. Until they are saved, the next session
reads the old version.

## 6. Don't

- Don't rewrite a skill for style.
- Don't delete a rule because it looks redundant. That is the user's decision.
- Don't edit built-in skills or other people's plugins.
