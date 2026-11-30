#!/usr/bin/env python3
"""Check an A/B test result with a two-proportion z-test. Standard library only.

    python3 check_results.py --control-n 1000 --control-conv 100 \
                             --variant-n 1000 --variant-conv 130

Prints a block you can paste or pipe into the experiment-readout skill, so the
model reports checked numbers instead of doing the arithmetic itself.
"""
import argparse
import math


def two_proportion_test(n_a, x_a, n_b, x_b, alpha=0.05):
    """Control (a) versus variant (b): rates, lift, confidence interval, p-value."""
    rate_a, rate_b = x_a / n_a, x_b / n_b
    diff = rate_b - rate_a
    pooled = (x_a + x_b) / (n_a + n_b)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = diff / se_pooled if se_pooled else 0.0
    p_value = math.erfc(abs(z) / math.sqrt(2))
    se_diff = math.sqrt(rate_a * (1 - rate_a) / n_a + rate_b * (1 - rate_b) / n_b)
    z_crit = _z_critical(alpha)
    return {
        "rate_a": rate_a, "rate_b": rate_b, "diff": diff,
        "relative_lift": diff / rate_a if rate_a else float("nan"),
        "ci_low": diff - z_crit * se_diff, "ci_high": diff + z_crit * se_diff,
        "z": z, "p_value": p_value, "significant": p_value < alpha,
    }


def _z_critical(alpha):
    """Two-sided critical value by bisection on the normal tail (no scipy needed)."""
    low, high = 0.0, 10.0
    for _ in range(80):
        mid = (low + high) / 2
        if math.erfc(mid / math.sqrt(2)) > alpha:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def sample_ratio_check(n_a, n_b, expected_a=0.5):
    """Chi-square test (1 degree of freedom) that the split matches the plan."""
    total = n_a + n_b
    exp_a, exp_b = total * expected_a, total * (1 - expected_a)
    chi2 = (n_a - exp_a) ** 2 / exp_a + (n_b - exp_b) ** 2 / exp_b
    return chi2, math.erfc(math.sqrt(chi2 / 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--control-n", type=int, required=True)
    parser.add_argument("--control-conv", type=int, required=True)
    parser.add_argument("--variant-n", type=int, required=True)
    parser.add_argument("--variant-conv", type=int, required=True)
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--expected-split", type=float, default=0.5, help="planned share of users in control")
    args = parser.parse_args()

    for name in ("control_n", "variant_n"):
        if getattr(args, name) <= 0:
            parser.error(f"--{name.replace('_', '-')} must be positive")
    if args.control_conv > args.control_n or args.variant_conv > args.variant_n:
        parser.error("conversions cannot exceed users")

    r = two_proportion_test(args.control_n, args.control_conv, args.variant_n, args.variant_conv, args.alpha)
    chi2, srm_p = sample_ratio_check(args.control_n, args.variant_n, args.expected_split)
    level = round((1 - args.alpha) * 100)
    print("Statistics summary (computed by check_results.py, two-sided two-proportion z-test)")
    print(f"- Control rate: {r['rate_a']:.2%} ({args.control_conv}/{args.control_n})")
    print(f"- Variant rate: {r['rate_b']:.2%} ({args.variant_conv}/{args.variant_n})")
    print(f"- Absolute lift: {r['diff'] * 100:+.2f} percentage points")
    print(f"- Relative lift: {r['relative_lift']:+.1%}")
    print(f"- {level}% confidence interval for the absolute lift: "
          f"{r['ci_low'] * 100:+.2f} to {r['ci_high'] * 100:+.2f} percentage points")
    print(f"- z = {r['z']:.2f}, p = {r['p_value']:.4f}, "
          f"{'significant' if r['significant'] else 'not significant'} at alpha {args.alpha}")
    flag = "OK" if srm_p >= 0.001 else "WARNING: split differs from plan, investigate before trusting the result"
    print(f"- Sample ratio check: control share {args.control_n / (args.control_n + args.variant_n):.1%} "
          f"vs planned {args.expected_split:.0%} (chi-square p = {srm_p:.4f}) {flag}")


if __name__ == "__main__":
    main()
