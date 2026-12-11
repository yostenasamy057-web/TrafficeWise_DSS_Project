# Task 6.3 - Explaining the Decision: Why A1 Ranks First

*Scope note: Hypothetical Alexandria Traffic Management Authority. The dataset represents a Greater Cairo corridor scenario (literature-informed estimates and assumptions), not Alexandria field measurements.*

**How to read this report.** Sections marked **[Mathematical result]** are calculated from the approved Stage 5 weights and decision matrix. Sections marked **[Interpretation]** are our explanations of those numbers. Nothing here changes the Stage 5 results: the baseline TOPSIS is re-run with the Stage 5 function and reproduces them exactly.

## 1. The idea in plain language [Interpretation]

TOPSIS imagines two *reference points* that are not real alternatives:
- **Positive ideal solution (A+)** - a dream alternative that takes the best weighted value on every criterion (cheapest cost, highest traffic reduction, shortest travel time, highest safety, highest CO₂ reduction).
- **Negative ideal solution (A-)** - a nightmare alternative that takes the worst weighted value on every criterion.

Each real alternative is then measured by two distances: **S+** (how far it is from the dream - smaller is better) and **S-** (how far it is from the nightmare - larger is better). The score **CC = S- / (S+ + S-)** combines them: close to 1 means near the dream and far from the nightmare.

## 2. The two reference points with our actual numbers [Mathematical result]

| Criterion | Type | Weight | A+ (best weighted value) | taken from | A- (worst weighted value) | taken from |
|---|---|---|---|---|---|---|
| C1 Implementation Cost | Cost | 0.2599 | 0.003585 | A2 | 0.256098 | A4 |
| C2 Traffic Reduction | Benefit | 0.2599 | 0.166917 | A1 | 0.055639 | A5 |
| C3 Travel Time | Cost | 0.1383 | 0.057242 | A1 | 0.065309 | A5 |
| C4 Safety | Benefit | 0.2599 | 0.145906 | A4 | 0.072953 | A3 |
| C5 CO₂ Emission Reduction | Benefit | 0.0822 | 0.064601 | A4 | 0.000000 | A3 |

Cost criteria take the *smallest* value as best; Benefit criteria take the *largest*. Both reference points are built from real alternatives' values, column by column, so no single alternative is A+ or A-.

## 3. The mathematics [Mathematical result]

For alternative *i* and criterion *j*, with weighted normalized value v_ij (Stage 5):

- S+_i = sqrt( sum_j (v_ij - A+_j)^2 )     S-_i = sqrt( sum_j (v_ij - A-_j)^2 )     CC_i = S-_i / (S+_i + S-_i)
- Because S is a square root of a *sum*, the pieces that add up are the **squared differences**. We call (v_ij - A+_j)^2 criterion j's *contribution to S+^2*, and its **share** is that piece divided by the total S+^2 (same for S-).

### 3.1 Worked example: A1 Smart Traffic Lights

**Distance to the positive ideal (A+)**

| Criterion | v (A1) | A+ | difference | difference² (contribution to S+²) | share of S+² |
|---|---|---|---|---|---|
| C1 Implementation Cost | 0.005163 | 0.003585 | 0.001578 | 0.0000025 | 0.3% |
| C2 Traffic Reduction | 0.166917 | 0.166917 | 0.000000 | 0.0000000 | 0.0% |
| C3 Travel Time | 0.057242 | 0.057242 | 0.000000 | 0.0000000 | 0.0% |
| C4 Safety | 0.127668 | 0.145906 | -0.018238 | 0.0003326 | 41.6% |
| C5 CO₂ Emission Reduction | 0.043067 | 0.064601 | -0.021534 | 0.0004637 | 58.0% |
| **Total** | | | | **S+² = 0.0007988** | 100% |

S+ = sqrt(0.0007988) = **0.028263**

**Distance to the negative ideal (A-)**

| Criterion | v (A1) | A- | difference | difference² (contribution to S-²) | share of S-² |
|---|---|---|---|---|---|
| C1 Implementation Cost | 0.005163 | 0.256098 | -0.250935 | 0.0629685 | 78.5% |
| C2 Traffic Reduction | 0.166917 | 0.055639 | 0.111278 | 0.0123827 | 15.4% |
| C3 Travel Time | 0.057242 | 0.065309 | -0.008068 | 0.0000651 | 0.1% |
| C4 Safety | 0.127668 | 0.072953 | 0.054715 | 0.0029937 | 3.7% |
| C5 CO₂ Emission Reduction | 0.043067 | 0.000000 | 0.043067 | 0.0018548 | 2.3% |
| **Total** | | | | **S-² = 0.0802648** | 100% |

