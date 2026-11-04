# Weekly demand index for marketing roles

![Flow](../assets/diagrams/role-demand-index.svg)

How many performance marketing roles are open this week, nationally and in one city, and is that going up or down? Job-board headlines answer this badly. Fourteen API calls a week answer it well enough to see the trend.

## How it works

- **Source:** the public Jobsuche API of the German Federal Employment Agency (Bundesagentur für Arbeit). It returns a total count per query, so one call gives one number.
- **Seven role queries × two areas** (the whole country, and a city with a 25 km radius). Every Monday morning.
- **One row per week** appended to a sheet. A trend line on top is enough.

## The one rule that matters

**An empty cell means the call failed, never zero.** If a failed request wrote 0, the chart would show a market collapse that never happened. The scenario leaves the cell empty, and the chart skips it.

## Adapting it

The same pattern works with any job API that returns a count: change the base URL, the query parameter names and the location filter. Keep the queries stable once you start. Changing a query halfway breaks the series.

## Files

- [`role-demand-index-weekly`](make/role-demand-index-weekly.blueprint.json): Monday run, one HTTP call per query × area, one row per week
