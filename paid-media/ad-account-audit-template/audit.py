"""Ad account export -> checked findings -> audit draft written by Claude.

The split is the point: code does every calculation, the model only writes. Before a draft is saved,
each number in it is looked up in the findings. A number that is not there is reported, not published.

Usage:
  python audit.py sample --brand acme                 findings only, no API key needed
  python audit.py sample --brand acme --draft         also writes the draft (needs ANTHROPIC_API_KEY)

Standard library only.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import statistics
import sys
import urllib.request
from collections import defaultdict

# Thresholds in one place. Change them for the account, not in the checks below.
CFG = {
    "zero_conv_cpa_multiple": 3,      # spend without a conversion, in account CPAs, before it is a finding
    "expensive_ratio": 2.0,           # campaign CPA / account CPA
    "min_conversions": 10,            # below this a campaign CPA is not judged
    "term_cpa_multiple": 1.5,         # same idea for a search term
    "gap_days": 3,                    # days in a row with clicks and no conversions
    "gap_expected": 5,                # conversions that should have come in during the gap
    "capped_share_of_budget": 0.95,
    "capped_share_of_days": 0.80,
    "duplicate_tolerance": 0.05,      # two primary actions of one category with counts this close
    "stale_days": 21,
    "fatigue_window": 14,
    "fatigue_drop": 0.30,
    "fatigue_min_impressions": 10000,
}
MODEL = os.environ.get("AUDIT_MODEL", "claude-opus-5-6")
ORDER = {"critical": 0, "high": 1, "medium": 2, "opportunity": 3}


def read(folder, name, required=False):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        if required:
            sys.exit(f"Missing file: {path}")
        return None
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def num(x):
    return float(str(x).replace(",", "") or 0)


def finding(check, severity, subject, fact, consequence, **numbers):
    return {"check": check, "severity": severity, "subject": subject, "fact": fact,
            "consequence": consequence, "numbers": numbers}


def account(rows):
    cost, conv = sum(num(r["cost"]) for r in rows), sum(num(r["conversions"]) for r in rows)
    return {"cost": round(cost), "conversions": round(conv), "cpa": round(cost / conv, 2) if conv else None,
            "from": min(r["date"] for r in rows), "to": max(r["date"] for r in rows),
            "days": len({r["date"] for r in rows}), "campaigns": len({r["campaign"] for r in rows})}


def by_campaign(rows):
    out = defaultdict(list)
    for r in sorted(rows, key=lambda r: r["date"]):
        out[r["campaign"]].append(r)
    return out


def check_cost(rows, acc):
    out = []
    for name, rs in by_campaign(rows).items():
        cost, conv = sum(num(r["cost"]) for r in rs), sum(num(r["conversions"]) for r in rs)
        if conv == 0 and cost >= CFG["zero_conv_cpa_multiple"] * acc["cpa"]:
            out.append(finding("spend_without_conversions", "high", name,
                               f"Spent {cost:.0f} with 0 conversions; the account pays {acc['cpa']} per conversion.",
                               "Either the goal is not a conversion and should be judged on another metric, or the money is lost.",
                               cost=round(cost), account_cpa=acc["cpa"]))
        elif conv >= CFG["min_conversions"] and cost / conv >= CFG["expensive_ratio"] * acc["cpa"]:
            cpa = cost / conv
            out.append(finding("expensive_campaign", "high", name,
                               f"Cost per conversion is {cpa:.2f}, {cpa / acc['cpa']:.1f} times the account average of {acc['cpa']}.",
                               "Check lead quality first. If it is not better, cap it and move budget.",
                               cpa=round(cpa, 2), ratio=round(cpa / acc["cpa"], 1), account_cpa=acc["cpa"],
                               cost=round(cost), conversions=round(conv)))
    return out


def check_gaps(rows):
    """Clicks go on, conversions stop. A tracking fault looks exactly like bad performance in a monthly view."""
    out = []
    for name, rs in by_campaign(rows).items():
        clicks, conv = sum(num(r["clicks"]) for r in rs), sum(num(r["conversions"]) for r in rs)
        if not conv:
            continue
        best, run = [], []
        for r in rs + [None]:
            if r and num(r["conversions"]) == 0 and num(r["clicks"]) > 0:
                run.append(r)
                continue
            best, run = (run if len(run) > len(best) else best), []
        gap_clicks = sum(num(r["clicks"]) for r in best)
        outside = clicks - gap_clicks
        expected = gap_clicks * conv / outside if outside else 0
        if len(best) >= CFG["gap_days"] and expected >= CFG["gap_expected"]:
            out.append(finding("conversion_gap", "critical", name,
                               f"{gap_clicks:.0f} clicks and 0 conversions from {best[0]['date']} to {best[-1]['date']} "
                               f"({len(best)} days). At its usual rate about {expected:.0f} were expected.",
                               "Rule out broken tracking before judging this campaign. Bids learned from these days.",
                               days=len(best), clicks=round(gap_clicks), expected=round(expected),
                               start=best[0]["date"], end=best[-1]["date"]))
    return out


def check_capped(rows, acc):
    out = []
    for name, rs in by_campaign(rows).items():
        capped = sum(num(r["cost"]) >= CFG["capped_share_of_budget"] * num(r["daily_budget"]) for r in rs)
        cost, conv = sum(num(r["cost"]) for r in rs), sum(num(r["conversions"]) for r in rs)
        if conv >= CFG["min_conversions"] and capped / len(rs) >= CFG["capped_share_of_days"] and cost / conv <= acc["cpa"]:
            out.append(finding("limited_by_budget", "opportunity", name,
                               f"Hit its daily budget on {capped} of {len(rs)} days at {cost / conv:.2f} per conversion "
                               f"(account: {acc['cpa']}).",
                               "Raise the budget in steps and watch the marginal cost, not the average.",
                               capped_days=capped, days=len(rs), cpa=round(cost / conv, 2), account_cpa=acc["cpa"]))
    return out


def check_terms(terms, acc, brand):
    out = []
    waste = [t for t in terms if num(t["conversions"]) == 0 and num(t["cost"]) >= CFG["term_cpa_multiple"] * acc["cpa"]]
    if waste:
        waste.sort(key=lambda t: -num(t["cost"]))
        total, spend = sum(num(t["cost"]) for t in waste), sum(num(t["cost"]) for t in terms)
        listed = "; ".join(f"{t['search_term']} ({num(t['cost']):.0f})" for t in waste[:10])
        out.append(finding("search_terms_without_conversions", "high", "search terms",
                           f"{len(waste)} terms spent {total:.0f} with 0 conversions, {100 * total / spend:.0f}% of the "
                           f"search term spend in the export: {listed}.",
                           "Read the list by meaning, then add negatives. Do not block a term only because it is new.",
                           terms=len(waste), cost=round(total), share_percent=round(100 * total / spend)))
    if brand:
        is_brand = [t for t in terms if any(b in t["search_term"].lower() for b in brand)]
        rest = [t for t in terms if t not in is_brand]
        bc, rc = sum(num(t["conversions"]) for t in is_brand), sum(num(t["conversions"]) for t in rest)
        if bc and rc:
            cpa_all = sum(num(t["cost"]) for t in terms) / (bc + rc)
            cpa_rest = sum(num(t["cost"]) for t in rest) / rc
            out.append(finding("brand_flatters_the_average", "medium", "brand search",
                               f"Brand terms bring {100 * bc / (bc + rc):.0f}% of search conversions. Search costs {cpa_all:.2f} per "
                               f"conversion with brand and {cpa_rest:.2f} without it.",
                               "Report the two separately and set targets on the figure without brand.",
                               brand_share_percent=round(100 * bc / (bc + rc)), cpa_all=round(cpa_all, 2), cpa_non_brand=round(cpa_rest, 2)))
    return out


def check_actions(actions, end):
    out, prim = [], [a for a in actions if a["primary"].strip().lower() in ("yes", "true", "1", "primary")]
    for i, a in enumerate(prim):
        for b in prim[i + 1:]:
            x, y = num(a["count"]), num(b["count"])
            if a["category"] == b["category"] and max(x, y) and abs(x - y) / max(x, y) <= CFG["duplicate_tolerance"]:
                out.append(finding("possible_double_count", "critical", f"{a['action']} + {b['action']}",
                                   f"Two primary actions in the category '{a['category']}' recorded {x:.0f} and {y:.0f}.",
                                   "Probably one lead counted twice. Until this is settled, every cost per conversion here may be about half the real one.",
                                   count_a=round(x), count_b=round(y)))
        quiet = (end - dt.date.fromisoformat(a["last_recorded"])).days
        if quiet >= CFG["stale_days"]:
            out.append(finding("quiet_conversion_action", "high", a["action"],
                               f"Primary action, last recorded on {a['last_recorded']}, {quiet} days before the end of the export.",
                               "Bidding may still optimise towards it. Test the tag, then fix it or make it secondary.",
                               days_quiet=quiet, last_recorded=a["last_recorded"]))
    return out


def check_fatigue(ads):
    out, groups, w = [], defaultdict(list), CFG["fatigue_window"]
    for r in sorted(ads, key=lambda r: r["date"]):
        groups[(r["campaign"], r["ad"])].append(r)
    for (camp, ad), rs in groups.items():
        if len(rs) < 2 * w:
            continue
        imp = [sum(num(r["impressions"]) for r in part) for part in (rs[:w], rs[-w:])]
        ctr = [sum(num(r["clicks"]) for r in part) / i if i else 0 for part, i in zip((rs[:w], rs[-w:]), imp)]
        if min(imp) >= CFG["fatigue_min_impressions"] and ctr[0] and 1 - ctr[1] / ctr[0] >= CFG["fatigue_drop"]:
            drop = round(100 * (1 - ctr[1] / ctr[0]))
            out.append(finding("creative_fatigue", "medium", f"{camp} / {ad}",
                               f"Click-through rate fell {drop}%: {100 * ctr[0]:.2f}% in the first {w} days, {100 * ctr[1]:.2f}% in the last {w}.",
                               "Brief a new version of the same idea before switching the ad off.",
                               drop_percent=drop, ctr_first=round(100 * ctr[0], 2), ctr_last=round(100 * ctr[1], 2)))
    return out


def run(folder, brand=()):
    rows = read(folder, "campaigns.csv", required=True)
    acc = account(rows)
    if not acc["cpa"]:
        sys.exit("No conversions in the export: fix tracking first, there is nothing to compare with.")
    end = dt.date.fromisoformat(acc["to"])
    found, skipped = check_cost(rows, acc) + check_gaps(rows) + check_capped(rows, acc), []
    for name, fn in (("search_terms.csv", lambda d: check_terms(d, acc, [b.lower() for b in brand])),
                     ("conversion_actions.csv", lambda d: check_actions(d, end)),
                     ("ads.csv", check_fatigue)):
        data = read(folder, name)
        if data is None:
            skipped.append(name)
        else:
            found += fn(data)
    found.sort(key=lambda f: ORDER[f["severity"]])
    for i, f in enumerate(found, 1):
        f["id"] = f"F{i}"
    return {"account": acc, "findings": found, "not_checked": skipped}


PROMPT = """You are writing the first draft of an ad account audit for the owner of the account.
Below is JSON produced by code. It is the only source you have.

