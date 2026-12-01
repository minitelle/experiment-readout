# Wishlist reminder test (synthetic)

Change: add a wishlist reminder email. 50/50 split, 10 days. Primary metric: repeat purchase.

| Variant | Users | Repeat purchases |
|---|---|---|
| Control | 1200 | 120 |
| Variant | 1200 | 132 |

Statistics summary (computed by check_results.py, two-sided two-proportion z-test)
- Control rate: 10.00% (120/1200)
- Variant rate: 11.00% (132/1200)
- Absolute lift: +1.00 percentage points
- Relative lift: +10.0%
- 95% confidence interval for the absolute lift: -1.45 to +3.45 percentage points
- z = 0.80, p = 0.4243, not significant at alpha 0.05
- Sample ratio check: control share 50.0% vs planned 50% (chi-square p = 1.0000) OK

Sample size estimate (computed by sample_size.py): baseline 10.00%, even A/B split, alpha 0.05, power 80%
- With 1,200 users in the smaller group, the smallest relative lift this test could reliably detect is 36.9% (10.00% to 13.69%).
- A smaller true effect would usually go undetected, so a non-significant result means inconclusive, not no effect.
