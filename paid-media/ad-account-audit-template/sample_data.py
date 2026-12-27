"""Synthetic ad account with defects planted on purpose. Deterministic: same files every time.

Usage: python sample_data.py [folder]   (default: sample/)
"""
import csv
import datetime as dt
import os
import random
import sys

DAYS = 60
END = dt.date(2026, 6, 30)

# name, daily budget, share of budget spent, cpc, conversion rate
CAMPAIGNS = [
    ("search_brand_emea", 60, 0.70, 0.9, 0.120),
    ("search_core_de", 200, 0.99, 4.0, 0.080),       # planted: capped by budget and cheap
    ("search_core_nl", 180, 0.80, 4.2, 0.055),
    ("search_generic_uk", 150, 0.85, 5.0, 0.012),    # planted: several times the account cost per lead
    ("social_prospecting_dach", 140, 0.90, 2.5, 0.036),
    ("social_retargeting", 70, 0.75, 1.8, 0.035),
    ("video_awareness_fr", 60, 0.90, 1.2, 0.0),      # planted: spend, no conversions
]
BREAK = ("social_retargeting", 40, 47)               # planted: tracking gap, day index from..to

TERMS = [  # campaign, term, cost, clicks, conversions
    ("search_brand_emea", "acme cloud", 900, 1000, 121),
    ("search_brand_emea", "acme cloud login", 760, 845, 88),
    ("search_core_de", "gpu cloud pricing", 5200, 1300, 70),
    ("search_core_de", "rent gpu server", 4300, 1075, 55),
    ("search_core_de", "free gpu for students", 620, 155, 0),
    ("search_core_nl", "gpu cloud provider", 4900, 1166, 43),
    ("search_core_nl", "what is a gpu", 410, 98, 0),
    ("search_generic_uk", "cloud computing course", 1450, 290, 0),
    ("search_generic_uk", "cloud computing jobs", 980, 196, 0),
    ("search_generic_uk", "cloud hosting", 3100, 620, 9),
    ("search_generic_uk", "free cloud storage", 720, 144, 0),
    ("search_generic_uk", "cloud backup", 45, 9, 0),  # too small to judge: must not be reported
]

ACTIONS = [  # action, category, primary, count, last recorded
    ("form_submit", "lead", "yes", 512, "2026-06-30"),
    ("thank_you_page", "lead", "yes", 505, "2026-06-30"),  # planted: same lead counted twice
    ("newsletter_signup", "engagement", "no", 96, "2026-06-29"),
    ("demo_booked", "qualified_lead", "yes", 14, "2026-05-08"),  # planted: went quiet
]

ADS = [  # campaign, ad, impressions a day, ctr at start, ctr at end
    ("social_prospecting_dach", "static_benchmark_v1", 5200, 0.0125, 0.0061),  # planted: fatigue
    ("social_prospecting_dach", "video_customer_v2", 4100, 0.0098, 0.0101),
    ("social_retargeting", "carousel_pricing_v3", 2300, 0.0150, 0.0142),
]


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main(folder="sample"):
    rnd = random.Random(7)
    os.makedirs(folder, exist_ok=True)
    days = [END - dt.timedelta(days=DAYS - 1 - i) for i in range(DAYS)]
    rows = []
    for name, budget, share, cpc, cr in CAMPAIGNS:
        carry = 0.0
        for i, day in enumerate(days):
            cost = min(budget, budget * share * rnd.uniform(0.985, 1.015))
            clicks = round(cost / (cpc * rnd.uniform(0.95, 1.05)))
            carry += clicks * cr
            conv = int(carry)
            carry -= conv
            if name == BREAK[0] and BREAK[1] <= i <= BREAK[2]:
                conv = 0
            rows.append([day, name, budget, f"{cost:.2f}", clicks * 40, clicks, conv])
    write(f"{folder}/campaigns.csv",
          ["date", "campaign", "daily_budget", "cost", "impressions", "clicks", "conversions"], rows)
    write(f"{folder}/search_terms.csv", ["campaign", "search_term", "cost", "clicks", "conversions"], TERMS)
    write(f"{folder}/conversion_actions.csv", ["action", "category", "primary", "count", "last_recorded"], ACTIONS)
    ads = []
    for camp, ad, imp, a, b in ADS:
        for i, day in enumerate(days):
            n = round(imp * rnd.uniform(0.95, 1.05))
            ads.append([day, camp, ad, n, round(n * (a + (b - a) * i / (DAYS - 1)))])
    write(f"{folder}/ads.csv", ["date", "campaign", "ad", "impressions", "clicks"], ads)


if __name__ == "__main__":
    main(*sys.argv[1:2])
