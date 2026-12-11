"""Automated tests for the TrafficWise DSS. Run from the project root:  python -m pytest tests -v"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config as cfg          # noqa: E402
import dss_core as core        # noqa: E402
from ahp import run_ahp        # noqa: E402


# ------------------------------------------------------------------ baseline / existing results
def test_baseline_reproduces_stage5_results():
    chk = core.reproduces_stage5()
    assert chk["ok"], chk

def test_baseline_known_values():
    b = core.baseline_result()
    assert b["best"] == "A" and list(b["ranking"].index) == ["A", "B", "E", "C", "D"]
    assert b["ahp"]["CR"] == pytest.approx(0.0022264, abs=1e-6) and b["ahp"]["acceptable"]
    assert b["weights"].sum() == pytest.approx(1.0)
    assert b["weights"].round(4).tolist() == [0.2599, 0.2599, 0.1383, 0.2599, 0.0822]

def test_unit_roundtrip_keeps_baseline_exact():
    X = core.baseline_performance()
    assert (core.to_native(core.to_display(X)) == X).all().all()
    assert core.validate_performance(core.to_display(X)) == []


# ------------------------------------------------------------------ AHP
def test_ahp_consistent_matrix_has_zero_cr():
    w = np.array([5, 3, 1, 1, 2.0]); A = np.outer(w, 1 / w)
    r = run_ahp(A)
    assert r["CR"] == pytest.approx(0, abs=1e-9) and r["acceptable"]
    assert r["weights"] == pytest.approx(w / w.sum())

def test_ahp_inconsistent_matrix_flagged():
    up = core.upper_from_matrix(core.baseline_matrix())
    up[(0, 1)], up[(1, 2)], up[(0, 2)] = 9.0, 9.0, 1 / 9      # circular, contradictory judgments
    r = core.run_pipeline(core.matrix_from_upper(up), core.baseline_performance())["ahp"]
    assert r["CR"] >= 0.10 and not r["acceptable"]

def test_pairwise_validation():
    assert core.validate_pairwise(core.baseline_matrix()) == []
    bad = core.baseline_matrix(); bad[0, 1] = 12
    assert core.validate_pairwise(bad)                        # not reciprocal / out of range
    bad2 = core.baseline_matrix(); bad2[2, 2] = 2
    assert core.validate_pairwise(bad2)
    nan = core.baseline_matrix(); nan[0, 1] = np.nan
    assert core.validate_pairwise(nan)

def test_ratings_default_reproduce_baseline_matrix():
    A = core.matrix_from_upper(core.ratings_to_upper([6, 6, 3, 6, 2]))
    assert np.allclose(A, core.baseline_matrix())


# ------------------------------------------------------------------ TOPSIS / integration
def test_topsis_properties():
    b = core.baseline_result(); t = b["topsis"]
    assert ((t["CC"] >= 0) & (t["CC"] <= 1)).all()
    assert np.allclose(t["CC"], t["S_minus"] / (t["S_plus"] + t["S_minus"]))
    assert np.allclose(np.sqrt((t["R"] ** 2).sum(axis=0)), 1)             # unit vector columns
    # ideal solutions respect Cost/Benefit direction
    V = t["V"]
    for j, ty in enumerate(core.TYPES):
        assert t["A_plus"][j] == (V[:, j].min() if ty == "Cost" else V[:, j].max())
        assert t["A_minus"][j] == (V[:, j].max() if ty == "Cost" else V[:, j].min())

def test_changing_weight_changes_results():
    """Making Environmental Impact (CO2) dominant must raise its weight and flip the winner A -> D."""
    up = core.upper_from_matrix(core.baseline_matrix())
    for i in range(4): up[(i, 4)] = 1 / 9
    r = core.run_pipeline(core.matrix_from_upper(up), core.baseline_performance())
    b = core.baseline_result()
    assert r["weights"]["C5"] > b["weights"]["C5"] + 0.3
    assert not np.allclose(r["cc"], b["cc"])
    assert r["best"] == "D" and b["best"] == "A"

def test_cost_dominance_keeps_A_first_documented_behaviour():
    """Even with ~69% weight on cost, A stays first (TOPSIS vector norm is dominated by D's EGP 1.25bn)."""
    up = {p: 1.0 for p in core.PAIRS}
    for j in (1, 2, 3, 4): up[(0, j)] = 9.0
    r = core.run_pipeline(core.matrix_from_upper(up), core.baseline_performance())
    assert r["weights"]["C1"] > 0.65 and r["best"] == "A"

def test_changing_performance_changes_ranking():
    X = core.baseline_performance()
    X.loc["D", ["C1", "C2", "C3", "C4", "C5"]] = [10e6, 0.30, 20.0, 10, 0.30]   # make D superb
    r = core.run_pipeline(core.baseline_matrix(), X)
    assert r["best"] == "D" and r["best"] != core.baseline_result()["best"]

def test_changed_inputs_detection():
    X = core.baseline_performance(); A = core.baseline_matrix()
    assert not core.changed_inputs(A, X)["modified"]
    X.loc["B", "C4"] = 9
    ch = core.changed_inputs(A, X)
    assert ch["modified"] and len(ch["cells"]) == 1

def test_recommendation_is_computed_not_hardcoded():
    X = core.baseline_performance()
    X.loc["D", ["C1", "C2", "C3", "C4", "C5"]] = [10e6, 0.30, 20.0, 10, 0.30]
    r = core.run_pipeline(core.baseline_matrix(), X)
    rec = core.build_recommendation(r)
    assert rec["best"] == "D" and "Dedicated Bus Lanes" in rec["summary"] and rec["vs_baseline"]

def test_tie_handling():
    X = core.baseline_performance(); X.loc["E"] = X.loc["B"]
    r = core.run_pipeline(core.baseline_matrix(), X)
    assert r["ties"] and r["rank"]["B"] == r["rank"]["E"]


# ------------------------------------------------------------------ input validation
def _disp():
    return core.to_display(core.baseline_performance())

@pytest.mark.parametrize("r,c,val", [
    (0, 0, 0), (0, 0, -5), (0, 1, 101), (0, 1, -1), (0, 2, 0), (0, 2, 36),
    (0, 3, 0.5), (0, 3, 11), (0, 4, 150), (0, 4, -50), (1, 0, np.nan), (1, 1, None)])
def test_invalid_values_rejected(r, c, val):
    D = _disp(); D.iloc[r, c] = val
    assert core.validate_performance(D)

def test_all_zero_column_rejected():
    D = _disp(); D.iloc[:, 4] = 0.0
    assert any("normalisation" in e for e in core.validate_performance(D))

def test_identical_alternatives_rejected():
    D = _disp()
    for i in range(1, 5): D.iloc[i] = D.iloc[0]
    assert core.validate_performance(D)

def test_valid_edge_values_accepted():
    D = _disp(); D.iloc[0, 3] = 10; D.iloc[1, 4] = -20; D.iloc[2, 1] = 100; D.iloc[3, 2] = 35
    assert core.validate_performance(D) == []
