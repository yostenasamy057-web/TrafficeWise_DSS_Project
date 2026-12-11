# Task 6.7 - Final Recommendation

*Scope note: Hypothetical Alexandria Traffic Management Authority. The dataset represents a Greater Cairo corridor scenario (literature-informed estimates and assumptions), not Alexandria field measurements.*

**How to read this report.** It synthesizes the approved results of Stage 5 and Tasks 6.1-6.6. It contains no new calculation: every number is read from, or counted in, an approved output file (listed in section 4). Statements marked **[Evidence]** come from those files; statements marked **[Judgment]** are our reading of the evidence.

## 1. Recommendation at a glance

**Recommended alternative: A1 Smart Traffic Lights** (TOPSIS CC = 0.9093, rank 1 of 5; margin over the runner-up A2 Alternative Routes = 0.1708).

**Why, in one sentence.** A1 is best on Traffic Reduction and Travel Time, second on Safety and CO₂ reduction, has no weakness on any criterion, and costs only 25.20 M EGP, so it is the alternative closest to the ideal solution under the approved weights.

**How robust.** A1 stayed first in 103 of 111 hypothetical weight scenarios, including all 40 moderate variations and all 6 alternative perspectives; it lost first place only in 8 extreme exploratory scenarios (all to A4).

> **Important qualification.** This is a recommendation *under the approved baseline assumptions* (the approved AHP weights and the literature-informed decision matrix). It is not a guarantee that the alternative is the best real-world solution, and it must not be read as a forecast of measured results.

## 2. Scope and basis [Evidence]

- **Setting.** A hypothetical Alexandria traffic authority. The data describe a Greater Cairo corridor scenario; they are literature-informed estimates and assumptions, **not** field measurements and **not** measured Alexandria traffic conditions.
- **Method.** AHP gives the criteria weights; TOPSIS ranks the alternatives (Stage 5). Tasks 6.1-6.6 describe, explain, compare, chart and stress-test that ranking.
- **Weights.** The weights are the project's approved AHP weights (from our approved pairwise judgments, CR = 0.0022). We do not claim that a real traffic authority assigned them.
- **Approved weights:** C1 Implementation Cost 0.2599; C2 Traffic Reduction 0.2599; C3 Travel Time 0.1383; C4 Safety 0.2599; C5 CO₂ Emission Reduction 0.0822.
- **What the ranking means.** The ranking is conditional on the approved criteria, weights, decision matrix and assumptions. The sensitivity scenarios of Task 6.6 are hypothetical what-if tests, not forecasts and not new stakeholder judgments.

## 3. Why A1 is preferred [Evidence]

### 3.1 Final ranking (Task 6.1)

| Rank | Alternative | CC | S+ | S- | Gap to the next rank |
|---|---|---|---|---|---|
| 1 | A1 Smart Traffic Lights | 0.909288 | 0.0283 | 0.2833 | 0.1708 |
| 2 | A2 Alternative Routes | 0.738509 | 0.0920 | 0.2597 | 0.0569 |
| 3 | A5 Smart Traffic Monitoring | 0.681647 | 0.1210 | 0.2590 | 0.0840 |
| 4 | A3 Road Expansion | 0.597622 | 0.1435 | 0.2132 | 0.2620 |
| 5 | A4 BRT-Based Dedicated Bus Lanes Package | 0.335645 | 0.2541 | 0.1284 | - |

CC is the closeness to the ideal solution (0 = worst, 1 = best). A1 has the smallest distance to the ideal (S+ = 0.0283) and the largest distance from the worst solution (S- = 0.2833).

### 3.2 Performance on each criterion, with rank in brackets (Task 6.2)

| Alternative | C1 Implementation Cost (Cost) | C2 Traffic Reduction (Benefit) | C3 Travel Time (Cost) | C4 Safety (Benefit) | C5 CO₂ Emission Reduction (Benefit) |
|---|---|---|---|---|---|
| A1 Smart Traffic Lights | 25.20 M EGP (3) | 12% (1) | 29.8 min (1) | 7 (2) | 8% (2) |
| A2 Alternative Routes | 17.50 M EGP (1) | 8% (3) | 32.2 min (3) | 5 (4) | 3% (4) |
| A5 Smart Traffic Monitoring | 18.69 M EGP (2) | 4% (5) | 34.0 min (5) | 7 (2) | 4% (3) |
| A3 Road Expansion | 211.87 M EGP (4) | 5% (4) | 32.9 min (4) | 4 (5) | 0% (5) |
| A4 BRT-Based Dedicated Bus Lanes Package | 1,250.00 M EGP (5) | 10% (2) | 31.9 min (2) | 8 (1) | 12% (1) |

Cost criteria: lower is better. Benefit criteria: higher is better. Ties share the better rank.

## 4. Evidence trail