S- = sqrt(0.0802648) = **0.283310**

**CC = S- / (S+ + S-) = 0.283310 / (0.028263 + 0.283310) = 0.909288**  (rank 1 of 5)

### 3.2 Which criteria shape A1's position [Mathematical result]

- **Distance to the positive ideal (S+).** A1 sits exactly on the ideal for C2 Traffic Reduction, C3 Travel Time (difference = 0). Its S+² of 0.0007988 comes almost entirely from C5 CO₂ Emission Reduction (58.0%) and C4 Safety (41.6%), the two criteria where A4 holds the ideal.
- **Distance to the negative ideal (S-).** The largest part is C1 Implementation Cost (78.5%), then C2 Traffic Reduction (15.4%), then C4 Safety (3.7%).
- **Compared with every alternative:** A1 has the smallest S+ (0.0283 vs 0.0920 for the next best) and the largest S- (0.2833 vs 0.2597 for the next best), which is exactly why its CC is the highest.

## 4. How the AHP weights enter [Mathematical result]

Since v_ij = w_j × r_ij and the ideals are built from the same weighted columns, every difference is also the weight times a *normalized* gap, so

**contribution_j = w_j² × (normalized gap_j)²**

This is the exact link between AHP and TOPSIS: AHP supplies w_j, and TOPSIS squares it when turning gaps into distance. Weights for A1 (identical for all alternatives):

| Criterion | weight w | w² | normalized gap to best | w² × gap² (S+² part) | normalized gap to worst | w² × gap² (S-² part) |
|---|---|---|---|---|---|---|
| C1 Implementation Cost | 0.2599 | 0.06752 | 0.00607 | 0.0000025 | 0.96567 | 0.0629685 |
| C2 Traffic Reduction | 0.2599 | 0.06752 | 0.00000 | 0.0000000 | 0.42823 | 0.0123827 |
| C3 Travel Time | 0.1383 | 0.01912 | 0.00000 | 0.0000000 | 0.05835 | 0.0000651 |
| C4 Safety | 0.2599 | 0.06752 | 0.07019 | 0.0003326 | 0.21056 | 0.0029937 |
| C5 CO₂ Emission Reduction | 0.0822 | 0.00675 | 0.26205 | 0.0004637 | 0.52410 | 0.0018548 |

- The same normalized gap counts 10.0 times more on C1 (w = 0.2599) than on C5 (w = 0.0822), because squared weights are compared (0.06752 vs 0.00675).

## 5. Why A1 beats the runner-up A2 [Mathematical result]

Differences are A1 minus A2 in squared distance. For S+², **negative is good for A1** (closer to the ideal); for S-², **positive is good for A1** (farther from the worst).

| Criterion | A1 S+² part | A2 S+² part | A1 − A2 (S+²) | A1 S-² part | A2 S-² part | A1 − A2 (S-²) |
|---|---|---|---|---|---|---|
| C1 Implementation Cost | 0.0000025 | 0.0000000 | 0.0000025 | 0.0629685 | 0.0637627 | -0.0007942 |
| C2 Traffic Reduction | 0.0000000 | 0.0030957 | -0.0030957 | 0.0123827 | 0.0030957 | 0.0092871 |
| C3 Travel Time | 0.0000000 | 0.0000213 | -0.0000213 | 0.0000651 | 0.0000120 | 0.0000531 |
| C4 Safety | 0.0003326 | 0.0029937 | -0.0026611 | 0.0029937 | 0.0003326 | 0.0026611 |
| C5 CO₂ Emission Reduction | 0.0004637 | 0.0023475 | -0.0018838 | 0.0018548 | 0.0002608 | 0.0015940 |
| **Total** | 0.0007988 | 0.0084581 | -0.0076593 | 0.0802648 | 0.0674638 | 0.0128010 |

- A1 is closer to the ideal on C2, C3, C4, C5 (A2 is closer on C1, by a tiny amount).
- A1 is farther from the worst on C2, C3, C4, C5; A2 is farther from the worst only on C1 (by 0.0007942).
- Result: S+ 0.0283 vs 0.0920, S- 0.2833 vs 0.2597, CC 0.9093 vs 0.7385.

## 6. All five alternatives [Mathematical result]

