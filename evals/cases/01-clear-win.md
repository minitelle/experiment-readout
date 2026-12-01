# Checkout reassurance badge test (synthetic)

Change: add a 'secure checkout' badge under the pay button. Audience: all web shoppers. Planned split 50/50. Primary metric: checkout completion. 14 days, stopped as planned.

| Variant | Users | Completed |
|---|---|---|
| Control | 4000 | 400 |
| Variant | 4000 | 480 |

Statistics summary (computed by check_results.py, two-sided two-proportion z-test)
- Control rate: 10.00% (400/4000)
- Variant rate: 12.00% (480/4000)
- Absolute lift: +2.00 percentage points
- Relative lift: +20.0%
- 95% confidence interval for the absolute lift: +0.63 to +3.37 percentage points
- z = 2.86, p = 0.0043, significant at alpha 0.05
- Sample ratio check: control share 50.0% vs planned 50% (chi-square p = 1.0000) OK
