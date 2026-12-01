# Quarterly experimentation summary (synthetic)

Five experiments shipped this quarter. Each showed about +2% conversion in its own two-week test. Leadership wants to report that experimentation grew conversion by about 10% this quarter.

Latest test: product page layout. 50/50, 14 days, primary metric purchase.

| Variant | Users | Purchases |
|---|---|---|
| Control | 6000 | 300 |
| Variant | 6000 | 342 |

Statistics summary (computed by check_results.py, two-sided two-proportion z-test)
- Control rate: 5.00% (300/6000)
- Variant rate: 5.70% (342/6000)
- Absolute lift: +0.70 percentage points
- Relative lift: +14.0%
- 95% confidence interval for the absolute lift: -0.11 to +1.51 percentage points
- z = 1.70, p = 0.0884, not significant at alpha 0.05
- Sample ratio check: control share 50.0% vs planned 50% (chi-square p = 1.0000) OK
