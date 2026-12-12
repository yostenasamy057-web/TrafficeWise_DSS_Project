"""Dynamic, UI-independent backend API for TrafficWise.

The existing Stage 5/6 scripts remain the approved baseline batch pipeline.
This module adds an in-memory calculation path: callers pass edited input data,
and every dependent Stage 5 and Stage 6 result is recalculated from those inputs.
No UI framework is imported here.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import numpy as np
import pandas as pd

import config as cfg
from ahp import run_ahp
from topsis import run_topsis
import stage6_analysis as s6a
import stage6_sensitivity as s6s


@dataclass
class DSSInput:
    decision_matrix: pd.DataFrame
    pairwise_matrix: pd.DataFrame
    alternative_names: dict[str, str]


def _default_inputs() -> DSSInput:
    """Load the approved, full-precision baseline inputs (never load result CSVs)."""
    from data_loader import load_decision_matrix, load_judgments
    X, names, _ = load_decision_matrix()
    A, _ = load_judgments()
    return DSSInput(
        decision_matrix=X,
        pairwise_matrix=pd.DataFrame(A, index=cfg.CRITERIA_IDS, columns=cfg.CRITERIA_IDS),
        alternative_names=dict(zip(X.index, names)),
    )


def _as_matrix(value: Any, ids: list[str], label: str) -> pd.DataFrame:
    if isinstance(value, pd.DataFrame):
        df = value.copy()
        if set(ids).issubset(df.index) and set(ids).issubset(df.columns):
            df = df.loc[ids, ids]
        elif df.shape == (len(ids), len(ids)):
            df.index, df.columns = ids, ids
        else:
            raise ValueError(f"{label} must have row and column labels {ids}, or shape {len(ids)}x{len(ids)}.")
    else:
        arr = np.asarray(value, dtype=float)
        if arr.shape != (len(ids), len(ids)):
            raise ValueError(f"{label} must have shape {len(ids)}x{len(ids)}; received {arr.shape}.")
        df = pd.DataFrame(arr, index=ids, columns=ids)
    try:
        df = df.astype(float)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must contain numeric values only.") from exc
    if not np.isfinite(df.to_numpy()).all():
        raise ValueError(f"{label} cannot contain blank, NaN, or infinite values.")
    return df


def _validate_inputs(X: pd.DataFrame, A: pd.DataFrame) -> None:
    alt_ids, crit_ids = list(X.index), cfg.CRITERIA_IDS
    if len(alt_ids) < 2 or len(set(alt_ids)) != len(alt_ids):
        raise ValueError("Decision Matrix must contain at least two alternatives with unique IDs.")
    if list(X.columns) != crit_ids:
        raise ValueError(f"Decision Matrix columns must be ordered as {crit_ids}.")
    if not np.isfinite(X.to_numpy()).all():
        raise ValueError("Decision Matrix must contain numeric finite values only.")
    if (X.to_numpy() < 0).any():
        raise ValueError("Decision Matrix values cannot be negative.")
    if (X.to_numpy().sum(axis=0) == 0).any():
        raise ValueError("Each criterion must contain at least one non-zero value for TOPSIS normalization.")
    if any(np.isclose(X[c].max(), X[c].min()) for c in crit_ids):
        raise ValueError("Each criterion must distinguish alternatives; all values in a criterion cannot be identical.")
    av = A.to_numpy(float)
    if (av <= 0).any():
        raise ValueError("AHP pairwise values must all be greater than zero.")
    # Keep dynamic input validation consistent with the approved Stage 5
    # validation and Saaty's 1-9 comparison scale (including reciprocals).
    if ((av < (1.0 / 9.0) - 1e-12) | (av > 9.0 + 1e-12)).any():
        raise ValueError("AHP pairwise values must be within the Saaty range [1/9, 9].")
    if not np.allclose(np.diag(av), 1.0, atol=1e-10, rtol=0):
        raise ValueError("AHP pairwise matrix diagonal values must all equal 1.")
    if not np.allclose(av * av.T, 1.0, atol=1e-9, rtol=0):
        raise ValueError("AHP pairwise matrix must be reciprocal: a[j,i] = 1 / a[i,j].")


def _ranking_frame(t: dict, X: pd.DataFrame, names: dict[str, str]) -> pd.DataFrame:
    return pd.DataFrame({
        "Alternative": [names[a] for a in X.index],
        "S_plus": t["S_plus"], "S_minus": t["S_minus"],
        "CC": t["CC"], "Rank": t["rank"],
    }, index=X.index).sort_values("Rank")


def run_dss(
    decision_matrix: pd.DataFrame | list | np.ndarray | None = None,
    pairwise_matrix: pd.DataFrame | list | np.ndarray | None = None,
    alternative_names: dict[str, str] | None = None,
    *,
    run_sensitivity: bool = True,
) -> dict[str, Any]:
    """Recalculate the complete numerical DSS from current inputs, entirely in memory.

    Parameters
    ----------
    decision_matrix:
        DataFrame indexed by alternative IDs (A1..A5) and columns C1..C5,
        or a 2-D numeric array in the same column order. None = approved baseline.
    pairwise_matrix:
        5x5 AHP pairwise matrix, DataFrame or array. None = approved baseline.
    alternative_names:
        Optional {alternative_id: display_name} mapping.
    run_sensitivity:
        If True, reruns the Task 6.6 weight scenarios using the newly calculated AHP weights.

    Returns a dictionary of Stage 5 calculations and Stage 6 analysis objects.
    This function does not read previous result CSVs or write over approved outputs.
    """
    base = _default_inputs()
    X = base.decision_matrix.copy() if decision_matrix is None else decision_matrix.copy() if isinstance(decision_matrix, pd.DataFrame) else pd.DataFrame(decision_matrix)
    if not isinstance(X, pd.DataFrame):
        X = pd.DataFrame(X)
    if list(X.columns) != cfg.CRITERIA_IDS:
        if X.shape[1] == len(cfg.CRITERIA_IDS):
            X.columns = cfg.CRITERIA_IDS
        else:
            raise ValueError(f"Decision Matrix must have exactly {len(cfg.CRITERIA_IDS)} columns: {cfg.CRITERIA_IDS}.")
    if X.index.equals(pd.RangeIndex(len(X))):
        if len(X) != len(base.decision_matrix):
            raise ValueError("When using an unlabeled array, provide the same five alternatives as the project baseline.")
        X.index = base.decision_matrix.index
    X = X.astype(float)
    A = base.pairwise_matrix.copy() if pairwise_matrix is None else _as_matrix(pairwise_matrix, cfg.CRITERIA_IDS, "AHP pairwise matrix")
    if pairwise_matrix is None:
        A = _as_matrix(A, cfg.CRITERIA_IDS, "AHP pairwise matrix")
    if not X.index.is_unique:
        raise ValueError("Alternative IDs must be unique.")
    if len(X) != len(base.decision_matrix):
        raise ValueError("This project version expects exactly five alternatives (A1-A5).")
    X.index = [str(i) for i in X.index]
    if set(X.index) != set(base.decision_matrix.index):
        raise ValueError("Alternative IDs must be exactly A1, A2, A3, A4, and A5 in this project version.")
    X = X.loc[list(base.decision_matrix.index)]
    names = dict(base.alternative_names)
    if alternative_names:
        names.update({str(k): str(v) for k, v in alternative_names.items()})
    missing_names = [a for a in X.index if a not in names]
    if missing_names:
        names.update({a: a for a in missing_names})
    _validate_inputs(X, A)

    ahp = run_ahp(A.to_numpy(float))
    topsis = run_topsis(X.to_numpy(float), ahp["weights"], cfg.CRITERIA_TYPES)
    ranking = _ranking_frame(topsis, X, names)
    weights = pd.DataFrame({"Criterion_ID": cfg.CRITERIA_IDS,
                            "Criterion": cfg.CRITERIA_NAMES,
                            "Weight": ahp["weights"],
                            "Type": cfg.CRITERIA_TYPES}).set_index("Criterion_ID")

    # Stage 6.1-6.4: invoke the same tested analysis functions, but pass fresh in-memory values.
    final_ranking, best = s6a.task_6_1_extract(ranking)
    performance, performance_ranks, strengths_weaknesses = s6a.task_6_2_analyze(X, names)
    distance_contributions, distance_totals, _ = s6a.task_6_3_contributions(X, weights["Weight"], names)
    pair_a1_a2 = s6a.task_6_3_pair(distance_contributions, "A1", "A2")   # fixed IDs (kept for compatibility)
    pair_a1_a4 = s6a.task_6_3_pair(distance_contributions, "A1", "A4")   # fixed IDs (kept for compatibility)
    winner, runner_up, last = str(ranking.index[0]), str(ranking.index[1]), str(ranking.index[-1])
    pair_winner_runner_up = s6a.task_6_3_pair(distance_contributions, winner, runner_up)
    pair_winner_last = s6a.task_6_3_pair(distance_contributions, winner, last)
    # AHP -> TOPSIS trace follows the CURRENT top-ranked alternative
    ahp_trace, cr_vs_cc, ahp_topsis_facts = s6a.task_6_4_build(A, X, ranking, focus_alt=winner)

    # Stage 6.5 chart-ready data; actual chart rendering is left to the presentation layer.
    chart_data = {
        "criteria_weights": weights.reset_index(),
        "closeness_coefficients": ranking.reset_index(names="Alt_ID")[ ["Alt_ID", "Alternative", "CC", "Rank"] ],
        "distances": ranking.reset_index(names="Alt_ID")[ ["Alt_ID", "S_plus", "S_minus"] ],
        "performance_ranks": performance_ranks.reset_index(),
        "distance_contributions": distance_contributions.copy(),
    }

    sensitivity = s6s.run_all(X, ahp["weights"]) if run_sensitivity else None
    top_id = str(ranking.index[0])
    recommendation = {
        "recommended_alternative_id": top_id,
        "recommended_alternative": names[top_id],
        "closeness_coefficient": float(ranking.iloc[0]["CC"]),
        "runner_up_id": str(ranking.index[1]),
        "runner_up": names[str(ranking.index[1])],
        "margin_over_runner_up": float(ranking.iloc[0]["CC"] - ranking.iloc[1]["CC"]),
        "ahp_consistency_ratio": float(ahp["CR"]),
        "ahp_consistency_acceptable": bool(ahp["acceptable"]),
        "scope_note": "Recommendation is conditional on the supplied decision matrix, pairwise judgments, and project assumptions; it is not a real-world forecast.",
    }
    if sensitivity is not None:
        total = sensitivity["summary"].loc[sensitivity["summary"]["Set"] == "All scenarios (A + B + C)"]
        if not total.empty:
            row = total.iloc[0]
            recommendation["sensitivity_scenarios"] = int(row["Scenarios"])
            recommendation["sensitivity_rank1_unchanged"] = int(row["Top_alt_unchanged"])
            recommendation["sensitivity_rank1_changed"] = int(row["Top_alt_changed"])

    return {
        "inputs": {"decision_matrix": X.copy(), "pairwise_matrix": A.copy(), "alternative_names": names,
                   "criterion_types": dict(zip(cfg.CRITERIA_IDS, cfg.CRITERIA_TYPES))},
        "stage5": {"ahp": ahp, "weights": weights, "topsis": topsis, "ranking": ranking},
        "stage6": {
            "task_6_1": {"final_ranking": final_ranking, "best_alternative": best},
            "task_6_2": {"criteria_performance": performance, "performance_ranks": performance_ranks,
                         "strengths_weaknesses": strengths_weaknesses},
            "task_6_3": {"distance_contributions": distance_contributions, "distance_totals": distance_totals,
                         "pair_A1_A2": pair_a1_a2, "pair_A1_A4": pair_a1_a4,
                         "pair_winner_vs_runner_up": pair_winner_runner_up,
                         "pair_winner_vs_last": pair_winner_last},
            "task_6_4": {"ahp_vs_topsis_trace": ahp_trace, "cr_vs_cc": cr_vs_cc,
                         "facts": ahp_topsis_facts},
            "task_6_5": {"chart_data": chart_data},
            "task_6_6": sensitivity,
            "task_6_7": {"recommendation": recommendation},
        },
        "metadata": {"calculation_mode": "in_memory_dynamic", "reads_previous_result_files": False,
                     "writes_files": False, "ui_included": False},
    }


def save_dynamic_inputs(decision_matrix: pd.DataFrame, pairwise_matrix: pd.DataFrame,
                        directory: str | None = None) -> tuple[str, str]:
    """Save editable inputs as CSV files. Does not modify the approved baseline input files."""
    from pathlib import Path
    folder = Path(directory) if directory else (cfg.DATA_DIR / "editable_inputs")
    folder.mkdir(parents=True, exist_ok=True)
    X = decision_matrix.copy()
    A = _as_matrix(pairwise_matrix, cfg.CRITERIA_IDS, "AHP pairwise matrix")
    _validate_inputs(X, A)
    matrix_path = folder / "decision_matrix_input.csv"
    pairwise_path = folder / "ahp_pairwise_matrix_input.csv"
    X.to_csv(matrix_path, index_label="Alternative_ID", encoding="utf-8-sig")
    A.to_csv(pairwise_path, index_label="Criterion_ID", encoding="utf-8-sig")
    return str(matrix_path), str(pairwise_path)


def run_from_csv(decision_matrix_path: str, pairwise_matrix_path: str, *, run_sensitivity: bool = True) -> dict[str, Any]:
    """Convenience adapter for a future UI or command-line caller."""
    X = pd.read_csv(decision_matrix_path, index_col=0, encoding="utf-8-sig")
    A = pd.read_csv(pairwise_matrix_path, index_col=0, encoding="utf-8-sig")
    return run_dss(X, A, run_sensitivity=run_sensitivity)
