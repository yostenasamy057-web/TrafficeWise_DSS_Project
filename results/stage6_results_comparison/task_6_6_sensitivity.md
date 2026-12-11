# Task 6.6 - Sensitivity Analysis of the Criteria Weights

*Scope note: Hypothetical Alexandria Traffic Management Authority. The dataset represents a Greater Cairo corridor scenario (literature-informed estimates and assumptions), not Alexandria field measurements.*

**How to read this report.** Sections marked **[Mathematical result]** are calculated by re-running the Stage 5 TOPSIS function on changed weights. Sections marked **[Interpretation]** are our explanations of those numbers. Nothing here changes the approved Stage 5 results: the decision matrix, the criterion types and the approved AHP weights are only read; every scenario is a hypothetical change, not a measurement or a prediction.

## 1. Question and method [Mathematical result]

**Question.** The approved ranking selects A1 using the AHP weights, which come from our own judgments. Would A1 still be chosen if those weights were somewhat different?

**What is changed and what is not.** Only the weight vector changes. The decision matrix (including A3's CO₂ value of 0%), the Cost/Benefit directions and the TOPSIS procedure are unchanged, and the Stage 5 `run_topsis()` function is re-run for every scenario.

**Weight rule (weights stay ≥ 0 and always sum to 1).** To set criterion j to a new weight w_j', every other weight is rescaled proportionally: w_k' = w_k × (1 − w_j') / (1 − w_j). This is one reasonable rule among several; other rules would give somewhat different numbers.

| Set | What is varied | Scenarios |
|---|---|---|
| A | One criterion at a time: its weight × (1 −50%, −25%, +25%, +50%) | 20 |
| B | One criterion at a time: its weight swept from 0.00 to 0.80 in steps of 0.05 | 85 (20 within ±50% of the approved weight, 65 exploratory) |
| C | Named perspectives: equal weights, and one criterion set to 0.40 (cost, traffic, travel time, safety, CO₂) | 6 |
| Switch points | Fine scan (step 0.001, range 0.00-0.80) plus bisection: the weight at which rank 1 first changes, and at which the full order first changes | 10 (5 criteria × decrease/increase) |

A scenario is called **exploratory (extreme)** when the changed weight is more than ±50% away from its approved AHP weight. These weights are far outside what the approved judgments support, so they are reported but not used as evidence.

**Three kinds of scenario are kept apart in this report.** (1) *Moderate weight variations*: Set A and the points of Set B within ±50% of the approved weight (40 scenarios). (2) *Alternative decision-maker perspectives*: Set C (6 scenarios). These state different priorities, and in 6 of 6 at least one weight is more than ±50% away from its approved value (up to +387%), so they are not moderate variations. (3) *Extreme exploratory scenarios*: the points of Set B outside ±50% (65 scenarios).

## 2. Baseline (approved weights) [Mathematical result]

| Criterion | Approved weight | % |
|---|---|---|
| C1 Implementation Cost | 0.259855 | 25.99% |
| C2 Traffic Reduction | 0.259855 | 25.99% |
| C3 Travel Time | 0.138261 | 13.83% |
| C4 Safety | 0.259855 | 25.99% |
| C5 CO₂ Emission Reduction | 0.082174 | 8.22% |

Baseline ranking: **A1 > A2 > A5 > A3 > A4** (A1 CC = 0.9093; margin over the runner-up = 0.1708).

## 3. Set A - one weight at a time [Mathematical result]

Each cell shows the new weight and either *same order* (the ranking equals the baseline) or the new ranking order in **bold**.

| Criterion | −50% | −25% | +25% | +50% |
|---|---|---|---|---|
| C1 Implementation Cost | 0.1299: **A1 > A2 > A4 > A5 > A3** | 0.1949: same order | 0.3248: same order | 0.3898: same order |
| C2 Traffic Reduction | 0.1299: **A1 > A5 > A2 > A3 > A4** | 0.1949: same order | 0.3248: same order | 0.3898: same order |
| C3 Travel Time | 0.0691: same order | 0.1037: same order | 0.1728: same order | 0.2074: same order |
| C4 Safety | 0.1299: same order | 0.1949: same order | 0.3248: same order | 0.3898: **A1 > A5 > A2 > A3 > A4** |
| C5 CO₂ Emission Reduction | 0.0411: same order | 0.0616: same order | 0.1027: same order | 0.1233: same order |

- Rank 1 changed in **0** of 20 scenarios. The full order changed in **3**: A_C1_minus50 (pairs that swap places: A5 and A4; A3 and A4); A_C2_minus50 (pairs that swap places: A2 and A5); A_C4_plus50 (pairs that swap places: A2 and A5).

## 4. Set B - weight sweeps and switch points [Mathematical result]

Within ±50% of the approved weights (20 scenarios) rank 1 changed in **0** and the full order in **2**. In the 65 exploratory scenarios rank 1 changed in **8** and the full order in **34**.

Switch points: the weight at which the result first changes when one criterion's weight moves away from its approved value (all other weights rescaled proportionally).

| Criterion | Approved weight | Direction | Rank 1 first changes at | New rank 1 | Change vs approved | Full order first changes at | Pair that swaps | Change vs approved |
|---|---|---|---|---|---|---|---|---|
| C1 Implementation Cost | 0.259855 | decrease | none in range | - | - | 0.167 | A3 and A4 | -36% |
| C1 Implementation Cost | 0.259855 | increase | none in range | - | - | none in range | - | - |
| C2 Traffic Reduction | 0.259855 | decrease | none in range | - | - | 0.172 | A2 and A5 | -34% |
| C2 Traffic Reduction | 0.259855 | increase | none in range | - | - | 0.455 | A3 and A4 | +75% |
| C3 Travel Time | 0.138261 | decrease | none in range | - | - | none in range | - | - |
| C3 Travel Time | 0.138261 | increase | none in range | - | - | none in range | - | - |
| C4 Safety | 0.259855 | decrease | none in range | - | - | none in range | - | - |
| C4 Safety | 0.259855 | increase | 0.799 (exploratory) | A4 | +207% | 0.376 | A2 and A5 | +45% |
| C5 CO₂ Emission Reduction | 0.082174 | decrease | none in range | - | - | none in range | - | - |
| C5 CO₂ Emission Reduction | 0.082174 | increase | 0.456 (exploratory) | A4 | +455% | 0.217 | A3 and A4 | +164% |

*'none in range' means no change was found while scanning the weight from 0.00 to 0.80; it does not prove that no change exists beyond that range.*

Scenarios in which rank 1 is no longer A1: B_C4_w0.80 (A4 first, margin 0.0017), B_C5_w0.50 (A4 first, margin 0.0442), B_C5_w0.55 (A4 first, margin 0.0891), B_C5_w0.60 (A4 first, margin 0.1289), B_C5_w0.65 (A4 first, margin 0.1643), B_C5_w0.70 (A4 first, margin 0.1959), B_C5_w0.75 (A4 first, margin 0.2244), B_C5_w0.80 (A4 first, margin 0.2502). All of them are exploratory.

## 5. Set C - named perspectives [Mathematical result]

| Scenario | C1 | C2 | C3 | C4 | C5 | Largest change vs approved weight | Ranking order | A1 CC | A1 margin over 2nd |
|---|---|---|---|---|---|---|---|---|---|
| Equal weights | 0.200 | 0.200 | 0.200 | 0.200 | 0.200 | C5 +143% | **A1 > A2 > A5 > A4 > A3** | 0.8155 | 0.2100 |
| Cost-focused | 0.400 | 0.211 | 0.112 | 0.211 | 0.067 | C1 +54% | A1 > A2 > A5 > A3 > A4 | 0.9457 | 0.1056 |
| Traffic-reduction-focused | 0.211 | 0.400 | 0.112 | 0.211 | 0.067 | C2 +54% | A1 > A2 > A5 > A3 > A4 | 0.9223 | 0.2410 |
| Travel-time-focused | 0.181 | 0.181 | 0.400 | 0.181 | 0.057 | C3 +189% | A1 > A2 > A5 > A3 > A4 | 0.9098 | 0.1749 |
| Safety-focused | 0.211 | 0.211 | 0.112 | 0.400 | 0.067 | C4 +54% | **A1 > A5 > A2 > A3 > A4** | 0.8791 | 0.1918 |
| CO₂-reduction-focused | 0.170 | 0.170 | 0.090 | 0.170 | 0.400 | C5 +387% | **A1 > A4 > A5 > A2 > A3** | 0.7251 | 0.0649 |

Bold = the order differs from the baseline.

These are *alternative perspectives*, not small changes: each one expresses a different priority (including strong priority on a single criterion), so a result under Set C answers 'what would a decision-maker with these priorities choose?', not 'is the approved result sensitive to small changes?'.

## 6. Summary of all scenarios [Mathematical result]

**By kind of scenario** (this is how the results should be read):

| Kind of scenario | Scenarios | Rank 1 stays A1 | Rank 1 changed | Full order changed | Smallest margin of rank 1 |
|---|---|---|---|---|---|
| Moderate weight variations (Set A + Set B within ±50%) | 40 | 40 | 0 | 5 | 0.1091 |
| Alternative decision-maker perspectives (Set C) | 6 | 6 | 0 | 3 | 0.0649 |
| Extreme exploratory scenarios (Set B outside ±50%) | 65 | 57 | 8 | 34 | 0.0017 |

**By set** (as saved in `sensitivity_summary.csv`):

| Group | Scenarios | Rank 1 changed | Rank 1 unchanged | Full order changed | Largest rank movement (sum of positions) | Smallest margin of rank 1 | Scenario |
|---|---|---|---|---|---|---|---|
| A (one-at-a-time, +/-25% and +/-50%) | 20 | 0 | 20 | 3 | 4 | 0.1091 | A_C2_minus50 |
| B within +/-50% of baseline weight | 20 | 0 | 20 | 2 | 2 | 0.1248 | B_C2_w0.15 |
| B exploratory (extreme weights) | 65 | 8 | 57 | 34 | 8 | 0.0017 | B_C4_w0.80 |
| C (named perspectives) | 6 | 0 | 6 | 3 | 6 | 0.0649 | C_focus_C5 |
| All scenarios (A + B + C) | 111 | 8 | 103 | 42 | 8 | 0.0017 | B_C4_w0.80 |

## 7. Interpretation [Interpretation]

- **Moderate weight variations (Set A and Set B within ±50%).** A1 was ranked first in **40 of 40** scenarios. Each changes one weight by at most ±50% of its approved value, so this is the part of the analysis that tests whether the result depends on the exact AHP judgments.
- **Alternative decision-maker perspectives (Set C).** A1 was ranked first in **6 of 6** scenarios. These are different priorities, not small changes: in 6 of 6 at least one weight is more than ±50% away from its approved value (largest change 387% in C_focus_C5). They show what a decision-maker with other priorities would obtain.
- **Extreme exploratory scenarios (Set B outside ±50%).** A1 was ranked first in 57 of 65; it lost first place in 8, only to A4. These weights are far outside what the approved judgments support, so they are reported for completeness and are not evidence about the approved decision.
- **What would be needed to displace A1.** C4 Safety would have to rise to about 0.799 (+207% against its approved weight of 0.260) before A4 takes first place; C5 CO₂ Emission Reduction would have to rise to about 0.456 (+455% against its approved weight of 0.082) before A4 takes first place. For the other criteria no such change was found between 0.00 and 0.80.
- **Conclusion (conditional).** For this dataset, A1 stays first under moderate variations of the AHP weights and under the 6 named perspectives; the only way found to displace it was an extreme weight. This supports the choice of A1 as not dependent on the exact weights, but it does not test the decision matrix itself (see the limits).
- **Positions 2 to 5 are less stable than rank 1.** The full order changed in 5 of 40 moderate variations, 3 of 6 perspectives and 34 of 65 extreme scenarios. The first swaps appear at: A2 and A5 when C2 falls to 0.172 (-34%, within ±50%); A3 and A4 when C1 falls to 0.167 (-36%, within ±50%); A2 and A5 when C4 rises to 0.376 (+45%, within ±50%); A3 and A4 when C2 rises to 0.455 (+75%, beyond ±50%); A3 and A4 when C5 rises to 0.217 (+164%, beyond ±50%).
- **CO₂-focused perspective.** With C5 = 0.40 (+387% of its approved weight) the ranking becomes A1 > A4 > A5 > A2 > A3; A1 stays first, but its margin over the runner-up falls to 0.0649 (baseline 0.1708). A4 (BRT package), which is best on Safety and CO₂ reduction, tends to gain when those criteria carry more weight.
- **Which weights matter.** Rank 1 did not change for any weight of C1 Implementation Cost, C2 Traffic Reduction, C3 Travel Time between 0.00 and 0.80; the full order did not change either for C3 Travel Time in that range.

## 8. Limits

- Only the weights were varied. The decision matrix was not: for example the uncertainty of A4's cost (broader BRT package, disputed length) and A3's low-confidence 0% CO₂ value are not tested here.
- Weights were changed one criterion at a time (and in the named perspectives); simultaneous changes of several weights were not explored.
- The proportional rescaling rule is one choice; results for 'a criterion weight of x' depend on it.
- Scans cover weights from 0.00 to 0.80 only. The scenarios are hypothetical and carry no probabilities.
- The data are literature-informed estimates and assumptions on a hypothetical Greater Cairo corridor, not field measurements. The conclusion is conditional on those data and on the approved judgments, not an absolute truth.
