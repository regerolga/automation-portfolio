# Competitive one-pager in hours

![Flow](../assets/diagrams/competitive-one-pager.svg)

Give it a domain and three to five competitors; get back a one-page HTML brief with charts. I built it to prepare for meetings with companies I had never worked with, and it is just as useful before a pitch or a quarterly plan.

## What goes in the page

1. **Traffic mix at the top level,** one line per channel on what it is doing for this company (brand-led, content-led, paid-heavy).
2. **Trend charts** for organic and paid over the last 12–24 months, the company against its competitors.
3. **Paid pages and keywords:** what they pay to rank for and where it lands.
4. **AI-answer visibility:** share of voice and cited pages in ChatGPT, Perplexity and AI Overviews, from Ahrefs Brand Radar.
5. **SWOT** in four short boxes.
6. **Hypotheses to test,** each with the metric that would prove it wrong.

## How it is built

- **Data:** the Ahrefs MCP connector, called from Claude. Every number is pulled live and dated in the page.
- **Analysis and layout:** Claude writes one self-contained HTML file with inline SVG charts, so it opens anywhere and prints cleanly.
- **Rule for the layout:** charts and tables for the reader, almost no prose. The narrative belongs to whoever presents it. The first version had paragraphs, and it read like a report nobody would finish.

## Limits worth knowing

- Third-party traffic numbers are estimates. Good for comparing companies with each other and over time, not for quoting as anyone's actual traffic.
- Not every data provider's API exposes its traffic-analytics fields. Check which fields your connector really returns before you design the page around them.
