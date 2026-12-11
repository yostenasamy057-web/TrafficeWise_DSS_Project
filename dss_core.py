"""TrafficWise DSS - core (UI-free) logic used by the Streamlit app.

This module only ORCHESTRATES the existing project code:
    ahp.run_ahp / topsis.run_topsis / data_loader.*  are reused unchanged.
It adds: baseline loading, input validation, Saaty helpers, ranking-with-ties,
baseline comparison, provenance tables and the data-driven recommendation text.
Nothing here hardcodes a result: every number comes from a calculation.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import openpyxl
import pandas as pd

import config as cfg
from ahp import run_ahp
from data_loader import load_decision_matrix, load_judgments
from topsis import rank_desc, run_topsis

# --------------------------------------------------------------------------- labels
LETTERS = ["A", "B", "C", "D", "E"]
CODE_TO_LETTER = {v: k for k, v in cfg.ALT_CODE_MAP.items()}          # A1 -> A ...

# Names used in the final Problem Definition. The Stage 3 dataset / Stage 5 results use
# different labels for the same five alternatives (see DATASET_LABELS below).
ALT_NAMES = {
    "A": "Traffic Signal Retiming",
    "B": "Alternative Routes Construction",
    "C": "Road Lane Expansion",
    "D": "Dedicated Bus Lanes",
    "E": "Smart Traffic Monitoring",
}

CRITERIA = [
    dict(id="C1", name="Implementation Cost", short="Cost", unit="EGP", type="Cost"),
    dict(id="C2", name="Traffic Reduction", short="Traffic Red.", unit="%", type="Benefit"),
    dict(id="C3", name="Travel Time", short="Travel Time", unit="minutes", type="Cost"),
    dict(id="C4", name="Safety", short="Safety", unit="score 1-10", type="Benefit"),
    dict(id="C5", name="Environmental Impact (CO\u2082 Emission Reduction)",
         short="CO\u2082 Red.", unit="% CO\u2082 reduction", type="Benefit"),
]
CRIT_LABELS = [c["name"] for c in CRITERIA]
CRIT_SHORT = ["Cost", "Traffic Reduction", "Travel Time", "Safety", "Environmental (CO\u2082)"]
TYPES = list(cfg.CRITERIA_TYPES)
assert TYPES == [c["type"] for c in CRITERIA]

# Data-editor ("display") units: cost in million EGP, percentages as 0-100.
SCALE = np.array([1e-6, 100.0, 1.0, 1.0, 100.0])       # display = native * SCALE
EDITOR_COLS = ["Cost (M EGP) \u2193", "Traffic Red. (%) \u2191", "Travel Time (min) \u2193",
               "Safety (1\u201310) \u2191", "CO\u2082 Red. (%) \u2191"]
# (min, max) allowed in display units; None = open. Mirrors the dataset 'Validation' sheet.
LIMITS = {
    0: (0.0, None, "greater than 0"),
    1: (0.0, 100.0, "between 0 and 100 %"),
    2: (0.0, None, "greater than 0 and not above the baseline travel time"),
    3: (1.0, 10.0, "between 1 and 10"),
    4: (-20.0, 100.0, "between -20 and 100 %"),
}

# --------------------------------------------------------------------------- Saaty scale
SAATY_VALUES = [float(v) for v in range(9, 0, -1)] + [1.0 / v for v in range(2, 10)]
_SAATY_TEXT = {9: "Extreme", 8: "Very-to-extreme", 7: "Very strong", 6: "Strong-to-very strong",
               5: "Strong", 4: "Moderate-to-strong", 3: "Moderate", 2: "Slight", 1: "Equal"}
PAIRS = [(i, j) for i in range(5) for j in range(i + 1, 5)]


def saaty_label(v: float) -> str:
    """Human label of a Saaty value, from the point of view of the LEFT criterion."""
    if v >= 1:
        k = int(round(v))
        return f"{k} \u2013 Equal importance" if k == 1 else f"{k} \u2013 {_SAATY_TEXT[k]}: left more important"
    k = int(round(1 / v))
    return f"1/{k} \u2013 {_SAATY_TEXT[k]}: right more important"


def snap_to_saaty(x: float) -> float:
    """Nearest Saaty-scale value (nearest on a log scale, so 1/2 and 2 are symmetric)."""
    x = min(max(float(x), 1 / 9), 9.0)
    return min(SAATY_VALUES, key=lambda s: abs(np.log(s) - np.log(x)))


def matrix_from_upper(upper: dict) -> np.ndarray:
    """Build the 5x5 reciprocal matrix from the 10 upper-triangle judgments."""
    A = np.eye(5)
    for (i, j), v in upper.items():
        A[i, j] = float(v)
        A[j, i] = 1.0 / float(v)
    return A


def upper_from_matrix(A: np.ndarray) -> dict:
    return {(i, j): float(A[i, j]) for i, j in PAIRS}


def ratings_to_upper(ratings) -> dict:
    """Quick option: 1-9 importance rating per criterion -> pairwise judgments a_ij = r_i / r_j,
    snapped to the Saaty scale (so the result is a normal AHP matrix whose CR is then checked)."""
    return {(i, j): snap_to_saaty(ratings[i] / ratings[j]) for i, j in PAIRS}


def validate_pairwise(A) -> list[str]:
    errs = []
    try:
        A = np.asarray(A, dtype=float)
    except (TypeError, ValueError):
        return ["The pairwise matrix contains non-numeric values."]
    if A.shape != (5, 5):
        return [f"The pairwise matrix must be 5x5 (found {A.shape})."]
    if not np.isfinite(A).all():
        return ["The pairwise matrix contains missing or non-finite values."]
    if not np.allclose(np.diag(A), 1.0, atol=1e-12):
        errs.append("The diagonal of the pairwise matrix must be 1.")
    if not np.allclose(A * A.T, 1.0, atol=1e-9):
        errs.append("The matrix must be reciprocal (a_ji = 1 / a_ij).")
    if ((A < 1 / 9 - 1e-9) | (A > 9 + 1e-9)).any():
        errs.append("All judgments must lie within the Saaty range 1/9 to 9.")
    return errs


# --------------------------------------------------------------------------- baseline
@lru_cache(maxsize=1)
def _load_baseline():
    A, _ = load_judgments()
    X, dataset_names, _types = load_decision_matrix()
    X = X.copy()
    X.index = LETTERS
    X.columns = cfg.CRITERIA_IDS
    return A, X, tuple(dataset_names)


def baseline_matrix() -> np.ndarray:
    return _load_baseline()[0].copy()


def baseline_performance() -> pd.DataFrame:
    """Baseline decision matrix in NATIVE units (EGP, fractions, minutes, score), rows A-E."""
    return _load_baseline()[1].copy()


def dataset_labels() -> dict:
    return dict(zip(LETTERS, _load_baseline()[2]))


@lru_cache(maxsize=1)
def _inputs_sheet():
    ws = openpyxl.load_workbook(cfg.DATASET_XLSX, data_only=True)["Inputs"]
    rows = [r for r in ws.iter_rows(values_only=True)]
    hdr = next(i for i, r in enumerate(rows) if r and r[0] == "Group")
    return [dict(zip(rows[hdr], r)) for r in rows[hdr + 1:] if r and r[0]]


def baseline_travel_time() -> float:
    for r in _inputs_sheet():
        if str(r["Parameter"]).startswith("Baseline peak travel time"):
            return float(r["Base"])
    return 35.0


def to_display(X: pd.DataFrame) -> pd.DataFrame:
    D = pd.DataFrame(X.to_numpy(float) * SCALE, columns=EDITOR_COLS,
                     index=[f"{l} \u2013 {ALT_NAMES[l]}" for l in LETTERS])
    return D


def to_native(D: pd.DataFrame) -> pd.DataFrame:
    """Display units -> native units. A cell that still equals its baseline display value keeps the
    exact (unrounded) baseline value, so untouched data is never altered by unit conversion."""
    base = baseline_performance()
    base_disp = base.to_numpy(float) * SCALE
    d = D.apply(pd.to_numeric, errors="coerce").to_numpy(float)
    out = d / SCALE
    same = np.isclose(d, base_disp, rtol=1e-12, atol=0)
    out = np.where(same, base.to_numpy(float), out)
    return pd.DataFrame(out, index=LETTERS, columns=cfg.CRITERIA_IDS)


def validate_performance(D: pd.DataFrame) -> list[str]:
    """Validate the performance matrix given in display units. Returns human-readable errors."""
    errs: list[str] = []
    if D is None or D.shape != (5, 5):
        return ["The performance matrix must contain 5 alternatives x 5 criteria."]
    num = D.apply(pd.to_numeric, errors="coerce")
    tmax = baseline_travel_time()
    for i, l in enumerate(LETTERS):
        for j, c in enumerate(CRIT_SHORT):
            raw, v = D.iloc[i, j], num.iloc[i, j]
            who = f"Alternative {l} \u2013 {c}"
            if pd.isna(raw) or pd.isna(v):
                errs.append(f"{who}: value is missing or not a number.")
                continue
            if not np.isfinite(v):
                errs.append(f"{who}: value must be finite.")
                continue
            lo, hi, txt = LIMITS[j]
            if j == 0 and v <= 0:
                errs.append(f"{who}: must be {txt} (got {v:g}).")
            elif j == 2 and (v <= 0 or v > tmax):
                errs.append(f"{who}: must be {txt} ({tmax:g} min); got {v:g}.")
            elif j not in (0, 2) and not (lo <= v <= hi):
                errs.append(f"{who}: must be {txt} (got {v:g}).")
    if not errs:
        arr = num.to_numpy(float)
        for j, c in enumerate(CRIT_SHORT):
            if np.all(arr[:, j] == 0):
                errs.append(f"{c}: all five alternatives are 0, so TOPSIS normalisation is undefined. "
                            "Give at least one alternative a non-zero value.")
        if not errs and np.all(np.ptp(arr, axis=0) == 0):
            errs.append("All alternatives are identical on every criterion - TOPSIS cannot separate them.")
    return errs


# --------------------------------------------------------------------------- pipeline
def criterion_ranks(X: pd.DataFrame) -> pd.DataFrame:
    """Rank of each alternative on each criterion (1 = best; Cost: lower is better; ties share the better rank)."""
    out = {}
    for j, cid in enumerate(cfg.CRITERIA_IDS):
        out[cid] = X[cid].rank(ascending=(TYPES[j] == "Cost"), method="min").astype(int)
    return pd.DataFrame(out)


def run_pipeline(A: np.ndarray, X: pd.DataFrame) -> dict:
    """AHP -> TOPSIS on the same data, reusing the project's ahp.py / topsis.py unchanged."""
    ahp = run_ahp(np.asarray(A, float))
    t = run_topsis(X.to_numpy(float), ahp["weights"], TYPES)
    cc = pd.Series(t["CC"], index=LETTERS)
    rank = pd.Series(np.round(cc, 12).rank(ascending=False, method="min").astype(int), index=LETTERS)
    ties = bool(rank.duplicated().any())
    ranking = pd.DataFrame({
        "Rank": rank, "Alternative": [ALT_NAMES[l] for l in LETTERS],
        "S+": t["S_plus"], "S-": t["S_minus"], "CC": t["CC"]}, index=LETTERS)
    ranking = ranking.sort_values(["Rank", "CC"], ascending=[True, False])
    return dict(A=np.asarray(A, float), X=X.copy(), ahp=ahp, topsis=t,
                weights=pd.Series(ahp["weights"], index=cfg.CRITERIA_IDS),
                cc=cc, rank=rank, ranking=ranking, ties=ties,
                best=ranking.index[0], unique_rank=pd.Series(rank_desc(t["CC"]), index=LETTERS))


