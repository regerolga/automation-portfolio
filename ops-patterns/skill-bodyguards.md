# Skill bodyguards

![Nine guard skills around any set of skills](../assets/diagrams/skill-bodyguards.svg)

Nine Claude skills that do no work of their own. They protect the other skills. Whatever is in the middle (ads, taxes, recipes), the same nine go around it.

**Slides:** [skill-bodyguards-slides.pdf](skill-bodyguards-slides.pdf) (10 pages)

**When you need them:** from about 10 skills on. With three you still remember what is in each one. With 70 I didn't.

## Why

One day my agent saved its own caution as a rule: emails are "draft only, never send". Sending worked all along. Every new session read that line and obeyed it, and I lost a few hours before we found it.

An audit of the whole library (70 skills, December 2026) showed more:

- 38 were longer than 15 KB, so the agent could miss a rule near the end
- 8 called tools by names that no longer exist
- 2 never said when to use them
- some held private data that never belongs in a skill

## The nine

| Question | Skill | What it does | When it runs |
|---|---|---|---|
| **Are the skills right?** | [Upkeep](skills/skill-upkeep/SKILL.md) | Writes today's lesson into the skill that owns the topic | every session |
| | [Audit](skills/skill-audit/SKILL.md) | Scores each skill on 8 criteria, changes nothing | when the library grows |
| | [Refine](skills/skill-refine/SKILL.md) | Fixes the findings, can't delete a user's rule without a yes | after the audit |
| **Is the work good?** | [Critic](skills/deliverable-critique/SKILL.md) | Sends a draft back for 2 to 5 rounds | before others read it |
| | [Trigger test](skills/skill-trigger-test/SKILL.md) | Real phrases: does the right skill wake up? | after a description changes |
| | [Regression test](skills/skill-regression-test/SKILL.md) | The same task before and after an edit | before an edit is saved |
| **Is it safe and worth it?** | [Economy](skills/economy-check/SKILL.md) | Looks for a cheaper way to the same result | before a big task |
| | [Secret guard](skills/skill-secret-guard/SKILL.md) | Stops passwords, keys and private data | before saving or publishing |
| | [Retirement](skills/skill-retirement/SKILL.md) | Proposes what to archive | once a month |

## How they work together

![Audit to refine to checks to save](../assets/diagrams/skill-bodyguards-loop.svg)

The one that judges and the one that repairs are separate on purpose. An edit goes out only after the three checks.

## Add them to your skills

Claude Code, all nine at once:

```bash
git clone https://github.com/regerolga/automation-portfolio
cd automation-portfolio/ops-patterns/skills
mkdir -p ~/.claude/skills
cp -R skill-* economy-check deliverable-critique ~/.claude/skills/
```

In the Claude app, add each folder as a skill. Secret guard has a script inside, so zip the whole folder.

Then make them yours: put your own mistakes into the task table of the regression test, and your own price limit into economy-check.

**Start with one:** [Upkeep](skills/skill-upkeep/SKILL.md). Add audit and refine at about 10 skills, the tests once you edit skills every week, the critic once other people read the output, and economy once you look at the bill.

## Status

Upkeep, audit, refine, critic and economy have been in use on my own library. Trigger test, regression test, secret guard and retirement are new. First runs on 22 December 2026:

- **Trigger test:** 18 of 20 real phrases woke the right skill. Both misses came from a name missing in the description. The first fix repaired both and broke a third phrase, which is why the test runs again after every fix. Third run: 20 of 20.
- **Regression test:** 12 tasks on six skills. The two "send this email" tasks failed on the old text and passed on the new one. The other ten were right.
- **Secret guard:** run on the whole library.
- **Retirement:** 73 skills checked, 8 proposed for removal. It could only see one week of usage, so finished projects decided, not silence.

These are generic English versions of my private skills. Personal rules, names and account data are left out.
