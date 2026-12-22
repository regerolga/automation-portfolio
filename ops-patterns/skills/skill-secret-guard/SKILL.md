---
name: skill-secret-guard
description: Checks skills for passwords, API keys, bank details, card and document numbers. Use before saving, sending or publishing any skill and when the user says "check my skills for secrets". Not a replacement for reading the changed text.
---

# Secret guard

A skill is read in every session, copied, shared and published. A secret inside travels with it.

*Case:* an audit of one library found private account data in plain text in three skills.

## When to run

- Before a skill is saved or sent: on the edited copy.
- Before anything goes to a public repository: on the whole folder. In this repo,
  `tools/scan_secrets.py` runs as well and is stricter: it also flags emails, phone numbers and
  platform IDs.
- On request: on the whole library.

## Check

```bash
python3 scripts/guard.py path/to/skills
```

It prints file, line, type and the first four characters, never the secret itself. Exit code 1 means
there are findings, 2 means nothing was checked.

Then read the changed text yourself. The script can't recognise a password without the word
"password" next to it, somebody's home address, or a link with a key inside.

## What to do with a finding

1. Open the line and decide: a real secret or an example in documentation.
2. Replace a real one with a pointer to where it is stored: "IBAN: in the invoice settings".
3. In scripts, take the secret from a parameter or an environment variable.
4. Until the corrected skill is saved, the secret is still in there. Say so.
5. A key, password or webhook that already went to a public repository or another person is burnt.
   Name what has to be reissued. Deleting the line isn't enough, git history keeps it.

## Rules

- Never repeat the secret in the answer, the report or memory.
- With a real finding open, the skill doesn't get published or sent.
- A clean run means "no known patterns found", not "no secrets". Phrase it that way.