| Claim in this report | Task | Source file |
|---|---|---|
| Approved weights and consistency | Stage 5 | `results/ahp_weights.csv` |
| A1 ranks first; CC, S+, S-, gaps | 6.1 | `final_ranking.csv`, `best_alternative.csv` |
| Performance values and ranks on each criterion; strengths and weaknesses | 6.2 | `criteria_performance.csv`, `strengths_weaknesses.csv`, `task_6_2_analysis.md` |
| Why the distances look as they do (cost effect, w² effect) | 6.3 | `task_6_3_explanation.md`, `distance_contributions.csv` |
| Roles of AHP and TOPSIS | 6.4 | `task_6_4_comparison.md` |
| Charts | 6.5 | `charts/chart1` to `chart6`, `task_6_5_charts.md` |
| Robustness of the ranking to the weights | 6.6 | `sensitivity/*.csv`, `task_6_6_sensitivity.md`, `charts/sens1`, `sens2` |

## 5. Strengths and weaknesses of A1 [Evidence]

- **Strengths (rank 1-2 on a criterion):** C2 Traffic Reduction (rank 1); C3 Travel Time (rank 1); C4 Safety (rank 2); C5 CO₂ Emission Reduction (rank 2).
- **Weaknesses (rank 4-5):** none.
- **Middle (rank 3):** C1 Implementation Cost: 25.20 M EGP.

### Honest trade-offs of the recommended alternative

- **A1 is not the cheapest.** Its estimated cost is 25.20 M EGP, rank 3 on cost; A2 Alternative Routes is cheapest at 17.50 M EGP (7.7 M EGP less).
- **A1 is not the best on Safety.** Its Safety score is 7 (rank 2); A4 BRT-Based Dedicated Bus Lanes Package scores 8.
- **A1 is not the best on CO₂ reduction.** Its CO₂ reduction is 8% (rank 2); A4 BRT-Based Dedicated Bus Lanes Package reaches 12%.
- **The price of those two advantages is very large.** A4 BRT-Based Dedicated Bus Lanes Package performs better than A1 on Safety and on CO₂ reduction, but its estimated cost is 1,250.00 M EGP, about 49.6 times the cost of A1. This is a broader BRT package, and the sources disagree on its length (35, 76 or 106 km), so the cost gap is an estimate.

[Judgment] A1 wins not by being best everywhere but because it is strong on the criteria that carry the largest weights (Traffic Reduction 0.2599, Safety 0.2599, Cost 0.2599) while avoiding any weakness. The CO₂ criterion, where A1 is only second, carries the smallest weight (0.0822).

## 6. Trade-offs against the other alternatives [Evidence]

Compared with A1, using the actual values and the Cost/Benefit direction of each criterion:

| Alternative | Better than A1 on | Worse than A1 on | Reading |
|---|---|---|---|
| A2 Alternative Routes | C1 Implementation Cost | C2 Traffic Reduction, C3 Travel Time, C4 Safety, C5 CO₂ Emission Reduction | Cheapest option, but behind on traffic reduction, travel time, safety and CO₂ reduction. |
| A5 Smart Traffic Monitoring | C1 Implementation Cost | C2 Traffic Reduction, C3 Travel Time, C5 CO₂ Emission Reduction (equal on C4 Safety) | Low cost, but the weakest on traffic reduction and travel time; its safety equals A1's. |
| A3 Road Expansion | none | C1 Implementation Cost, C2 Traffic Reduction, C3 Travel Time, C4 Safety, C5 CO₂ Emission Reduction | Never better than A1; no strength on any criterion in this dataset (its CO₂ value of 0% is a Low-confidence assumption). |
| A4 BRT-Based Dedicated Bus Lanes Package | C4 Safety, C5 CO₂ Emission Reduction | C1 Implementation Cost, C2 Traffic Reduction, C3 Travel Time | Best on safety and CO₂ reduction, but at an estimated cost of 1,250.00 M EGP; the high cost is why it ranks last. |

## 7. How robust is the recommendation? (Task 6.6) [Evidence]

Only the criteria weights were varied; the decision matrix was not. The 111 scenarios are hypothetical what-if tests. The three kinds of scenario are kept apart because they mean different things:

| Kind of scenario | Scenarios | Rank 1 stays A1 | Rank 1 changed | Full order changed | Smallest rank-1 margin |
|---|---|---|---|---|---|
| Moderate weight variations (Set A, and Set B within ±50% of the approved weight) | 40 | 40 | 0 | 5 | 0.1091 |
| Alternative decision-maker perspectives (Set C: equal weights and five single-criterion priorities of 0.40) | 6 | 6 | 0 | 3 | 0.0649 |
| Extreme exploratory scenarios (Set B outside ±50%) | 65 | 57 | 8 | 34 | 0.0017 |
| **All scenarios** | **111** | **103** | **8** | **42** | **0.0017** |

