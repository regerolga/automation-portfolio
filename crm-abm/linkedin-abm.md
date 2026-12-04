# LinkedIn ABM → CRM

![Flow](../assets/diagrams/linkedin-abm.svg)

A weekly Make.com flow that turns ad engagement into named accounts and a conversation:

1. Pull the companies whose employees engaged with LinkedIn ads that week.
2. Enrich them with decision-maker contacts (CTO / CHRO / L&D).
3. Create or update those contacts in the CRM.
4. Feed matched audiences segmented by engagement: highly engaged, brand-aware, engaged prospects, engaged large companies.
5. Reach them with a Conversation Ad sent from a person's profile.

## What made the Conversation Ad work

- **A low-commitment entry offer:** a free self-serve assessment (about ten minutes, seven questions, results shown immediately, no sales call needed to see them). Two quick replies only: "I'll answer the questions" and "Not interested".
- **No landing page.** The conversation stays inside LinkedIn, so near-zero site clicks are the expected result. Measure replies and CRM stage changes, not sessions. Explain this to stakeholders before the first report, not after.

## What I saw

Each send cost very little. The click-through rate on the quick replies was low.

## Not included

The production scenario used account-specific enrichment and CRM credentials, so there is no blueprint here. The flow above is enough to rebuild it with your own enrichment provider.
