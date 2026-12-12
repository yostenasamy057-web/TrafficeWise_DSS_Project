# Stage 5 - Python Implementation & Verification Report
Generated 2026-12-11 18:47. Inputs read from project files; Excel workbook read-only.

## 1. AHP results (Python, full precision)

| ID | Criterion | Weight | Percent | Eigenvector |
|---|---|---|---|---|
| C1 | Implementation Cost | 0.25985507 | 25.98550725 | 0.25993239 |
| C2 | Traffic Reduction | 0.25985507 | 25.98550725 | 0.25993239 |
| C3 | Travel Time | 0.13826087 | 13.82608696 | 0.13815470 |
| C4 | Safety | 0.25985507 | 25.98550725 | 0.25993239 |
| C5 | CO2 Emission Reduction | 0.08217391 | 8.21739130 | 0.08204813 |

- lambda_max = 5.0099743923   (principal eigenvalue = 5.0099602776)
- CI = 0.0024935981   RI = 1.12   **CR = 0.0022264269** -> ACCEPTABLE (< 0.10)
- Sum of weights = 1.000000000000000

## 2. TOPSIS ranking (Python)

| Alt | Alternative | S_plus | S_minus | CC | Rank |
|---|---|---|---|---|---|
| A1 | Smart Traffic Lights | 0.028263 | 0.283310 | 0.909288 | 1 |
| A2 | Alternative Routes | 0.091968 | 0.259738 | 0.738509 | 2 |
| A5 | Smart Traffic Monitoring | 0.120976 | 0.259031 | 0.681647 | 3 |
| A3 | Road Expansion | 0.143517 | 0.213155 | 0.597622 | 4 |
| A4 | BRT-Based Dedicated Bus Lanes Package | 0.254073 | 0.128363 | 0.335645 | 5 |

## 3. Validation checks

**28 of 28 passed.**

| # | Check | Result | Detail |
|---|---|---|---|
| 1 | Pairwise matrix is 5x5 | PASS | (5, 5) |
| 2 | Pairwise diagonal = 1 | PASS |  |
| 3 | Pairwise reciprocals: a_ij * a_ji = 1 | PASS |  |
| 4 | All judgments within Saaty range [1/9, 9] | PASS |  |
| 5 | Decision matrix is 5x5 | PASS | (5, 5) |
| 6 | Decision matrix has no missing/NaN values | PASS |  |
| 7 | Decision matrix: all values numeric and finite | PASS |  |
| 8 | Criterion types in Dataset file match approved types | PASS | file=['Cost', 'Benefit', 'Cost', 'Benefit', 'Benefit'] |
| 9 | Workbook matrix agrees with CSV (CSV costs are rounded to whole EGP) | PASS | max cost difference = 0.214953 EGP (rounding only) |
| 10 | Normalized AHP columns each sum to 1 | PASS |  |
| 11 | AHP weights sum to 1 | PASS | sum = 1.000000000000000 |
| 12 | AHP weights all positive | PASS |  |
| 13 | lambda_max >= n (theory) | PASS | 5.00997439 |
| 14 | CI = (lambda_max - n)/(n-1) | PASS |  |
| 15 | RI for n=5 equals 1.12 | PASS |  |
| 16 | CR = CI / RI | PASS | 0.00222643 |
| 17 | CR < 0.10 (acceptable consistency) | PASS | CR = 0.002226 |
| 18 | Row-average weights ~ principal-eigenvector weights | PASS | max |diff| = 0.000126 |
| 19 | lambda_max (row-average) ~ eigenvalue | PASS | 5.009974 vs 5.009960 |
| 20 | Normalized columns have unit vector length (sum r^2 = 1) | PASS |  |
| 21 | Weights applied to the matching criterion (V = w_j * R, zero stays zero) | PASS | A3 CO2 reduction = 0 -> R = V = 0; ratio test skipped for zero cells only |
| 22 | Ideal directions correct (Benefit: A+>=A-, Cost: A+<=A-) | PASS |  |
| 23 | Every weighted value lies between A- and A+ (per column) | PASS |  |
| 24 | S+ and S- are non-negative | PASS |  |
| 25 | 0 <= CC <= 1 for all alternatives | PASS | [0.9093 0.7385 0.5976 0.3356 0.6816] |
| 26 | Ranks are a permutation of 1..5 (no ties) | PASS |  |
| 27 | Ranking is consistent with CC (rank 1 = highest, descending) | PASS |  |
| 28 | Independent loop-based TOPSIS gives identical CC | PASS | max |diff| = 0.00e+00 |

## 4. Python vs Excel comparison

- Values compared: 184  |  outside tolerance (1e-09): **0**
- Largest absolute difference: 4.292e-06  |  largest relative difference: 3.384e-15
- Tolerance is relative: |Excel - Python| <= 1e-9 x max(1, |value|), because costs are ~1e9 and a tiny relative error is a large absolute number.

| sheet | item | values | max_abs_diff | max_rel_diff | all_within_tol |
|---|---|---|---|---|---|
| AHP_Pairwise | pairwise matrix | 25 | 3.331e-16 | 3.331e-16 | True |
| AHP_Pairwise | column sums | 5 | 3.553e-15 | 9.268e-16 | True |
| AHP_Normalization | normalized matrix | 25 | 3.608e-16 | 3.608e-16 | True |
| AHP_Weights | weights | 5 | 3.886e-16 | 3.886e-16 | True |
| AHP_Consistency | weighted sum vector | 5 | 3.997e-15 | 3.068e-15 | True |
| AHP_Consistency | consistency vector | 5 | 3.553e-15 | 7.094e-16 | True |
| AHP_Consistency | lambda_max | 1 | 3.553e-15 | 7.091e-16 | True |
| AHP_Consistency | CI | 1 | 4.770e-18 | 4.770e-18 | True |
| AHP_Consistency | RI | 1 | 0.000e+00 | 0.000e+00 | True |
| AHP_Consistency | CR | 1 | 1.735e-18 | 1.735e-18 | True |
| TOPSIS_Decision_Matrix | decision matrix | 25 | 0.000e+00 | 0.000e+00 | True |
| TOPSIS_Normalization | vector lengths | 5 | 4.292e-06 | 3.384e-15 | True |
| TOPSIS_Normalization | normalized matrix | 25 | 4.996e-16 | 4.996e-16 | True |
| TOPSIS_Weighted_Matrix | weighted matrix | 25 | 4.163e-16 | 4.163e-16 | True |
| TOPSIS_Ideal_Solutions | A+ | 5 | 4.163e-16 | 4.163e-16 | True |
| TOPSIS_Ideal_Solutions | A- | 5 | 5.551e-17 | 5.551e-17 | True |
| TOPSIS_Distances | S+ | 5 | 2.776e-16 | 2.776e-16 | True |
| TOPSIS_Distances | S- | 5 | 4.996e-16 | 4.996e-16 | True |
| TOPSIS_Ranking | closeness coefficient | 5 | 4.441e-16 | 4.441e-16 | True |
| TOPSIS_Ranking | final rank | 5 | 0.000e+00 | 0.000e+00 | True |

No discrepancies: every Excel value agrees with Python to within floating-point rounding.
