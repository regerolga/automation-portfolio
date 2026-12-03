# Market-relative watchdog: Google Apps Script template

A Google Sheet that reads a multi-market lead-gen account through its naming convention, compares every market × creative concept with the rolling median of its own market, and says each morning where money is going at twice the local rate. Once a month it proposes which concept to lead with in each market.

Written from scratch. No client code or data: it ships with a deterministic synthetic account that has the usual defects planted in it.

## What you get

| Tab | Contents |
|---|---|
| `CONTROL` | Month to date, one row per market × concept: spend, qualified leads, cost per qualified, the market reference, ratio, status (`over` / `watch` / `learning` / `ok`), whether it was already `over` last month, and the money paid above the market rate |
| `CONCEPT_CHOICE` | Concepts × markets over the last closed months, each cell as a ratio to the market median; the pick and runner-up per market; how often the globally cheapest concept actually wins locally |
| `DATA_QUALITY` | Country taken from the name where the column was empty, country conflicts, lead rows with spend and no result, spend outside lead campaigns, names that break the convention |
| `DECISION_LOG` | Written by people: date, market, concept, decision, reason. The script creates it once and never touches it again |
| `RUN_LOG` | Every run with duration and status |

An alert e-mail goes out only when something is `over` and an address is set.

## Rules it applies

- **Compare with the market, not the account.** Markets can differ several-fold in cost per lead. Against a global benchmark the cheap markets always look fine and the expensive ones always look broken, which tells you nothing.
- **Reference = rolling median** of the market's own concept cells over the last three months. A median, so one bad cell does not move it.
- **No verdict without volume.** A cell is judged only after it has spent what 20 qualified leads cost at the market rate. Before that it is `learning`, however good or bad it looks.
- **Spend without a result row is left out of every ratio** and reported separately. Counting it as zero leads would make those cells look terrible; dropping it silently would hide it.
- **The name wins.** If the country column is empty or disagrees with the market token in the campaign name, the name is used and the case is counted. Names that do not parse are listed, not guessed.
- **It proposes, people decide.** Nothing is changed in the ad account.

## Setup

1. Create a Google Sheet → **Extensions → Apps Script**.
2. Add the files from `src/` (`Config.gs`, `Core.gs`, `SampleData.gs`, `Watchdog.gs`) and replace `appsscript.json` (turn on *Show manifest* in project settings).
3. Reload the sheet → **Watchdog → Load sample data**.
4. For a real account: put your export into `RAW_ADS` with the columns `date | campaign_name | ad_name | country | spend | leads | qualified` (a scheduled connector export works, so does a pasted CSV). Adapt `CAMPAIGN_FIELDS`, `AD_FIELDS` and `LEAD_OBJECTIVES` in `Config.gs` to your naming convention. Then **Watchdog → Install daily trigger** and, if you want the e-mail, **Set alert e-mail**.

`qualified` is whatever your CRM counts as a qualified lead, written back to the row. If it only exists in the CRM, join it before the export; leads from the platform alone are form fills, not demand.

## Run the tests

```bash
node tests/run.js
```

12 tests: the helpers, normalisation and data-quality counts, the reference and status logic on hand-computed cells, the concept choice, and an end-to-end run against mocked Sheets that checks the planted overspend comes out on top and the decision log survives a re-run.

## Limitations

- One currency per account. Convert before the export if markets bill in different currencies.
- Monthly cells. Weekly or daily granularity is a change in `monthKey_` and the window settings.
- The reference is a median of concept cells, not a forecast. A market where every concept got worse at once will look normal against itself; watch the market's total separately.
- A ratio is not a significance test. With the volume threshold it is good enough to decide what to look at, not to declare a winner.
