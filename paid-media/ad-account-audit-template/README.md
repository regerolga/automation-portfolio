# Ad account audit: export in, checked draft out

Step 2 of the [two-step ad audit](../ad-account-audit.md) as working code. You export four tables from the ad platform, the script finds the usual problems, and Claude writes the first draft of the audit.

The arithmetic stays in code. The model gets a JSON file with finished findings and may only write about those. Before the draft is saved, the script looks up every number in it. If one is missing from the findings, the file is saved as `audit_draft.REVIEW.md` and the number is printed.

Written from scratch. No client code or data: the sample account is synthetic, with defects planted in it, and the tests check that exactly those are found.

## Run it

```
python sample_data.py                        # writes sample/
python audit.py sample --brand acme          # findings only, no API key
python audit.py sample --brand acme --draft  # also writes the draft, needs ANTHROPIC_API_KEY
python -m unittest discover tests
```

Python 3.9+, standard library only. `AUDIT_MODEL` changes the model.

## What it checks

| Finding | When it fires |
|---|---|
| Conversion gap | Clicks continue, conversions stop for 3+ days, and at least 5 were expected |
| Possible double count | Two primary actions of one category with counts within 5% of each other |
| Quiet conversion action | A primary action that recorded nothing for 21+ days |
| Spend without conversions | A campaign spent 3 account CPAs and got nothing |
| Expensive campaign | At least twice the account CPA, judged only from 10 conversions up |
| Search terms without conversions | Each term spent 1.5 account CPAs with no result |
| Brand flatters the average | Search CPA with and without brand terms |
| Creative fatigue | Click-through rate down 30%+ between the first and last 14 days |
| Limited by budget | At the daily cap on 80%+ of days, with a CPA at or below the account average |

The thresholds sit in `CFG` at the top of `audit.py`. They are starting points, so set them for the account.

## Your own export

Name the columns as in the sample files. `campaigns.csv` is required (one row per campaign and day). `search_terms.csv`, `conversion_actions.csv` and `ads.csv` are optional; a missing one is listed as not checked.

## Limits

- The number check catches invented figures. It does not catch a correct figure attached to the wrong campaign, so read the draft next to `findings.json`.
- It knows nothing about lead quality. A campaign that looks expensive here can still bring the best customers.
- With `--draft`, campaign names and search terms go to the Claude API. Check that your agreement with the client allows it.
- Costs in different findings overlap. Don't add them up.

[Sample findings](example/findings.json) and the [draft Claude wrote from them](example/audit_draft.md) are in `example/`.
