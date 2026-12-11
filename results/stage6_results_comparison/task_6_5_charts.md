# Task 6.5 - Graphs and Charts

*Scope note: Hypothetical Alexandria Traffic Management Authority. The dataset represents a Greater Cairo corridor scenario (literature-informed estimates and assumptions), not Alexandria field measurements.*

All charts are drawn directly from the approved result files (Stage 5 and Tasks 6.1-6.3). No number was typed in, recalculated differently or estimated for the charts; the plotted values are saved in `charts/chart_data.csv`. **Numerical observations** are read from the data; **Interpretations** are labelled.

## Chart 1 - AHP criteria weights (`charts/chart1_criteria_weights.png`)

![Chart 1](charts/chart1_criteria_weights.png)

- Source: `results/ahp_weights.csv` (and CR from `ahp_consistency.csv`).
- **Numerical:** C1 Cost, C2 Traffic Reduction and C4 Safety each have weight 0.2599 (25.99%), together 77.96%. C3 Travel Time has 0.1383 (13.83%) and C5 CO₂ Reduction 0.0822 (8.22%).
- **Interpretation:** the project's approved AHP weights give equal and highest importance to cost, congestion relief and safety; CO₂ reduction counts least.

## Chart 2 - TOPSIS closeness coefficients (`charts/chart2_closeness_coefficients.png`)

![Chart 2](charts/chart2_closeness_coefficients.png)

- Source: `results/topsis_ranking.csv`.
- **Numerical:** highest CC is A1 (0.9093); lowest is A4 (0.3356). CC lies between 0 (worst) and 1 (best).
- Bars are in alternative-ID order so the chart can be compared directly with the Stage 5 table.

## Chart 3 - Final ranking (`charts/chart3_final_ranking.png`)

![Chart 3](charts/chart3_final_ranking.png)

- Source: `results/stage6_results_comparison/final_ranking.csv` (Task 6.1).
- **Numerical:** ranking A1 > A2 > A5 > A3 > A4. A1 leads A2 by 0.1708; the gap between ranks 2 and 3 is 0.0569.
- **Interpretation:** the first place is clear on these inputs, while ranks 2 and 3 are closer together. Whether this holds under other weights is tested in Task 6.6.

## Chart 4 - Distances to the ideal solutions (`charts/chart4_distances_to_ideals.png`)

![Chart 4](charts/chart4_distances_to_ideals.png)

- Source: `results/topsis_ranking.csv` (consistent with `distance_totals.csv`).
- **Numerical:** A1 has the smallest S⁺ (0.0283) and the largest S⁻ (0.2833); A4 has the largest S⁺ (0.2541) and the smallest S⁻ (0.1284).
- Reading rule: a good alternative has a short orange bar (near the best) and a long grey bar (far from the worst).

## Chart 5 - Which criteria create the distances (`charts/chart5_distance_contributions.png`)

![Chart 5](charts/chart5_distance_contributions.png)

- Source: `results/stage6_results_comparison/distance_contributions.csv` (Task 6.3). Segments are squared differences, which add up to S⁺² and S⁻² (S is the square root of that sum).
- **Numerical:** C1 Cost is 98.8% of A4's S⁺² and 78.5% of A1's S⁻².
- **Interpretation:** cost drives the position of A4, and A4's package cost defines the worst cost on which the S⁻ side of the cheap alternatives is measured. A4's cost is a broader BRT package whose length is disputed (35, 76 or 106 km), so this effect rests on an estimate.

## Chart 6 - Rank on each criterion (`charts/chart6_rank_heatmap.png`)

![Chart 6](charts/chart6_rank_heatmap.png)

- Source: `results/stage6_results_comparison/performance_ranks_matrix.csv` (Task 6.2) with the actual values from the Stage 5 decision matrix. Cost criteria: lower is better; Benefit criteria: higher is better.
- **Numerical:** number of criteria on which each alternative is ranked 1: A1 = 2, A2 = 1, A3 = 0, A4 = 2, A5 = 0. No alternative is first on all five criteria.

## Limits

- The data are literature-informed estimates and assumptions on a hypothetical Greater Cairo corridor, not field measurements; each chart repeats this in its caption.
- Charts display the approved results; they do not add new analysis. Sensitivity to the weights is Task 6.6.
