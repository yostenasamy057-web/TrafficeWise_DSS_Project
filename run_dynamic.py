"""Run the dynamic backend from editable CSV inputs without launching a UI.

Usage (from project root): python run_dynamic.py
Outputs are isolated under results/dynamic_run/; approved baseline results are untouched.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from dynamic_backend import run_from_csv
import config as cfg

ROOT = Path(__file__).resolve().parent
INPUTS = cfg.DATA_DIR / "editable_inputs"
OUTPUT = cfg.RESULTS_DIR / "dynamic_run"


def _json_safe(value):
    if isinstance(value, dict): return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [_json_safe(v) for v in value]
    if isinstance(value, np.ndarray): return value.tolist()
    if isinstance(value, (np.integer,)): return int(value)
    if isinstance(value, (np.floating,)): return float(value)
    if isinstance(value, (np.bool_,)): return bool(value)
    if isinstance(value, (str, int, float, bool)) or value is None: return value
    return str(value)


def main():
    matrix = INPUTS / "decision_matrix_input.csv"
    pairwise = INPUTS / "ahp_pairwise_matrix_input.csv"
    if not matrix.exists() or not pairwise.exists():
        raise FileNotFoundError("Editable input templates are missing. Restore data/editable_inputs/*.csv.")
    result = run_from_csv(str(matrix), str(pairwise), run_sensitivity=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)

    s5, s6 = result["stage5"], result["stage6"]
    s5["weights"].to_csv(OUTPUT / "ahp_weights.csv")
    pd.DataFrame(s5["ahp"]["A"], index=cfg.CRITERIA_IDS, columns=cfg.CRITERIA_IDS).to_csv(OUTPUT / "ahp_pairwise.csv")
    pd.DataFrame(s5["ahp"]["Anorm"], index=cfg.CRITERIA_IDS, columns=cfg.CRITERIA_IDS).to_csv(OUTPUT / "ahp_normalized.csv")
    result["inputs"]["decision_matrix"].to_csv(OUTPUT / "decision_matrix.csv")
    pd.DataFrame(s5["topsis"]["R"], index=result["inputs"]["decision_matrix"].index, columns=cfg.CRITERIA_IDS).to_csv(OUTPUT / "topsis_normalized.csv")
    pd.DataFrame(s5["topsis"]["V"], index=result["inputs"]["decision_matrix"].index, columns=cfg.CRITERIA_IDS).to_csv(OUTPUT / "topsis_weighted.csv")
    s5["ranking"].to_csv(OUTPUT / "topsis_ranking.csv")

    tasks = {
        "final_ranking.csv": s6["task_6_1"]["final_ranking"],
        "best_alternative.csv": s6["task_6_1"]["best_alternative"],
        "criteria_performance.csv": s6["task_6_2"]["criteria_performance"],
        "performance_ranks_matrix.csv": s6["task_6_2"]["performance_ranks"],
        "strengths_weaknesses.csv": s6["task_6_2"]["strengths_weaknesses"],
        "distance_contributions.csv": s6["task_6_3"]["distance_contributions"],
        "distance_totals.csv": s6["task_6_3"]["distance_totals"],
        "ahp_weights_to_topsis_trace.csv": s6["task_6_4"]["ahp_vs_topsis_trace"],
        "cr_vs_cc_comparison.csv": s6["task_6_4"]["cr_vs_cc"],
    }
    for name, frame in tasks.items(): frame.to_csv(OUTPUT / name, index=False)
    for name, frame in s6["task_6_5"]["chart_data"].items(): frame.to_csv(OUTPUT / f"chart_{name}.csv", index=False)
    if s6["task_6_6"] is not None:
        sens = s6["task_6_6"]
        for key in ("baseline", "A", "B", "switch", "C", "summary"):
            sens[key].to_csv(OUTPUT / f"sensitivity_{key}.csv", index=False)
    with open(OUTPUT / "dynamic_summary.json", "w", encoding="utf-8") as f:
        json.dump(_json_safe({"recommendation": s6["task_6_7"]["recommendation"],
                              "ahp_consistency": {k: s5["ahp"][k] for k in ("lambda_max", "CI", "RI", "CR", "acceptable")},
                              "ranking": s5["ranking"].reset_index(names="Alternative_ID").to_dict(orient="records")}),
                  f, ensure_ascii=False, indent=2)
    print("Dynamic calculation completed from current editable inputs.")
    print(s5["ranking"].to_string())
    print("AHP CR:", f"{s5['ahp']['CR']:.6f}", "| acceptable:", s5["ahp"]["acceptable"])
    print("Recommendation:", s6["task_6_7"]["recommendation"]["recommended_alternative_id"])
    print("Outputs:", OUTPUT)
    print("Approved Stage 5/6 baseline result files were not modified.")


if __name__ == "__main__":
    main()
