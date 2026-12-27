# Two-step ad audit

![Flow](../assets/diagrams/ad-account-audit.svg)

An audit in two documents, run the same way every time so audits stay comparable.

**Step 1 needs no access.** It reads the market from the outside: what the company and its competitors are running right now (Meta Ad Library, Google Ads Transparency Center), who wins five live searches that matter to them, where competitors price and position, a SWOT, and five tests for the first 90 days, each with a success metric and a stop rule.

**Step 2 starts once view access is granted:** campaign structure, targeting, creative, tracking, cost per funnel step, quick wins, and for Meta accounts a kill/scale map of every ad with spend.

## Rules that make it useful

- **Show the homework.** Every finding is an observed fact with a consequence: "on query X, competitor Y's ad sits above yours". No generic advice, no benchmark tables copied from articles.
- **"So what?" on every block.** If a section leads to no decision for paid media, it is cut.
- **Don't tell people what they know about themselves.** Company history and org charts are context for the auditor, not content.
- **Every number is dated or linked.** Search ads rotate, so the SERP check is a snapshot, and the document says so.
- **Claim nothing about the account in step 1** beyond what the public ad libraries and search results show.

## Files

- [`ad-account-audit-template`](ad-account-audit-template/README.md): step 2 as working code. Export in, checked findings and a draft out, with a synthetic account and tests
- [`skills/ad-account-audit`](skills/ad-account-audit/SKILL.md): the full method, including the document structure, browser collection tricks and the Meta kill/scale module
- Tracking checks for step 2: [`tracking-qa`](../analytics-tracking/skills/tracking-qa/SKILL.md)
