#!/usr/bin/env python3
"""How much traffic does a test or a holdout need? Standard library only.

Plan a test (users needed):
    python3 sample_size.py --baseline 0.04 --lift 0.05
    python3 sample_size.py --baseline 0.04 --lift 0.05 --holdout-share 0.05 --daily-users 100000

What could a finished test have detected (minimum detectable lift):
    python3 sample_size.py --baseline 0.04 --users-per-group 20000

Table for a README or a planning doc:
    python3 sample_size.py --baseline 0.04 --table --holdout-share 0.05

Uses a two-sided two-proportion z-test with normal approximations (Fleiss formula
for unequal groups). It is a planning estimate, not a guarantee, and it covers
conversion-style metrics only.
"""
import argparse
import math

from check_results import _z_critical

LIFTS = (0.01, 0.02, 0.05, 0.10)


def required_users(baseline, relative_lift, alpha=0.05, power=0.80, small_share=0.5):
    """Users needed in the smaller group, and in total, to detect a relative lift.

    small_share is the smaller group's share of all users (0.5 for an even split,
    0.05 for a 5% holdout).
    """
    p1 = baseline
    p2 = baseline * (1 + relative_lift)
    if not 0 < p1 < 1 or not 0 < p2 < 1:
        raise ValueError("baseline and baseline x (1 + lift) must both be between 0 and 1")
    if not 0 < small_share <= 0.5:
        raise ValueError("small_share must be above 0 and at most 0.5")
    r = (1 - small_share) / small_share
    z_alpha, z_beta = _z_critical(alpha), _z_critical(2 * (1 - power))
    pbar = (p1 + r * p2) / (1 + r)
    n_small = (z_alpha * math.sqrt((1 + 1 / r) * pbar * (1 - pbar))
               + z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2) / r)) ** 2 / (p2 - p1) ** 2
    return math.ceil(n_small), math.ceil(n_small / small_share)


def power_for(baseline, relative_lift, n_small, alpha=0.05, small_share=0.5):
    """Chance of detecting the lift with n_small users in the smaller group."""
    p1, p2 = baseline, baseline * (1 + relative_lift)
    r = (1 - small_share) / small_share
    pbar = (p1 + r * p2) / (1 + r)
    se0 = math.sqrt((1 + 1 / r) * pbar * (1 - pbar) / n_small)
    se1 = math.sqrt(p1 * (1 - p1) / n_small + p2 * (1 - p2) / (r * n_small))
    x = (abs(p2 - p1) - _z_critical(alpha) * se0) / se1
    return 0.5 * math.erfc(-x / math.sqrt(2))


def minimum_detectable_lift(baseline, n_small, alpha=0.05, power=0.80, small_share=0.5):
    """Smallest relative lift detectable with the given smaller-group size."""
    low, high = 1e-6, 1.0
    if baseline * (1 + high) >= 1:
        high = (1 - baseline) / baseline * 0.999
    if power_for(baseline, high, n_small, alpha, small_share) < power:
        return None
    for _ in range(80):
        mid = (low + high) / 2
        if power_for(baseline, mid, n_small, alpha, small_share) < power:
            low = mid
        else:
            high = mid
    return high


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--baseline", type=float, required=True, help="baseline conversion rate, for example 0.04")
    parser.add_argument("--lift", type=float, help="relative lift to detect, for example 0.05 for +5%%")
    parser.add_argument("--users-per-group", type=int, help="users in the smaller group, to find the minimum detectable lift")
    parser.add_argument("--holdout-share", type=float, default=0.5,
                        help="smaller group's share of users: 0.5 for an A/B test, 0.05 for a 5%% holdout")
    parser.add_argument("--daily-users", type=int, help="eligible users arriving per day, to estimate duration")
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--power", type=float, default=0.80)
    parser.add_argument("--table", action="store_true", help="print users needed for common lifts")
    args = parser.parse_args()

    share = args.holdout_share
    label = "even A/B split" if share == 0.5 else f"{share:.0%} holdout"
    header = (f"Sample size estimate (computed by sample_size.py): baseline {args.baseline:.2%}, "
              f"{label}, alpha {args.alpha}, power {args.power:.0%}")

    if args.table:
        print(header)
        print("| Relative lift to detect | Users in the smaller group | Total users needed |")
        print("|---|---|---|")
        for lift in LIFTS:
            small, total = required_users(args.baseline, lift, args.alpha, args.power, share)
            print(f"| {lift:.0%} | {small:,} | {total:,} |")
    elif args.users_per_group:
        mde = minimum_detectable_lift(args.baseline, args.users_per_group, args.alpha, args.power, share)
        print(header)
        if mde is None:
            print(f"- With {args.users_per_group:,} users in the smaller group, no lift is detectable at this power.")
        else:
            print(f"- With {args.users_per_group:,} users in the smaller group, the smallest relative lift this test "
                  f"could reliably detect is {mde:.1%} ({args.baseline:.2%} to {args.baseline * (1 + mde):.2%}).")
            print("- A smaller true effect would usually go undetected, so a non-significant result means "
                  "inconclusive, not no effect.")
    elif args.lift is not None:
        small, total = required_users(args.baseline, args.lift, args.alpha, args.power, share)
        print(header)
        print(f"- To detect a {args.lift:.0%} relative lift ({args.baseline:.2%} to "
              f"{args.baseline * (1 + args.lift):.2%}): {small:,} users in the smaller group, {total:,} in total.")
        if args.daily_users:
            print(f"- At {args.daily_users:,} eligible users a day, reaching {total:,} users takes about "
                  f"{math.ceil(total / args.daily_users)} days.")
    else:
        parser.error("give --lift, --users-per-group, or --table")


if __name__ == "__main__":
    main()