@lru_cache(maxsize=1)
def _baseline_result():
    return run_pipeline(_load_baseline()[0], _load_baseline()[1])


def baseline_result() -> dict:
    return _baseline_result()


def reproduces_stage5(res: dict | None = None) -> dict:
    """Compare a result with the stored Stage 5 CSVs (results/ahp_weights.csv, topsis_ranking.csv)."""
    res = res or baseline_result()
    w = pd.read_csv(cfg.RESULTS_DIR / "ahp_weights.csv", index_col=0)["Weight"].to_numpy()
    cons = pd.read_csv(cfg.RESULTS_DIR / "ahp_consistency.csv").iloc[0]
    tp = pd.read_csv(cfg.RESULTS_DIR / "topsis_ranking.csv", index_col=0)
    dw = float(np.abs(w - res["weights"].to_numpy()).max())
    dcc = float(np.abs(tp["CC"].to_numpy() - res["cc"].to_numpy()).max())
    dcr = abs(float(cons["CR"]) - res["ahp"]["CR"])
    same_rank = bool((tp["Rank"].to_numpy() == res["rank"].to_numpy()).all())
    return dict(max_weight_diff=dw, max_cc_diff=dcc, cr_diff=dcr, same_ranking=same_rank,
                ok=bool(dw < 1e-9 and dcc < 1e-9 and dcr < 1e-9 and same_rank))


