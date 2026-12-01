# Search suggestion wording test (synthetic)

Change: reword search suggestions. 50/50 split, 21 days. Primary metric: search-to-click rate.

| Variant | Users | Clicked |
|---|---|---|
| Control | 5000 | 500 |
| Variant | 5000 | 590 |

Statistics summary (computed by check_results.py, two-sided two-proportion z-test)
- Control rate: 10.00% (500/5000)
- Variant rate: 11.80% (590/5000)
- Absolute lift: +1.80 percentage points
- Relative lift: +18.0%
- 95% confidence interval for the absolute lift: +0.58 to +3.02 percentage points
- z = 2.89, p = 0.0039, significant at alpha 0.05
- Sample ratio check: control share 50.0% vs planned 50% (chi-square p = 1.0000) OK
