---
name: skill-trigger-test
description: Tests whether real user phrases wake up the right skill and leave the others asleep. Use after creating a skill, after changing a description, after a merge, and when the user asks "why didn't the skill fire?". Not for judging overall quality (skill-audit).
---

# Trigger test

The agent picks a skill by its description alone. If the words the user really types aren't
covered there, a perfect skill stays asleep.

*Case:* an audit found two skills whose description held an edit note ("shortened, moved to
memory") where the condition for using them should have been.

## Modes

- **One skill** (after an edit): 6 phrases. Four should wake it, two are close but shouldn't.
- **Library:** 20 phrases on the most frequent topics.

## Steps

1. **Collect phrases** from past conversations: the first message of a session where the skill was
   needed. Copy them as typed, typos included. If there aren't enough, write some and mark them
   "invented".
2. **Write down the expected skill** for each phrase before testing. "None" is a valid answer.
3. **Choose blind.** Give a subagent only the list of names and descriptions plus the phrases,
   without the expected answers. No subagent available? Choose yourself from the descriptions only
   and say in the report that the test wasn't blind.
4. **Compare** and sort the misses:
   - didn't fire: the description lacks the user's words;
   - wrong one fired: two descriptions overlap;
   - two fired: nobody said which one leads.
5. **Find shared phrases with a script:** extract the quoted phrases from all descriptions and list
   those that appear in two or more skills.

## Fixes

- Didn't fire: add the user's word to the description.
- Wrong one fired: add "Not for …" with the name of the right skill.
- Two fired: leave the phrase with one of them.
- Keep the description within 1024 characters, without angle brackets. Then run the same phrases
  again.

## Report

A table: phrase, expected, chosen, correct. On top the score, for example "17 of 20". Below only the
misses with a proposed fix. Save the phrases so the next run is comparable.