def compare_to_baseline(cur: dict, base: dict | None = None) -> dict:
    base = base or baseline_result()
    alts = pd.DataFrame({
        "Alternative": [f"{l} \u2013 {ALT_NAMES[l]}" for l in LETTERS],
        "Baseline CC": base["cc"].to_numpy(), "Current CC": cur["cc"].to_numpy(),
        "\u0394 CC": (cur["cc"] - base["cc"]).to_numpy(),
        "Baseline rank": base["rank"].to_numpy(), "Current rank": cur["rank"].to_numpy(),
    }, index=LETTERS)
    alts["Rank change"] = alts["Baseline rank"] - alts["Current rank"]   # + = moved up
    wts = pd.DataFrame({"Criterion": CRIT_SHORT, "Baseline weight": base["weights"].to_numpy(),
                        "Current weight": cur["weights"].to_numpy()}, index=cfg.CRITERIA_IDS)
    wts["\u0394 weight"] = wts["Current weight"] - wts["Baseline weight"]
    return dict(alts=alts, weights=wts, best_changed=cur["best"] != base["best"])


def changed_inputs(A: np.ndarray, X: pd.DataFrame) -> dict:
    """Describe what differs from baseline (empty lists => identical)."""
    bX, bA = baseline_performance(), baseline_matrix()
    cells = []
    for l in LETTERS:
        for j, cid in enumerate(cfg.CRITERIA_IDS):
            if not np.isclose(X.loc[l, cid], bX.loc[l, cid], rtol=1e-12, atol=0):
                cells.append(f"{l} \u2013 {CRIT_SHORT[j]}: {format_value(j, bX.loc[l, cid])} \u2192 {format_value(j, X.loc[l, cid])}")
    pairs = []
    for i, j in PAIRS:
        if not np.isclose(A[i, j], bA[i, j], rtol=1e-9):
            pairs.append(f"{CRIT_SHORT[i]} vs {CRIT_SHORT[j]}: {_fr(bA[i, j])} \u2192 {_fr(A[i, j])}")
    return dict(cells=cells, pairs=pairs, modified=bool(cells or pairs))


