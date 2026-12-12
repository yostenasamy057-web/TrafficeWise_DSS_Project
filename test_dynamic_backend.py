"""Regression and dynamic-input tests for the TrafficWise backend API."""
import numpy as np
import pandas as pd
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config as cfg
from dynamic_backend import run_dss, _default_inputs


def test_baseline_reproduces_approved_results():
    result = run_dss(run_sensitivity=False)
    w = result["stage5"]["weights"]["Weight"].to_numpy()
    expected_w = np.array([0.25985507, 0.25985507, 0.13826087, 0.25985507, 0.08217391])
    assert np.allclose(w, expected_w, atol=1e-7, rtol=0)
    order = result["stage5"]["ranking"].index.tolist()
    assert order == ["A1", "A2", "A5", "A3", "A4"]
    assert abs(float(result["stage5"]["ranking"].loc["A1", "CC"]) - 0.9092884025) < 1e-8
    assert result["stage5"]["ahp"]["CR"] < cfg.CR_THRESHOLD


def test_decision_matrix_changes_recalculate_topsis_and_stage6():
    base = _default_inputs()
    original = run_dss(base.decision_matrix, base.pairwise_matrix, run_sensitivity=False)
    edited = base.decision_matrix.copy()
    # Make road expansion materially more effective at traffic reduction.
    edited.loc["A3", "C2"] = 0.50
    changed = run_dss(edited, base.pairwise_matrix, run_sensitivity=False)
    assert not np.allclose(original["stage5"]["topsis"]["CC"], changed["stage5"]["topsis"]["CC"])
    assert not original["stage6"]["task_6_2"]["criteria_performance"].equals(
        changed["stage6"]["task_6_2"]["criteria_performance"])
    assert changed["stage6"]["task_6_7"]["recommendation"]["recommended_alternative_id"] == \
           changed["stage5"]["ranking"].index[0]


def test_pairwise_matrix_changes_recalculate_weights_and_ranking():
    base = _default_inputs()
    original = run_dss(base.decision_matrix, base.pairwise_matrix, run_sensitivity=False)
    edited = base.pairwise_matrix.copy()
    edited.loc["C1", "C2"] = 5.0
    edited.loc["C2", "C1"] = 1.0 / 5.0
    changed = run_dss(base.decision_matrix, edited, run_sensitivity=False)
    assert not np.allclose(original["stage5"]["ahp"]["weights"], changed["stage5"]["ahp"]["weights"])
    assert not np.allclose(original["stage5"]["topsis"]["CC"], changed["stage5"]["topsis"]["CC"])


def test_invalid_pairwise_matrix_is_rejected():
    base = _default_inputs()
    invalid = base.pairwise_matrix.copy()
    invalid.loc["C1", "C2"] = 4.0
    invalid.loc["C2", "C1"] = 1.0
    try:
        run_dss(base.decision_matrix, invalid, run_sensitivity=False)
    except ValueError as exc:
        assert "reciprocal" in str(exc).lower()
    else:
        raise AssertionError("A non-reciprocal pairwise matrix should be rejected.")


def test_pairwise_values_outside_saaty_scale_are_rejected():
    base = _default_inputs()
    invalid = base.pairwise_matrix.copy()
    invalid.loc["C1", "C2"] = 10.0
    invalid.loc["C2", "C1"] = 0.1
    try:
        run_dss(base.decision_matrix, invalid, run_sensitivity=False)
    except ValueError as exc:
        assert "saaty range" in str(exc).lower()
    else:
        raise AssertionError("Out-of-range reciprocal AHP judgments should be rejected.")


def test_invalid_decision_matrix_values_are_rejected():
    base = _default_inputs()
    invalid_cases = []
    negative = base.decision_matrix.copy()
    negative.loc["A1", "C1"] = -1
    invalid_cases.append(negative)
    missing = base.decision_matrix.copy()
    missing.loc["A1", "C1"] = np.nan
    invalid_cases.append(missing)
    constant = base.decision_matrix.copy()
    constant["C1"] = 1.0
    invalid_cases.append(constant)
    zero_column = base.decision_matrix.copy()
    zero_column["C1"] = 0.0
    invalid_cases.append(zero_column)
    for invalid in invalid_cases:
        try:
            run_dss(invalid, base.pairwise_matrix, run_sensitivity=False)
        except ValueError:
            continue
        raise AssertionError("Invalid decision matrix input should be rejected.")


def test_saaty_boundary_is_accepted_but_inconsistent_cr_is_flagged():
    base = _default_inputs()
    boundary = base.pairwise_matrix.copy()
    boundary.loc["C1", "C2"] = 9.0
    boundary.loc["C2", "C1"] = 1.0 / 9.0
    result = run_dss(base.decision_matrix, boundary, run_sensitivity=False)
    assert result["stage5"]["ahp"]["CR"] >= cfg.CR_THRESHOLD
    assert result["stage5"]["ahp"]["acceptable"] is False


def test_stage6_trace_and_pairs_follow_current_winner():
    base = _default_inputs()
    edited = base.decision_matrix.copy()
    edited.loc["A4", "C1"] = 20_000_000          # makes A4 the new rank-1
    r = run_dss(edited, base.pairwise_matrix, run_sensitivity=False)
    winner = r["stage5"]["ranking"].index[0]
    assert winner == "A4"
    trace = r["stage6"]["task_6_4"]["ahp_vs_topsis_trace"]
    assert f"{winner}_weighted_v" in trace.columns and "A1_weighted_v" not in trace.columns
    assert r["stage6"]["task_6_3"]["pair_winner_vs_runner_up"]["Pair"].iloc[0].startswith(winner)


def test_dominant_alternative_has_no_nan_shares():
    base = _default_inputs()
    X = base.decision_matrix.copy()
    X.loc["A1"] = [X["C1"].min(), X["C2"].max(), X["C3"].min(), X["C4"].max(), X["C5"].max()]
    r = run_dss(X, base.pairwise_matrix, run_sensitivity=False)
    assert not r["stage6"]["task_6_3"]["distance_contributions"].isna().any().any()


if __name__ == "__main__":
    tests = [test_baseline_reproduces_approved_results,
             test_decision_matrix_changes_recalculate_topsis_and_stage6,
             test_pairwise_matrix_changes_recalculate_weights_and_ranking,
             test_invalid_pairwise_matrix_is_rejected,
             test_pairwise_values_outside_saaty_scale_are_rejected,
             test_invalid_decision_matrix_values_are_rejected,
             test_saaty_boundary_is_accepted_but_inconsistent_cr_is_flagged,
             test_stage6_trace_and_pairs_follow_current_winner,
             test_dominant_alternative_has_no_nan_shares]
    for test in tests:
        test()
        print(f"[PASS] {test.__name__}")
    print(f"{len(tests)}/{len(tests)} dynamic backend tests passed.")
