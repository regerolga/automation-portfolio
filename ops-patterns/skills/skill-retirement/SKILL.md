---
name: skill-retirement
description: Finds skills nobody has used for a while or whose project is over, and proposes archiving or deleting them. Use once a month, after a project closes, and when the user asks "which skills do I still need?". Only proposes, never deletes.
---

# Skill retirement

The description of every skill is loaded into every session, needed or not. Old skills cost tokens,
grab requests meant for others and give outdated instructions.

*Case:* in a library of about 70 skills, 12 belonged to finished projects, six of them to one
former client.

## Steps

1. **Inventory** with a script: name, description, date of the last edit.
2. **Last use.** Look through recent conversations for calls of the skill. For those without any,
   run one search by name or subject.
3. **Project.** Is it running, paused or finished? Ask or check memory.
4. **Sort:**
   - **keep:** used in the last 60 days, or the subject is alive;
   - **seasonal:** needed once a year, a tax return for example. Leave it alone even after six quiet
     months;
   - **archive:** the project is over, the knowledge may still be needed;
   - **delete:** a duplicate, or the subject is gone.

## What to propose

- **Archive in place:** the description starts with "Archive: … Use only when explicitly asked" and
  shrinks to one line.
- **Archive outside:** save the folder next to the project files, then remove the skill.
- **Before deleting:** find references to it in other skills and point them to the replacement.
- A rule that would help other projects moves to a living skill first.

## Rules

- Propose one numbered list. Archive and delete only after the user's answer.
- "No calls found" isn't "not used". Scheduled runs and old conversations may be out of view. Name the
  period you looked at.
- The edit date says when a skill was changed, not when it was used.
- When the user decides to keep a skill, note the date and don't propose it again for six months.

## Report

A table: number, skill, last use, project, proposal. On top one line: how many skills there are now and
how many would stay.