Rules:
- Use only numbers that appear in the JSON, written as they are there. Do not add, divide, round or annualise anything.
- Cite the finding id, like [F2], after every claim.
- Order: what makes the data unreliable, then where money is lost, then where there is room to grow.
- If a critical tracking finding exists, say in the first paragraph which other findings it puts in doubt.
- For each finding: the fact, why it matters, the first action and what would prove the finding wrong.
- Findings can overlap. Never add their costs together.
- If "not_checked" is not empty, say what was not checked.
- No greeting, no praise, no benchmarks from outside. Plain English, Markdown, at most 600 words.

JSON:
"""


def build_prompt(result):
    return PROMPT + json.dumps(result, ensure_ascii=False, indent=1)


def ask_claude(prompt):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("Set ANTHROPIC_API_KEY to write the draft. findings.json is already saved.")
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps({"model": MODEL, "max_tokens": 4000,
                         "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        body = json.load(r)
    return "".join(b.get("text", "") for b in body["content"])


NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")


def canon(s):
    return f"{float(s.replace(',', '')):g}"


def unknown_numbers(draft, result):
    """Numbers in the draft that the findings do not contain. Ids, list markers and headings are ignored."""
    known = {canon(n) for n in NUMBER.findall(json.dumps(result, ensure_ascii=False))}
    text = re.sub(r"\[?\bF\d+\b\]?", " ", draft)
    text = re.sub(r"(?m)^\s*(?:#+\s*)?\d+[.)]\s", " ", text)
    return sorted({n for n in NUMBER.findall(text) if canon(n) not in known}, key=lambda n: float(n.replace(",", "")))


def main():
    p = argparse.ArgumentParser(description="Ad account export to audit draft")
    p.add_argument("folder")
    p.add_argument("--brand", nargs="*", default=[], help="words that mark a brand search")
    p.add_argument("--draft", action="store_true", help="write the draft with Claude")
    a = p.parse_args()
    result = run(a.folder, a.brand)
    with open(os.path.join(a.folder, "findings.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    for f in result["findings"]:
        print(f"{f['id']:<4}{f['severity']:<12}{f['subject']}: {f['fact']}")
    if result["not_checked"]:
        print("Not checked, file missing:", ", ".join(result["not_checked"]))
    if a.draft:
        draft = ask_claude(build_prompt(result))
        bad = unknown_numbers(draft, result)
        name = "audit_draft.REVIEW.md" if bad else "audit_draft.md"
        with open(os.path.join(a.folder, name), "w", encoding="utf-8") as f:
            f.write(draft)
        print(f"Saved {name}")
        if bad:
            print("Numbers that are not in the findings, check them by hand:", ", ".join(bad))


if __name__ == "__main__":
    main()