- **Moderate variations:** A1 stayed first in 40 of 40. This is the part that tests whether the result depends on the exact AHP judgments.
- **Alternative perspectives:** A1 stayed first in 6 of 6. These are different priorities, not small changes (in all of them at least one weight is more than ±50% away from its approved value). Under the CO₂-focused perspective the margin falls to 0.0649 (approved baseline 0.1708).
- **Extreme exploratory scenarios:** A1 stayed first in 57 of 65 and lost first place in 8, all to A4: B_C4_w0.80, B_C5_w0.50, B_C5_w0.55, B_C5_w0.60, B_C5_w0.65, B_C5_w0.70, B_C5_w0.75, B_C5_w0.80. These weights are far outside what the approved judgments support, so they are reported for completeness and are not evidence about the approved decision.
- **What it would take to displace the recommendation** (one weight moved, the others rescaled proportionally): C4 Safety would have to increase from 0.260 to about 0.799 (+207%), after which A4 ranks first; C5 CO₂ Emission Reduction would have to increase from 0.082 to about 0.456 (+455%), after which A4 ranks first. For the other criteria no change in rank 1 was found when scanning 0.00-0.80.
- **Positions 2 to 5 are less stable than rank 1.** The full order changed in 5 of 40 moderate variations, 3 of 6 perspectives and 34 of 65 extreme scenarios; the ranks of the alternatives below the first should be read as indicative, not as firm.

[Judgment] For this dataset the choice of A1 does not depend on the exact AHP weights: it survives moderate changes and the six named priorities, and was displaced only by extreme weights. This says nothing about the decision matrix, which was not tested (section 8).

## 8. Limitations and uncertainties

1. **The data are estimates.** The decision matrix uses literature-informed estimates and assumptions for a hypothetical Greater Cairo corridor, not field measurements; many effect sizes and safety scores are Low confidence.
2. **The decision matrix was not stress-tested.** Task 6.6 varied only the weights. For example, the uncertain cost of the broader BRT package and the Low-confidence 0% CO₂ value of Road Expansion were not varied, and no extra scenario was run for this report. Testing the effect of such uncertainty on the ranking is proposed as future analysis only (section 9).
3. **The weights are the project's approved AHP judgments**, not the views of a real authority; other decision-makers might weigh the criteria differently. Weights were changed one at a time (and in six named perspectives); simultaneous changes of several weights were not explored, and the proportional rescaling rule is one choice among several.
4. **Scenarios are hypothetical.** They carry no probabilities and are not forecasts. The scans cover weights from 0.00 to 0.80 only.
5. **TOPSIS is conditional and relative.** CC measures closeness to an ideal built from the five alternatives themselves, using vector normalization; one extreme value (such as the very high BRT package cost) influences every alternative's score. Adding or removing alternatives could change the ranking.
6. **No implementation figures are given.** This report does not state implementation timelines, measured benefits or guaranteed outcomes; the only costs shown are the estimated values already in the decision matrix.

## 9. Suggested next steps before any real-world implementation

These are proposals for further work. None of them was performed in this project and none of them is part of the calculations above.

1. **Replace estimates with local data** for the real corridor: measured traffic volumes, travel times, crash records, and cost quotations.
2. **Review the AHP judgments** with the real decision-makers and stakeholders, and recompute the weights if their judgments differ.
3. **Run a decision-matrix uncertainty analysis (proposed future analysis).** Examine how the ranking responds to plausible ranges of the uncertain inputs, in particular the BRT package cost and length, and the CO₂ values of Road Expansion and of the other alternatives.
4. **Check the practical fit of the recommended alternative** (technical feasibility, maintenance, integration with existing signals and data systems, institutional responsibility) before any commitment.
5. **Consider a limited pilot** with before/after monitoring, so that the real effect on congestion, travel time, safety and emissions can be measured rather than assumed.
6. **Reconsider complementary options.** The alternatives were ranked as separate options; whether a combination (for example the recommended option together with a lower-cost one) is worthwhile was not analysed here.

## 10. Oral discussion talking points

**Q1. Which alternative do you recommend, and why?**  
A1 Smart Traffic Lights. It has the highest CC (0.9093), the smallest distance to the ideal solution, the best traffic reduction and travel time, second-best safety and CO₂ reduction, and no weakness. It is the best compromise under the approved weights.

**Q2. Is A1 the best on everything?**  
No. It is not the cheapest (A2 is cheaper) and not the best on Safety or CO₂ reduction (A4 is better on both). We say so openly: the recommendation is a compromise, not a perfect score.

**Q3. Why is A4 not chosen if it is best on Safety and CO₂?**  
Its estimated cost is about 49.6 times higher and the cost criterion carries a large weight (0.2599). The cost also defines the worst value on that criterion, which pushes A4 far from the ideal solution.

**Q4. How sure are you about the result?**  
On these inputs, A1 stayed first in 103 of 111 hypothetical weight scenarios and in every moderate variation and named perspective. It lost first place only when one weight was pushed to an extreme (Safety near 0.80 or CO₂ near 0.46). That is robustness to the weights only, under these assumptions.

**Q5. Are these real Alexandria measurements?**  
No. The scenario is hypothetical and the values are literature-informed estimates and assumptions for a Greater Cairo corridor. The recommendation is conditional on them.

**Q6. Did a real traffic authority choose the weights?**  
No. The weights come from the project's approved AHP pairwise judgments. We do not claim they represent a real authority.

**Q7. What would you do next?**  
Collect local data, review the judgments with real decision-makers, test the uncertainty of the decision matrix (not done here), and pilot before full implementation.
