# Cross-channel spend pacing

![Flow](../assets/diagrams/spend-pacing.svg)

A daily month-to-date pacing sheet across Google Ads, Meta, LinkedIn and X.

- **v1** used native Make.com connectors per platform.
- **v2** was rebuilt on the Windsor.ai REST API to cut module count and operations cost.
- **Guards:** account-name filtering keeps data from unrelated ad accounts out of the regional split, and currency is normalised to EUR.
- **Weekly job** writes current-month spend into the planning tab.
- **Daily digest** of the same data goes out by email, split by region.

## Files

Make.com blueprints (import via *Create a new scenario → ⋯ → Import Blueprint*):

- [`pacing-mtd-native-connectors`](make/pacing-mtd-native-connectors.blueprint.json): v1, native Google Ads / Meta / LinkedIn modules
- [`pacing-mtd-windsor`](make/pacing-mtd-windsor.blueprint.json): v2 on the Windsor.ai API, region split by campaign name, USD → EUR
- [`pacing-monthly-current-month-windsor`](make/pacing-monthly-current-month-windsor.blueprint.json): weekly write of current-month spend into the planning tab
- [`pacing-monthly-sheet-writer`](make/pacing-monthly-sheet-writer.blueprint.json): one call that lays out the monthly planning table (example numbers)
- [`daily-paid-digest-email`](make/daily-paid-digest-email.blueprint.json): daily spend / conversions / CPA by region and channel, sent as an HTML email
- [`x-ads-email-export-ingest`](make/x-ads-email-export-ingest.blueprint.json): X Ads spend from the .xlsx export, for setups without an X Ads connector. See below

## X Ads export ingest

Email the X Ads export to your own inbox. Once a day the scenario picks it up, converts it to a temporary Google Sheet, sums spend by country into US, EU, LATAM and Other, adds four rows to the target sheet and deletes the temporary file. One report costs about 11 operations.

Setup after import:

1. Reconnect Gmail, Google Drive and Google Sheets.
2. Create a sheet named `X_Ads_Daily` with the header `Date | Region | Spend | Conversions` and set its ID in the four *Add a Row* modules.
3. Change the country lists in the aggregator if your regions differ.
4. Choose *From now on* as the trigger start point, otherwise older exports are loaded too.

What broke on the way and how it is handled:

- The attachment arrives as base64url text if you fetch it through the Gmail API module, and Drive saves that text instead of a spreadsheet. The *List email attachments and media* module has an advanced option, *return attachment data*, which passes the real file.
- *Search Rows* returns columns by position (`0`, `1`), not by header, when the spreadsheet ID comes from an earlier module.
- X writes `-` instead of 0 for rows without delivery.
- `round(x; 2)` rounds to a whole number in Make. `formatNumber` keeps the cents.
- The date is read from the report itself (`results!A2`), so a late email still lands on the right day.

The export has no conversions by country, so that column is written as 0. If the report covers several days, all spend is booked to the first one: export one day at a time.
