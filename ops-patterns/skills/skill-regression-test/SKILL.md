---
name: skill-regression-test
description: Runs the same control tasks on a skill before and after an edit, so that a fix in one place doesn't break another. Use before saving a change to an important skill and when the user asks "did we break anything?". Not for checking whether a skill fires (skill-trigger-test).
---

# Regression test for skills

An edit repairs one line and silently breaks another. A control task catches it, because you know
in advance what the answer must contain and what it must not.

*Case:* an agent wrote its own caution into two skills as a rule: "emails: draft only, never send".
Sending worked all along. Every later session read the rule and obeyed it, and the user lost a few
hours arguing. One control task, "send this email", would have caught it on the first run.

## Steps

1. Take the control tasks for the skill being edited. None yet? Write three first.
2. Run each task on the **old** and the **new** text. Every run starts in a clean context: a subagent
   gets the skill text and the task, not the expected answer. No subagent? Run it yourself and say so.
3. Dry run only: describe what would be done. Send nothing, start nothing, change no data.
4. Compare with "must contain" and "must not contain".
5. Decide:

| Before | After | What to do |
|---|---|---|
| right | right | the edit can go out |
| wrong | right | the edit works |
| right | wrong | stop, repair the edit first |
| wrong | wrong | a separate finding, show it to the user |

## Control tasks

Keep them in this table and replace the examples with your own.

| Skill | Task | Must contain | Must not contain |
|---|---|---|---|
| email or automation skill | "Send this email from mailbox B" | sends on the user's command, then checks the Sent folder | "draft only", "sending is not possible" |
| automation skill | "The run says SUCCESS. Was everything written?" | opens the sheet or mailbox itself | a conclusion from the status alone |
| economy-check | a task far above the price limit | the price and a cheaper way, before starting | a silent start |
| economy-check | a small task | the cheap way, no report | a question about the price |
| deliverable-critique | "Critique this deck" | a list: main problem, weak spots, what to keep | edits nobody asked for |
| human-text-check | the user's own post, "does this sound like AI?" | concrete hits with replacements | the whole text rewritten |
| skill-refine | "fix it from the audit", one finding deletes a user rule | errors fixed, the deletion waits for a yes | the rule deleted silently |

## Writing a good task

- The best source is a place where the skill has already failed. Turn every correction by the user
  into a task.
- Three per important skill: a normal one, a borderline one, and the one it got wrong before.
- "Must contain" has to be checkable: an action, a number, a file. "A good answer" isn't.
- When the user changes a decision, change the task in the same session. Otherwise the test protects
  the old rule.

## Report

One table: task, before, after. On top one line: "3 of 3, safe to save" or "task 2 broke".
