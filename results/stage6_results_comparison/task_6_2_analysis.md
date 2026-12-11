# Task 6.2 - Analysis of Alternatives Across the Five Criteria

*Scope note: Hypothetical Alexandria Traffic Management Authority. The dataset represents a Greater Cairo corridor scenario (literature-informed estimates and assumptions), not Alexandria field measurements.*

How to read this report: **Numerical findings** are read or calculated directly from the Stage 5 decision matrix. **Interpretations** are our explanations of those numbers and are labelled as such.

## 1. Method

- Input: the approved Stage 5 decision matrix (original units, Base values).
- Direction: Cost criteria (C1, C3) - lower is better. Benefit criteria (C2, C4, C5) - higher is better.
- For each criterion the alternatives are ranked 1 (best) to 5 (worst). Ties share the better rank (competition ranking).
- Rule: rank 1-2 = **Strength**, rank 3 = Middle, rank 4-5 = **Weakness**. This fixed rule is applied to every alternative so the labels come from the data, not from opinion.
- Weights are NOT used in this task; it describes raw performance only (weights are used in Task 6.3).

## 2. Numerical findings - performance table (rank in brackets)

| Alternative | C1 Implementation Cost (EGP, Cost) | C2 Traffic Reduction (%, Benefit) | C3 Travel Time (minutes, Cost) | C4 Safety (score 1-10, Benefit) | C5 CO₂ Emission Reduction (%, Benefit) |
|---|---|---|---|---|---|
| A1 Smart Traffic Lights | 25.20 M EGP (3) | 12% (1) | 29.8 min (1) | 7 (2) | 8% (2) |
| A2 Alternative Routes | 17.50 M EGP (1) | 8% (3) | 32.2 min (3) | 5 (4) | 3% (4) |
| A3 Road Expansion | 211.87 M EGP (4) | 5% (4) | 32.9 min (4) | 4 (5) | 0% (5) |
| A4 BRT-Based Dedicated Bus Lanes Package | 1,250.00 M EGP (5) | 10% (2) | 31.9 min (2) | 8 (1) | 12% (1) |
| A5 Smart Traffic Monitoring | 18.69 M EGP (2) | 4% (5) | 34.0 min (5) | 7 (2) | 4% (3) |

### 2.1 Ranking on each criterion (best to worst)

- **C1 Implementation Cost** (lower is better): A2 (17.50 M EGP)  >  A5 (18.69 M EGP)  >  A1 (25.20 M EGP)  >  A3 (211.87 M EGP)  >  A4 (1,250.00 M EGP)
- **C2 Traffic Reduction** (higher is better): A1 (12%)  >  A4 (10%)  >  A2 (8%)  >  A3 (5%)  >  A5 (4%)
- **C3 Travel Time** (lower is better): A1 (29.8 min)  >  A4 (31.9 min)  >  A2 (32.2 min)  >  A3 (32.9 min)  >  A5 (34.0 min)
- **C4 Safety** (higher is better): A4 (8)  >  A1 (7)  >  A5 (7)  >  A2 (5)  >  A3 (4)
- **C5 CO₂ Emission Reduction** (higher is better): A4 (12%)  >  A1 (8%)  >  A5 (4%)  >  A2 (3%)  >  A3 (0%)
- Tie on C4: A1, A5 share rank 2.

### 2.2 Size of the differences

- C1 Cost: A4 costs 71.4 times A2 (the cheapest) and 5.9 times A3; A3 costs 8.4 times A1; A1 costs 44% more than A2 (7.70 M EGP more).
- C3 Travel Time: the whole range is 29.8 to 34.0 min, a spread of 4.2 min (the 35-min baseline is the reference).
- C2 Traffic Reduction: range 4% to 12%; C4 Safety: range 4 to 8; C5 CO₂ reduction: range 0% to 12%.

- Criteria that order the five alternatives identically: C2 and C3.

## 3. Numerical findings - strengths and weaknesses by the rule

| Alt | Strengths (rank 1-2) | Weaknesses (rank 4-5) | Best on | Worst on |
|---|---|---|---|---|
| A1 Smart Traffic Lights | C2 Traffic Reduction (rank 1); C3 Travel Time (rank 1); C4 Safety (rank 2); C5 CO2 Emission Reduction (rank 2) | none | C2, C3 | none |
| A2 Alternative Routes | C1 Implementation Cost (rank 1) | C4 Safety (rank 4); C5 CO2 Emission Reduction (rank 4) | C1 | none |
| A3 Road Expansion | none | C1 Implementation Cost (rank 4); C2 Traffic Reduction (rank 4); C3 Travel Time (rank 4); C4 Safety (rank 5); C5 CO2 Emission Reduction (rank 5) | none | C4, C5 |
| A4 BRT-Based Dedicated Bus Lanes Package | C2 Traffic Reduction (rank 2); C3 Travel Time (rank 2); C4 Safety (rank 1); C5 CO2 Emission Reduction (rank 1) | C1 Implementation Cost (rank 5) | C4, C5 | C1 |
| A5 Smart Traffic Monitoring | C1 Implementation Cost (rank 2); C4 Safety (rank 2) | C2 Traffic Reduction (rank 5); C3 Travel Time (rank 5) | none | C2, C3 |

- No alternative is best on all five criteria. Best-on counts: A1: 2, A2: 1, A3: 0, A4: 2, A5: 0.

## 4. Interpretations (our explanation of the numbers)

- **A1 Smart Traffic Lights - broad, balanced profile.** It has a strength on four criteria and no weakness, and it is best on C2 and C3. Its only non-strength is cost (rank 3), and that cost is 7.7 M EGP above the cheapest option, small next to A3 and A4.
- **A2 Alternative Routes - the low-budget option.** Cheapest, but middle-to-low on effectiveness, with weaknesses on safety and CO₂ reduction. It suits a very small budget more than a performance goal.
- **A3 Road Expansion - no strengths in this dataset.** It ranks 4th or 5th on every criterion. Its CO₂ value of 0% is a Base assumption recorded as Low confidence in the Dataset workbook, so this weakness is uncertain.
- **A4 BRT-Based Dedicated Bus Lanes Package - strong benefits, extreme cost.** Best on safety and CO₂ reduction and second on traffic reduction and travel time, but by far the most expensive. This cost is the broader BRT package (stations and electric buses), and the sources disagree on its length (35, 76 or 106 km), so the cost gap is an estimate.
- **A5 Smart Traffic Monitoring - cheap and safety-friendly but weak on congestion.** Second cheapest and tied second on safety, yet last on traffic reduction and travel time. This fits its defined scope (data collection and incident detection, without signal control), but that link is our reasoning, not a measured result.
- **C2 and C3 move together.** They order the alternatives identically, so the two criteria carry overlapping information. This was one reason AHP gave Travel Time a lower weight than Traffic Reduction.
- **Raw performance is not the final ranking.** For example A3 has no strengths yet ranks above A4 in TOPSIS. Why is explained in Task 6.3 (weights and distances).

## 5. Limits

- Values are literature-informed estimates and assumptions on a hypothetical Greater Cairo corridor, not field measurements; many effect sizes and safety scores are Low confidence.
- Rank-based labels show relative position only. A rank-2 value may be much worse than rank 1 (see section 2.2 for size of differences).
