#!/usr/bin/env python3
"""Clicks per variant needed to detect a relative lift in conversion rate.

Usage:  python3 sample_size.py <baseline_rate> <relative_lift> [clicks_per_day]
Example: python3 sample_size.py 0.03 0.5 15
         -> clicks per variant, and days for both variants at 15 clicks/day

Two-sided two-proportion z-test, alpha 0.05, power 0.8.
"""
import sys
from math import ceil, sqrt
from statistics import NormalDist


def clicks_per_variant(p1, lift, alpha=0.05, power=0.8):
    z = NormalDist().inv_cdf
    p2 = p1 * (1 + lift)
    pb = (p1 + p2) / 2
    num = (z(1 - alpha / 2) * sqrt(2 * pb * (1 - pb)) + z(power) * sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return ceil(num / (p2 - p1) ** 2)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    p1, lift = float(sys.argv[1]), float(sys.argv[2])
    n = clicks_per_variant(p1, lift)
    print(f"baseline {p1:.1%}, lift +{lift:.0%}: {n} clicks per variant, {2 * n} total")
    if len(sys.argv) > 3:
        cpd = float(sys.argv[3])
        print(f"at {cpd:g} clicks/day: about {ceil(2 * n / cpd)} days")