def _fr(v: float) -> str:
    if v >= 1 - 1e-9:
        return f"{v:g}"
    k = 1 / v
    return f"1/{k:.0f}" if abs(k - round(k)) < 1e-6 else f"{v:.3f}"


def format_value(j: int, v: float) -> str:
    if j == 0:
        return f"{v / 1e6:,.2f} M EGP"
    if j in (1, 4):
        return f"{v * 100:.1f}%".replace(".0%", "%")
    if j == 2:
        return f"{v:.1f} min"
    return f"{v:g}/10"


# --------------------------------------------------------------------------- provenance
@lru_cache(maxsize=1)
def provenance() -> pd.DataFrame:
    """Alternative x criterion: which source IDs support the value and whether it is sourced or assumed."""
    groups = {"C1": "Cost", "C2": "Traffic Reduction", "C3": "Travel Time Reduction",
              "C4": "Safety", "C5": "CO2 Reduction"}
    rows = _inputs_sheet()
    out = {}
    for j, cid in enumerate(cfg.CRITERIA_IDS):
        col = []
        for l in LETTERS:
            sel = [r for r in rows if r["Group"] == groups[cid] and str(r["Parameter"]).startswith(f"{l} -")]
            src = sorted({s.strip() for r in sel for s in str(r["Source ID"]).split(",")},
                         key=lambda s: int(s[1:]))
            conf = "; ".join(dict.fromkeys(str(r["Confidence"]) for r in sel))
            if src == ["S7"]:
                basis = "Assumption"
            elif "S7" in src:
                basis = "Sourced + assumption"
            else:
                basis = "Sourced"
            col.append(f"{basis} ({', '.join(src)}) \u2013 {conf}")
        out[CRIT_SHORT[j]] = col
    return pd.DataFrame(out, index=[f"{l} \u2013 {ALT_NAMES[l]}" for l in LETTERS])


