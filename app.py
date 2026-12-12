"""TrafficWise DSS - web dashboard server.

Run:  python app.py            (then open http://127.0.0.1:5000)

This file is only a thin HTTP layer. It contains NO AHP/TOPSIS formulas:
every number shown in the dashboard is produced by dynamic_backend.run_dss(),
which calls the existing ahp.py / topsis.py / stage6_* modules in memory.
No result CSV is ever read as an input, and no approved baseline file is written.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory

import config as cfg
from dynamic_backend import run_dss

WEB_DIR = Path(__file__).resolve().parent / "web"
app = Flask(__name__, static_folder=str(WEB_DIR), static_url_path="/static")
app.config["JSON_SORT_KEYS"] = False

_baseline_cache: dict | None = None


# ----------------------------------------------------------------- serialisation
def _clean(v):
    """Make numpy / pandas values JSON-safe (NaN and inf become null)."""
    if isinstance(v, dict):
        return {str(k): _clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_clean(x) for x in v]
    if isinstance(v, np.ndarray):
        return _clean(v.tolist())
    if isinstance(v, pd.DataFrame):
        return _clean(v.to_dict(orient="records"))
    if isinstance(v, (np.bool_, bool)):
        return bool(v)
    if isinstance(v, (np.integer, int)):
        return int(v)
    if isinstance(v, (np.floating, float)):
        f = float(v)
        return f if math.isfinite(f) else None
    return v


def _split(text) -> list[str]:
    if not isinstance(text, str) or text.strip().lower() == "none":
        return []
    return [p.strip() for p in text.split(";") if p.strip()]


def build_payload(result: dict) -> dict:
    """Convert run_dss() output into the JSON the dashboard renders."""
    X = result["inputs"]["decision_matrix"]
    names = result["inputs"]["alternative_names"]
    s5, s6 = result["stage5"], result["stage6"]
    ahp, top = s5["ahp"], s5["topsis"]
    alt_ids = list(X.index)

    alternatives = [{"id": a, "name": names[a]} for a in alt_ids]
    criteria = [{"id": cid, "name": n, "unit": u, "type": t}
                for cid, n, u, t in zip(cfg.CRITERIA_IDS, cfg.CRITERIA_NAMES,
                                         cfg.CRITERIA_UNITS, cfg.CRITERIA_TYPES)]

    ranking = [{"id": a, "name": names[a], "S_plus": top["S_plus"][i], "S_minus": top["S_minus"][i],
                "CC": top["CC"][i], "rank": top["rank"][i]} for i, a in enumerate(alt_ids)]
    ranking_sorted = sorted(ranking, key=lambda r: r["rank"])

    sw = s6["task_6_2"]["strengths_weaknesses"].set_index("Alt_ID")
    strengths_weaknesses = {a: {"strengths": _split(sw.loc[a, "Strengths"]),
                                "weaknesses": _split(sw.loc[a, "Weaknesses"]),
                                "best_on": _split(str(sw.loc[a, "Best_on"]).replace(",", ";")),
                                "worst_on": _split(str(sw.loc[a, "Worst_on"]).replace(",", ";"))}
                            for a in alt_ids}

    sens = s6["task_6_6"]
    sensitivity = None
    if sens is not None:
        c = sens["C"][["Scenario_ID", "Description", "Top_alt", "Top_changed", "Ranking_order",
                       "CC_margin_top_vs_second"]]
        sensitivity = {
            "summary": sens["summary"][["Set", "Scenarios", "Top_alt_changed", "Top_alt_unchanged",
                                        "Top_alternatives_seen"]],
            "perspectives": c,
        }

    payload = {
        "alternatives": alternatives,
        "criteria": criteria,
        "inputs": {"decision_matrix": X.to_numpy(float), "pairwise": result["inputs"]["pairwise_matrix"].to_numpy(float)},
        "ahp": {
            "pairwise": ahp["A"], "col_sums": ahp["col_sums"], "normalized": ahp["Anorm"],
            "weights": ahp["weights"], "weights_eig": ahp["weights_eig"],
            "weighted_sum_vector": ahp["wsv"], "consistency_vector": ahp["cv"],
            "lambda_max": ahp["lambda_max"], "CI": ahp["CI"], "RI": ahp["RI"], "CR": ahp["CR"],
            "acceptable": ahp["acceptable"], "threshold": cfg.CR_THRESHOLD,
        },
        "topsis": {
            "denominators": top["denom"], "normalized": top["R"], "weighted": top["V"],
            "A_plus": top["A_plus"], "A_minus": top["A_minus"],
        },
        "ranking": ranking,
        "ranking_sorted": ranking_sorted,
        "strengths_weaknesses": strengths_weaknesses,
        "performance_ranks": s6["task_6_2"]["performance_ranks"].loc[alt_ids].to_numpy(),
        "recommendation": s6["task_6_7"]["recommendation"],
        "sensitivity": sensitivity,
        "metadata": result["metadata"],
    }
    return _clean(payload)


# ----------------------------------------------------------------- input parsing
def _parse_inputs(body: dict):
    if not isinstance(body, dict):
        raise ValueError("Request body must be a JSON object.")
    dm, pw = body.get("decision_matrix"), body.get("pairwise")
    try:
        X = np.array(dm, dtype=float)
        A = np.array(pw, dtype=float)
    except (TypeError, ValueError):
        raise ValueError("Decision matrix and pairwise matrix must contain numbers only (no blanks).")
    if X.shape != (5, 5):
        raise ValueError("Decision matrix must be 5 alternatives x 5 criteria.")
    if A.shape != (5, 5):
        raise ValueError("AHP pairwise matrix must be 5 x 5.")
    X_df = pd.DataFrame(X, index=["A1", "A2", "A3", "A4", "A5"], columns=cfg.CRITERIA_IDS)
    A_df = pd.DataFrame(A, index=cfg.CRITERIA_IDS, columns=cfg.CRITERIA_IDS)
    return X_df, A_df


# ----------------------------------------------------------------- routes
@app.get("/")
def index():
    return send_from_directory(WEB_DIR, "index.html")


@app.get("/api/baseline")
def api_baseline():
    """Approved baseline inputs, recalculated live by run_dss() (cached in memory only)."""
    global _baseline_cache
    if _baseline_cache is None:
        _baseline_cache = build_payload(run_dss(run_sensitivity=True))
    return jsonify(_baseline_cache)


@app.post("/api/calculate")
def api_calculate():
    """Recalculate AHP + TOPSIS + Stage 6 from the inputs the user submitted."""
    try:
        X, A = _parse_inputs(request.get_json(silent=True))
        result = run_dss(X, A, run_sensitivity=True)
        return jsonify(build_payload(result))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:  # pragma: no cover - unexpected failure, report it clearly
        app.logger.exception("Calculation failed")
        return jsonify({"error": f"Calculation failed: {exc}"}), 500


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="TrafficWise DSS dashboard")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=5000)
    ap.add_argument("--debug", action="store_true")
    a = ap.parse_args()
    print(f"TrafficWise DSS running at http://{a.host}:{a.port}  (Ctrl+C to stop)")
    app.run(host=a.host, port=a.port, debug=a.debug)
