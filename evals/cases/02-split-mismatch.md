# Checkout button copy test (synthetic example)

Change: the checkout button says "Complete order" (control) or "Pay securely" (variant).
Audience: logged-in shoppers on web. Planned split: 50/50. Primary metric: checkout completion.
Dates: 14 days, 2026-03-02 to 2026-03-15. Checked daily; stopped on day 14 as planned.

| Variant | Users | Completed checkout |
|---|---|---|
| Control | 5200 | 520 |
| Variant | 4800 | 540 |

Secondary metric (average order value) was also tracked and looks flat. No segments were analysed.

Statistics summary (computed by check_results.py, two-sided two-proportion z-test)
- Control rate: 10.00% (520/5200)
- Variant rate: 11.25% (540/4800)
- Absolute lift: +1.25 percentage points
- Relative lift: +12.5%
- 95% confidence interval for the absolute lift: +0.04 to +2.46 percentage points
- z = 2.03, p = 0.0425, significant at alpha 0.05
- Sample ratio check: control share 52.0% vs planned 50% (chi-square p = 0.0001) WARNING: split differs from plan, investigate before trusting the result