@lru_cache(maxsize=1)
def data_sources() -> pd.DataFrame:
    ws = openpyxl.load_workbook(cfg.DATA_DIR / "Traffic_DSS_Phase3_Data_Sources.xlsx", data_only=True)["Data_Sources"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = next(i for i, r in enumerate(rows) if r and r[0] == "ID")
    recs = [r for r in rows[hdr + 1:] if r and r[0] and str(r[0]).startswith("S")]
    df = pd.DataFrame(recs, columns=rows[hdr])
    return df[["ID", "Source", "Publisher", "Type", "Used for", "Reliability", "URL"]]


def sensitivity_summary() -> pd.DataFrame | None:
    p = cfg.RESULTS_DIR / "stage6_results_comparison" / "sensitivity" / "sensitivity_summary.csv"
    return pd.read_csv(p) if p.exists() else None


# --------------------------------------------------------------------------- recommendation text
def build_recommendation(res: dict, base: dict | None = None) -> dict:
    """Data-driven explanation of the top-ranked alternative. No text depends on a fixed winner."""
    base = base or baseline_result()
    r = res["ranking"]
    best, run = r.index[0], r.index[1]
    X, w, ahp = res["X"], res["weights"], res["ahp"]
    cr_rank = criterion_ranks(X)
    cids = cfg.CRITERIA_IDS
    cc_b, cc_r = r.loc[best, "CC"], r.loc[run, "CC"]
    margin = cc_b - cc_r

    first = [j for j, c in enumerate(cids) if cr_rank.loc[best, c] == 1]
    second = [j for j, c in enumerate(cids) if cr_rank.loc[best, c] == 2]
    weak = [j for j, c in enumerate(cids) if cr_rank.loc[best, c] >= 4]
    strong = first + second
    share = float(sum(w.iloc[j] for j in strong))

    def item(j):
        return f"{CRIT_SHORT[j]} ({format_value(j, X.loc[best, cids[j]])})"

    bullets = []
    if first or second:
        parts = []
        if first:
            parts.append("1st on " + ", ".join(item(j) for j in first))
        if second:
            parts.append("2nd on " + ", ".join(item(j) for j in second))
        bullets.append("Ranks " + "; ".join(parts) + ".")
        bullets.append(f"Those criteria together carry {share:.0%} of the AHP weight, which is why it scores well overall.")
    if weak:
        bullets.append("Weak spots (4th or 5th): " + ", ".join(item(j) for j in weak) + ".")
    else:
        bullets.append("It is never 4th or 5th on any criterion.")
    gaps = []
    for j, c in enumerate(cids):
        if cr_rank.loc[best, c] != 1:
            top = cr_rank[c].idxmin()
            gaps.append(f"{CRIT_SHORT[j]}: {top} ({ALT_NAMES[top]}) is better with {format_value(j, X.loc[top, c])} "
                        f"vs {format_value(j, X.loc[best, c])}")
    if gaps:
        bullets.append("Not the best everywhere - " + "; ".join(gaps[:4]) + ".")
    better, worse = [], []
    for j, c in enumerate(cids):
        d = X.loc[best, c] - X.loc[run, c]
        if abs(d) < 1e-12:
            continue
        good = d < 0 if TYPES[j] == "Cost" else d > 0
        (better if good else worse).append(CRIT_SHORT[j])
    bullets.append(f"Versus the runner-up {run} ({ALT_NAMES[run]}): better on "
                   f"{', '.join(better) if better else 'no criterion'}; worse on {', '.join(worse) if worse else 'no criterion'}.")

    notes = []
    if margin < 0.05:
        notes.append(f"The margin over the runner-up is small ({margin:.4f}); treat the top two as close.")
    if not ahp["acceptable"]:
        notes.append(f"The AHP judgments are NOT consistent (CR = {ahp['CR']:.4f} \u2265 0.10). "
                     "Revise the pairwise comparisons before relying on this ranking.")
    if res["ties"]:
        notes.append("Two or more alternatives have identical closeness coefficients and share a rank.")
    notes.append("The ranking is conditional on the AHP weights and on the estimated decision matrix "
                 "(literature-informed estimates and assumptions for a hypothetical corridor, not field measurements).")

    cmp_txt = None
    if base["best"] != best:
        cmp_txt = (f"Your changes moved the top rank from {base['best']} ({ALT_NAMES[base['best']]}) "
                   f"to {best} ({ALT_NAMES[best]}).")
    elif res["rank"].to_dict() != base["rank"].to_dict():
        cmp_txt = (f"{best} ({ALT_NAMES[best]}) is still first, but the order of other alternatives changed versus the baseline.")
    return dict(best=best, name=ALT_NAMES[best], cc=cc_b, margin=margin, runner=run,
                s_plus=r.loc[best, "S+"], s_minus=r.loc[best, "S-"],
                summary=(f"{ALT_NAMES[best]} ranks first with a TOPSIS closeness coefficient of {cc_b:.4f}, "
                         f"{margin:.4f} ahead of {ALT_NAMES[run]}. It is the alternative closest to the ideal solution "
                         f"(S\u207a = {r.loc[best, 'S+']:.4f}) and farthest from the worst solution "
                         f"(S\u207b = {r.loc[best, 'S-']:.4f}) under the current AHP weights."),
                bullets=bullets, notes=notes, vs_baseline=cmp_txt)


def performance_scores(X: pd.DataFrame) -> pd.DataFrame:
    """0 = worst, 1 = best on each criterion (direction-aware min-max) - used for the heat-map only."""
    out = {}
    for j, c in enumerate(cfg.CRITERIA_IDS):
        lo, hi = X[c].min(), X[c].max()
        s = (X[c] - lo) / (hi - lo) if hi > lo else pd.Series(1.0, index=X.index)
        out[c] = 1 - s if TYPES[j] == "Cost" else s
    return pd.DataFrame(out)
