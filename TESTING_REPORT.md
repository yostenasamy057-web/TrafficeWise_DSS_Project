# TrafficWise DSS – Testing Report

Environment: Python 3.12, Streamlit 1.68, Plotly 7.2, headless Chromium (Playwright). Date: 2026-12-11.

## 1. Baseline vs existing project results
| Check | Result |
|---|---|
| AHP weights vs `results/ahp_weights.csv` | max difference 8.3e-17 |
| CR vs `results/ahp_consistency.csv` | 0.0022264, difference ~1e-16, consistent |
| TOPSIS Ci vs `results/topsis_ranking.csv` | max difference 5.6e-17 |
| Ranking | identical: A (0.9093) > B (0.7385) > E (0.6816) > C (0.5976) > D (0.3356) |
| Unit round-trip (display ↔ native) | exact (baseline values not altered) |
| Original `main.py` (run in a temp copy) | 28/28 internal checks pass, 0 Excel mismatches |

No differences exist, so none need explaining. Existing AHP/TOPSIS code was **not modified**; no logic bug was found. One hazard (division by zero when a criterion column is all zeros) is prevented by input validation in the app. Alternatives use the final Problem Definition names in the UI; the dataset labels differ (mapping shown in section A); data unchanged.

## 2. Automated tests – 38 passed (`python -m pytest tests -v`)
```
  tests/test_app_ui.py::test_app_runs_without_errors_and_has_four_sections PASSED
  tests/test_app_ui.py::test_baseline_ui_shows_baseline_ranking_and_verification PASSED
  tests/test_app_ui.py::test_changing_pairwise_comparison_updates_results PASSED
  tests/test_app_ui.py::test_inconsistent_matrix_shows_warning PASSED
  tests/test_app_ui.py::test_restore_baseline_button PASSED
  tests/test_app_ui.py::test_quick_ratings_generate_matrix PASSED
  tests/test_app_ui.py::test_default_ratings_reproduce_baseline_in_ui PASSED
  tests/test_app_ui.py::test_section_a_matches_problem_definition_pdf PASSED
  tests/test_app_ui.py::test_section_a_lists_five_alternatives_five_criteria_and_flags_differences PASSED
  tests/test_dss.py::test_baseline_reproduces_stage5_results PASSED
  tests/test_dss.py::test_baseline_known_values PASSED
  tests/test_dss.py::test_unit_roundtrip_keeps_baseline_exact PASSED
  tests/test_dss.py::test_ahp_consistent_matrix_has_zero_cr PASSED
  tests/test_dss.py::test_ahp_inconsistent_matrix_flagged PASSED
  tests/test_dss.py::test_pairwise_validation PASSED
  tests/test_dss.py::test_ratings_default_reproduce_baseline_matrix PASSED
  tests/test_dss.py::test_topsis_properties PASSED
  tests/test_dss.py::test_changing_weight_changes_results PASSED
  tests/test_dss.py::test_cost_dominance_keeps_A_first_documented_behaviour PASSED
  tests/test_dss.py::test_changing_performance_changes_ranking PASSED
  tests/test_dss.py::test_changed_inputs_detection PASSED
  tests/test_dss.py::test_recommendation_is_computed_not_hardcoded PASSED
  tests/test_dss.py::test_tie_handling PASSED
  tests/test_dss.py::test_invalid_values_rejected[0-0-0] PASSED
  tests/test_dss.py::test_invalid_values_rejected[0-0--5] PASSED
  tests/test_dss.py::test_invalid_values_rejected[0-1-101] PASSED
  tests/test_dss.py::test_invalid_values_rejected[0-1--1] PASSED
  tests/test_dss.py::test_invalid_values_rejected[0-2-0] PASSED
  tests/test_dss.py::test_invalid_values_rejected[0-2-36] PASSED
  tests/test_dss.py::test_invalid_values_rejected[0-3-0.5] PASSED
  tests/test_dss.py::test_invalid_values_rejected[0-3-11] PASSED
  tests/test_dss.py::test_invalid_values_rejected[0-4-150] PASSED
  tests/test_dss.py::test_invalid_values_rejected[0-4--50] PASSED
  tests/test_dss.py::test_invalid_values_rejected[1-0-nan] PASSED
  tests/test_dss.py::test_invalid_values_rejected[1-1-None] PASSED
  tests/test_dss.py::test_all_zero_column_rejected PASSED
  tests/test_dss.py::test_identical_alternatives_rejected PASSED
  tests/test_dss.py::test_valid_edge_values_accepted PASSED
```

## 3. Browser end-to-end test (real Chromium, `tests/e2e_browser.py`)
| # | Scenario | Result |
|---|---|---|
| 1 | Open app, baseline recommendation | A – Traffic Signal Retiming |
| 2 | Edit alternative D in the grid (cost 10, traffic 30, time 20, safety 10, CO₂ 30) | Recommendation changed to **D – Dedicated Bus Lanes**; "Inputs modified" flag shown |
| 3 | Set A's cost to 0 (invalid) | Error shown in section B; sections C and D display "inputs invalid" and do not compute |
| 4 | Click Restore baseline | Grid back to original values; recommendation A; "reproduces Stage 5" verification shown |
| 5 | Browser console errors / server exceptions | none |

## 4. Requirement checklist (task section 6)
1. App runs – yes. 2. All four sections – yes. 3. AHP + CR validation – yes (consistent matrix CR≈0; contradictory matrix CR≥0.10 flagged). 4. TOPSIS + ranking – yes (properties tested: unit-norm columns, ideal solutions per Cost/Benefit, Ci = S⁻/(S⁺+S⁻)). 5. Weight change recalculates – yes (CO₂ made dominant: weight 8.2% → 68.3%, CR 0.013, winner A→D). 6. Performance change updates ranking – yes (scenario 2). 7. Invalid inputs – yes (12 invalid cases, all-zero column, identical alternatives, bad pairwise matrices). 8. Restore baseline – yes. 9. Charts/tables/recommendation render – checked in screenshots (`screenshots/`). 10. No Python errors – yes.

## 5. Findings during testing
* A column `step` setting made the grid *display* costs truncated (211.87 shown as 211.80). Fixed by removing `step`; underlying data was never affected.
* Even ~69 % weight on cost keeps A first (TOPSIS vector normalisation is dominated by D's EGP 1.25 bn). This is real behaviour and agrees with the Stage 6 sensitivity analysis.
* Streamlit's grid applies an edit only when it loses focus (reproduced with a bare `st.data_editor`). A hint is shown under the table.

## 6. Remaining issues / limitations
* Section A follows the final Problem Definition PDF. Two PDF-vs-dataset differences are shown in the app and left unchanged: Alternative B (PDF: new bypass roads, high budget; dataset: sign-based diversion, cheapest) and Criterion 5 (PDF: net environmental score incl. idle fuel and noise; dataset: CO\u2082 reduction %).\n* The PDF's objective 4 mentions inspecting 'sensitivity across methods'. The app recalculates AHP/TOPSIS live, but shows only the pre-computed Stage 6 sensitivity for the baseline; it has no live multi-method sensitivity tool.
* Grid edits were verified in headless Chromium only; mobile was checked by screenshot, not by touch interaction.
* Stage 6 sensitivity results shown in D are pre-computed for the baseline and are not recalculated after edits.
* The AHP random index is fixed for n = 5 (RI = 1.12); the number of criteria cannot be changed.
* Cost, A and B effects, and all safety scores are the project's assumptions/estimates, not field data.