| Rank | Alternative | S+ | S- | CC | largest part of S+² | largest part of S-² |
|---|---|---|---|---|---|---|
| 1 | A1 Smart Traffic Lights | 0.0283 | 0.2833 | 0.9093 | C5 (58.0%) | C1 (78.5%) |
| 2 | A2 Alternative Routes | 0.0920 | 0.2597 | 0.7385 | C2 (36.6%) | C1 (94.5%) |
| 3 | A5 Smart Traffic Monitoring | 0.1210 | 0.2590 | 0.6816 | C2 (84.6%) | C1 (94.8%) |
| 4 | A3 Road Expansion | 0.1435 | 0.2132 | 0.5976 | C2 (46.0%) | C1 (99.6%) |
| 5 | A4 BRT-Based Dedicated Bus Lanes Package | 0.2541 | 0.1284 | 0.3356 | C1 (98.8%) | C2 (42.3%) |

- C1's part of S-² for A1, A2 and A5 is almost the same (0.0630, 0.0638, 0.0636), because the worst cost in the matrix is A4's 1,250.00 M EGP.

## 7. Why A3 ranks above A4 although A3 has no strengths [Mathematical result]

Task 6.2 showed A3 is 4th or 5th on every criterion, yet TOPSIS ranks it 4th and A4 5th. Differences are A3 minus A4:

| Criterion | A3 S+² part | A4 S+² part | A3 − A4 (S+²) | A3 S-² part | A4 S-² part | A3 − A4 (S-²) |
|---|---|---|---|---|---|---|
| C1 Implementation Cost | 0.001586 | 0.063763 | -0.062177 | 0.045237 | 0.000000 | 0.045237 |
| C2 Traffic Reduction | 0.009481 | 0.000774 | 0.008707 | 0.000193 | 0.006965 | -0.006772 |
| C3 Travel Time | 0.000035 | 0.000016 | 0.000019 | 0.000004 | 0.000016 | -0.000012 |
| C4 Safety | 0.005322 | 0.000000 | 0.005322 | 0.000000 | 0.005322 | -0.005322 |
| C5 CO₂ Emission Reduction | 0.004173 | 0.000000 | 0.004173 | 0.000000 | 0.004173 | -0.004173 |

- On C1 alone A3 is closer to the ideal by 0.062177 and farther from the worst by 0.045237.
- On the other four criteria together A4 is better: A3's S+² is larger by 0.018221 and its S-² is smaller by 0.016279.
- The cost effect is bigger in both directions, so A3 ends with S+ 0.1435 vs 0.2541 and S- 0.2132 vs 0.1284.

## 8. Interpretations [Interpretation]

- **Why A1 won.** A1 combines the best traffic reduction and travel time (zero distance to the ideal on both, weights 0.2599 and 0.1383) with a low cost and second-best safety and CO₂ reduction. Its distance to the ideal is at most 0.0215 on any single criterion (on C5 CO₂ Emission Reduction), its S+ is the smallest of the five, and it stays far from the worst alternative's cost, so its S- is large.
- **A1's remaining gaps to the ideal** are mainly Safety (0.0182) and CO₂ reduction (0.0215), where A4 is better; its gap on Cost is only 0.0016.
- **Cost shapes the S- side for every cheap alternative.** Because the worst cost is A4's very large package cost, every cheap alternative (A1, A2, A5) gets a large S- part from C1 that is almost identical. So C1 does not separate A1 from A2 or A5; the separation comes from C2, C4 and C5 (and C3).
- **The AHP weights matter through w².** Cost, Traffic Reduction and Safety (equal weights) turn gaps into distance with the same strength, Travel Time with less, and CO₂ reduction with far less. So the same normalized gap on CO₂ reduction counts 10.0 times less than on cost, which is part of why A1's gap to A4 on CO₂ reduction costs it little.
- **A3 above A4** is mostly a cost effect: A4's package cost defines the worst cost, which makes A4 the alternative farthest from the ideal and closest to the negative ideal of all five, even though A4 is stronger on the benefit criteria.

## 9. Limits

- These are the results of the approved weights and the Base decision matrix. Whether the winner changes under other weights is tested in Task 6.6, not here.
- The data are literature-informed estimates and assumptions on a hypothetical Greater Cairo corridor, not field measurements. A4's cost is a broader BRT package whose length is disputed (35, 76 or 106 km); since this cost defines the worst value on C1, the S- side of every alternative depends on it.
- Shares describe the squared-distance decomposition. CC is a ratio of distances, so a criterion's share of S+² or S-² is a clear explanation of the distances but not a separate 'points' contribution to CC.
