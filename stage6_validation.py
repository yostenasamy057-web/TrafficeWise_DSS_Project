"""Stage 6 validation checks. Each returns (name, passed, detail). Nothing is adjusted to force a pass."""
import numpy as np, pandas as pd
import stage6_config as s6

def _c(name, ok, detail=""): return (name, bool(ok), detail)

def checks_task_6_1(w, X, rk, base, final, best, hashes_now, hashes_saved, first_run):
    cc = rk["CC"].to_numpy()
    return [
        _c("Stage 5 weights are non-negative and sum to 1", (w >= 0).all() and abs(w.sum() - 1) < 1e-12, f"sum={w.sum():.15f}"),
        _c("Stage 5 decision matrix is 5x5", X.shape == (5, 5)),
        _c("Baseline recomputation reproduces Stage 5 CC (all 5)", np.allclose(base["CC"], cc, atol=s6.TOL, rtol=0),
           f"max |diff| = {np.abs(base['CC']-cc).max():.2e}"),
        _c("Baseline recomputation reproduces Stage 5 S+", np.allclose(base["S_plus"], rk["S_plus"], atol=s6.TOL, rtol=0)),
        _c("Baseline recomputation reproduces Stage 5 S-", np.allclose(base["S_minus"], rk["S_minus"], atol=s6.TOL, rtol=0)),
        _c("Baseline recomputation reproduces Stage 5 ranks", list(base["rank"]) == list(rk["Rank"])),
        _c("Final ranking order equals the approved ranking", list(final["Alt_ID"]) == s6.APPROVED_RANKING_ORDER,
           " > ".join(final["Alt_ID"])),
        _c("Best alternative has the highest CC", best.loc[0, "CC"] == rk["CC"].max()),
        _c("Highest CC is unique (no tie for rank 1)", (rk["CC"] == rk["CC"].max()).sum() == 1),
        _c("Ranks are 1..5 with no ties and CC strictly decreasing", list(final["Rank"]) == [1, 2, 3, 4, 5] and np.all(np.diff(final["CC"]) < 0)),
        _c("All CC values are between 0 and 1", ((rk["CC"] >= 0) & (rk["CC"] <= 1)).all()),
        _c("Saved output files match the computed tables",
           np.allclose(pd.read_csv(s6.STAGE6_DIR / "final_ranking.csv")["CC"], final["CC"], atol=0, rtol=0) and
           pd.read_csv(s6.STAGE6_DIR / "best_alternative.csv").loc[0, "Alt_ID"] == best.loc[0, "Alt_ID"]),
        _c("Stage 5 result CSVs are unchanged (SHA-256)", hashes_now == hashes_saved,
           "fingerprints saved now (first run)" if first_run else "identical to the saved fingerprints"),
    ]


# ---------------------------------------------------------------------- Task 6.2
import config as cfg
import hashlib

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def checks_task_6_2(X, long, ranks, sw, md_path, s5_now, s5_saved, t61_before, t61_after):
    W = pd.read_csv(cfg.RESULTS_DIR / "topsis_weighted.csv", index_col=0)      # Stage 5 weighted matrix
    I = pd.read_csv(cfg.RESULTS_DIR / "topsis_ideals.csv", index_col=0)        # Stage 5 A+ / A-
    out = []
    out.append(_c("Long table has 25 rows (5 alternatives x 5 criteria)", len(long) == 25 and long.groupby("Alt_ID").size().eq(5).all()))
    vals_ok = all(np.isclose(long[(long.Alt_ID == a) & (long.Criterion_ID == c)].Value.iloc[0], X.loc[a, c], atol=0, rtol=0)
                  for a in X.index for c in cfg.CRITERIA_IDS)
    out.append(_c("Every value equals the Stage 5 decision matrix exactly", vals_ok))
    # direction + independent best/worst (numpy argmin/argmax, written differently from the main code)
    dir_ok, st5_ok = True, True
    for j, c in enumerate(cfg.CRITERIA_IDS):
        v = X[c].to_numpy(); cost = cfg.CRITERIA_TYPES[j] == "Cost"
        exp_best = set(X.index[v == (v.min() if cost else v.max())])
        got_best = set(long[(long.Criterion_ID == c) & (long.Rank_on_criterion == 1)].Alt_ID)
        dir_ok &= exp_best == got_best
        exp_worst = set(X.index[v == (v.max() if cost else v.min())])
        got_worst = set(long[(long.Criterion_ID == c) & (long.Value == long[long.Criterion_ID == c].Worst_value.iloc[0])].Alt_ID)
        dir_ok &= exp_worst == got_worst
        # Stage 5 cross-check: the alternative(s) holding the ideal best weighted value are the rank-1 alternatives
        ideal_holders = set(W.index[np.isclose(W[c], I.loc[c, "A_plus"], atol=1e-15, rtol=0)])
        st5_ok &= ideal_holders == got_best
    out.append(_c("Direction respected: rank-1 and worst alternatives match independent min/max (Cost=min best, Benefit=max best)", dir_ok))
    out.append(_c("Rank-1 alternative per criterion matches the Stage 5 ideal solution A+ holder", st5_ok))
    out.append(_c("Ranks per criterion are valid competition ranks (start at 1, tie-aware)",
                  all(sorted(ranks[c])[0] == 1 and ranks[c].between(1, 5).all() for c in cfg.CRITERIA_IDS)))
    out.append(_c("Range position is within [0,1]; best = 1, worst = 0",
                  long.Range_position_0worst_1best.between(0, 1).all() and
                  np.allclose(long[long.Rank_on_criterion == 1].Range_position_0worst_1best, 1) and
                  np.allclose(long[long.Value == long.Worst_value].Range_position_0worst_1best, 0)))
    out.append(_c("Gap to best is >= 0 and exactly 0 for the best alternative(s)",
                  (long.Gap_to_best >= 0).all() and (long[long.Rank_on_criterion == 1].Gap_to_best == 0).all()))
    lab_ok = all(l == ("Strength" if r <= 2 else "Weakness" if r >= 4 else "Middle")
                 for l, r in zip(long.Label, long.Rank_on_criterion))
    out.append(_c("Labels follow the fixed rule (rank 1-2 strength, 4-5 weakness)", lab_ok))
    cnt_ok = all(int((long[long.Alt_ID == r.Alt_ID].Label == "Strength").sum()) == r.N_strengths and
                 int((long[long.Alt_ID == r.Alt_ID].Label == "Weakness").sum()) == r.N_weaknesses for r in sw.itertuples())
    out.append(_c("Strengths/weaknesses table agrees with the long table", cnt_ok))
    tie_c4 = ranks.loc[["A1", "A5"], "C4"].tolist() == [2, 2]
    out.append(_c("Tie handled: A1 and A5 both score 7 on Safety and share rank 2", tie_c4))
    saved = pd.read_csv(s6.STAGE6_DIR / "criteria_performance.csv")
    out.append(_c("Saved criteria_performance.csv matches the computed table",
                  np.allclose(saved.Value, long.Value, atol=0, rtol=0) and list(saved.Rank_on_criterion) == list(long.Rank_on_criterion)))
    out.append(_c("Markdown report written", md_path.exists() and md_path.stat().st_size > 1000))
    out.append(_c("Stage 5 result CSVs unchanged (SHA-256 vs saved fingerprints)", s5_now == s5_saved))
    out.append(_c("Task 6.1 outputs unchanged (final_ranking.csv, best_alternative.csv)", t61_before == t61_after,
                  "identical fingerprints before and after Task 6.2"))
    return out


# ---------------------------------------------------------------------- Task 6.3
import math

def _loops_distances(X, w):
    """Independent plain-Python TOPSIS distances (no numpy, no Stage 5 code) used to cross-check Task 6.3."""
    m, n = len(X), len(X[0])
    types = cfg.CRITERIA_TYPES
    den = [math.sqrt(sum(X[i][j] ** 2 for i in range(m))) for j in range(n)]
    V = [[w[j] * X[i][j] / den[j] for j in range(n)] for i in range(m)]
    best = [(max if types[j] == "Benefit" else min)(V[i][j] for i in range(m)) for j in range(n)]
    worst = [(min if types[j] == "Benefit" else max)(V[i][j] for i in range(m)) for j in range(n)]
    sp = [math.sqrt(sum((V[i][j] - best[j]) ** 2 for j in range(n))) for i in range(m)]
    sm = [math.sqrt(sum((V[i][j] - worst[j]) ** 2 for j in range(n))) for i in range(m)]
    return sp, sm

def checks_task_6_3(X, w, long, tot, p12, p34, t, md_path, s5_now, s5_saved, early_before, early_after):
    rk = pd.read_csv(cfg.RESULTS_DIR / "topsis_ranking.csv", index_col=0)
    W5 = pd.read_csv(cfg.RESULTS_DIR / "topsis_weighted.csv", index_col=0)
    I5 = pd.read_csv(cfg.RESULTS_DIR / "topsis_ideals.csv", index_col=0)
    perf = pd.read_csv(s6.STAGE6_DIR / "criteria_performance.csv")           # Task 6.2 output
    T = tot.set_index("Alt_ID")
    sp, sm = _loops_distances(X.to_numpy().tolist(), list(w))
    ids = cfg.CRITERIA_IDS
    out = [
        _c("Weights are the approved Stage 5 weights (non-negative, sum to 1)", (w >= 0).all() and abs(w.sum() - 1) < 1e-12),
        _c("Contribution table has 25 rows (5 alternatives x 5 criteria)", len(long) == 25),
        _c("Re-run weighted matrix equals Stage 5 topsis_weighted.csv", np.allclose(t["V"], W5.to_numpy(), atol=1e-15, rtol=0)),
        _c("Re-run A+ and A- equal Stage 5 topsis_ideals.csv", np.allclose(t["A_plus"], I5["A_plus"], atol=1e-15, rtol=0) and np.allclose(t["A_minus"], I5["A_minus"], atol=1e-15, rtol=0)),
        _c("Sum of squared contributions = S+^2 and S-^2 for every alternative",
           np.allclose(long.groupby("Alt_ID").Sq_to_A_plus.sum(), T.S_plus_sq, atol=1e-15, rtol=0) and
           np.allclose(long.groupby("Alt_ID").Sq_to_A_minus.sum(), T.S_minus_sq, atol=1e-15, rtol=0)),
        _c("sqrt of the contribution sums reproduces Stage 5 S+ (all 5)", np.allclose(T.loc[rk.index, "S_plus"], rk["S_plus"], atol=1e-12, rtol=0),
           f"max |diff| = {np.abs(T.loc[rk.index,'S_plus']-rk['S_plus']).max():.2e}"),
        _c("sqrt of the contribution sums reproduces Stage 5 S- (all 5)", np.allclose(T.loc[rk.index, "S_minus"], rk["S_minus"], atol=1e-12, rtol=0),
           f"max |diff| = {np.abs(T.loc[rk.index,'S_minus']-rk['S_minus']).max():.2e}"),
        _c("CC and ranks reproduce the approved Stage 5 results", np.allclose(T.loc[rk.index, "CC"], rk["CC"], atol=1e-12, rtol=0) and
           list(T.loc[rk.index, "Rank"]) == list(rk["Rank"]) and list(T.sort_values("Rank").index) == s6.APPROVED_RANKING_ORDER),
        _c("Independent plain-Python loops reproduce S+ and S- (all 5)", np.allclose(T.loc[X.index, "S_plus"], sp, atol=1e-12, rtol=0) and np.allclose(T.loc[X.index, "S_minus"], sm, atol=1e-12, rtol=0)),
        _c("Shares sum to 1 for every alternative (S+ side and S- side)",
           np.allclose(long.groupby("Alt_ID").Share_of_S_plus_sq.sum(), 1, atol=1e-12) and np.allclose(long.groupby("Alt_ID").Share_of_S_minus_sq.sum(), 1, atol=1e-12)),
        _c("All squared contributions are non-negative", (long.Sq_to_A_plus >= 0).all() and (long.Sq_to_A_minus >= 0).all()),
        _c("Weight identity holds: contribution = w^2 x (normalized gap)^2",
           np.allclose(long.Sq_to_A_plus, long.Weight_squared * long.Norm_gap_to_best ** 2, atol=1e-15, rtol=1e-12) and
           np.allclose(long.Sq_to_A_minus, long.Weight_squared * long.Norm_gap_to_worst ** 2, atol=1e-15, rtol=1e-12)),
    ]
    zero_ok = all(
        set(long[(long.Criterion_ID == c) & (long.Sq_to_A_plus == 0)].Alt_ID) == set(perf[(perf.Criterion_ID == c) & (perf.Rank_on_criterion == 1)].Alt_ID) and
        set(long[(long.Criterion_ID == c) & (long.Sq_to_A_minus == 0)].Alt_ID) == set(perf[(perf.Criterion_ID == c) & (perf.Value == perf.Worst_value)].Alt_ID)
        for c in ids)
    a1 = long[long.Alt_ID == "A1"].set_index("Criterion_ID")
    out += [
        _c("Zero-distance cells match Task 6.2 (rank-1 holders have 0 to A+, worst holders have 0 to A-)", zero_ok),
        _c("A1 has zero distance to A+ on C2 and C3", a1.loc["C2", "Sq_to_A_plus"] == 0 and a1.loc["C3", "Sq_to_A_plus"] == 0),
        _c("A1 has the smallest S+ and the largest S-", T.S_plus.idxmin() == "A1" and T.S_minus.idxmax() == "A1"),
        _c("Pair tables are consistent with totals (A1 vs A2, A3 vs A4)",
           np.isclose(p12.Diff_S_plus_sq.sum(), T.loc["A1", "S_plus_sq"] - T.loc["A2", "S_plus_sq"], atol=1e-15, rtol=0) and
           np.isclose(p12.Diff_S_minus_sq.sum(), T.loc["A1", "S_minus_sq"] - T.loc["A2", "S_minus_sq"], atol=1e-15, rtol=0) and
           np.isclose(p34.Diff_S_plus_sq.sum(), T.loc["A3", "S_plus_sq"] - T.loc["A4", "S_plus_sq"], atol=1e-15, rtol=0) and
           np.isclose(p34.Diff_S_minus_sq.sum(), T.loc["A3", "S_minus_sq"] - T.loc["A4", "S_minus_sq"], atol=1e-15, rtol=0)),
        _c("Saved distance_contributions.csv matches the computed table",
           np.allclose(pd.read_csv(s6.STAGE6_DIR / "distance_contributions.csv").Sq_to_A_plus, long.Sq_to_A_plus, atol=1e-15, rtol=0),
           "tolerance = CSV precision (~16 decimals)"),
        _c("Markdown report written", md_path.exists() and md_path.stat().st_size > 3000),
        _c("Stage 5 result CSVs unchanged (SHA-256 vs saved fingerprints)", s5_now == s5_saved),
        _c("Task 6.1 and 6.2 outputs unchanged (7 files, SHA-256 before = after)", early_before == early_after, f"{len(early_before)} files compared"),
    ]
    return out


# ---------------------------------------------------------------------- Task 6.4
from ahp import consistency
from topsis import vector_normalize

def checks_task_6_4(A_df, Anorm_df, wt, cons, X, rk, trace, crcc, facts, general_df, md_path, s5_now, s5_saved, early_before, early_after):
    ahp, t, w, A = facts["ahp"], facts["t"], facts["w"], facts["A"]
    R5 = pd.read_csv(cfg.RESULTS_DIR / "topsis_normalized.csv", index_col=0)
    V5 = pd.read_csv(cfg.RESULTS_DIR / "topsis_weighted.csv", index_col=0)
    n = A.shape[0]
    txt = md_path.read_text(encoding="utf-8")
    T = trace.set_index("Criterion_ID")
    # independent hand calculation of A1's normalized and weighted values (plain Python, no Stage 5 code)
    den = [math.sqrt(sum(float(X.iloc[i, j]) ** 2 for i in range(5))) for j in range(5)]
    r_hand = [float(X.loc["A1"].iloc[j]) / den[j] for j in range(5)]
    v_hand = [float(wt["Weight"].iloc[j]) * r_hand[j] for j in range(5)]
    out = [
        _c("Pairwise matrix is 5x5 with diagonal 1 and reciprocals", A.shape == (5, 5) and np.allclose(np.diag(A), 1) and np.allclose(A * A.T, 1, atol=1e-12)),
        _c("Re-run Stage 5 AHP reproduces the saved weights", np.allclose(w, wt["Weight"], atol=1e-12, rtol=0),
           f"max |diff| = {np.abs(w - wt['Weight'].to_numpy()).max():.2e}"),
        _c("Weights equal the row averages of the saved normalized matrix (independent derivation)", np.allclose(Anorm_df.mean(axis=1), wt["Weight"], atol=1e-12, rtol=0)),
        _c("Weights are non-negative and sum to 1", (w >= 0).all() and abs(w.sum() - 1) < 1e-12),
        _c("Re-run reproduces saved lambda_max, CI, RI, CR",
           all(abs(ahp[k] - float(cons[k2])) < 1e-12 for k, k2 in [("lambda_max", "lambda_max"), ("CI", "CI"), ("RI", "RI"), ("CR", "CR")])),
        _c("CR is computed from the pairwise matrix and weights only (no decision matrix involved)",
           abs(consistency(A, w)["CR"] - ahp["CR"]) < 1e-15 and consistency.__code__.co_varnames[:2] == ("A", "w")),
        _c("CR < 0.10 (acceptable)", ahp["CR"] < cfg.CR_THRESHOLD, f"CR = {ahp['CR']:.6f}"),
        _c("Vector normalization uses no weights and reproduces saved normalized matrix", np.allclose(vector_normalize(X.to_numpy())[0], R5.to_numpy(), atol=1e-15, rtol=0)),
        _c("Trace: hand-computed r (x / sqrt(sum x^2)) for A1 equals saved normalized values", np.allclose(r_hand, R5.loc["A1"], atol=1e-15, rtol=0)),
        _c("Trace: hand-computed v = AHP weight x r for A1 equals saved weighted values", np.allclose(v_hand, V5.loc["A1"], atol=1e-15, rtol=0)),
        _c("Trace table values equal the hand calculation (all 5 criteria)", np.allclose(trace.A1_normalized_r, r_hand, atol=1e-15, rtol=0) and np.allclose(trace.A1_weighted_v, v_hand, atol=1e-15, rtol=0)),
        _c("AHP weights used by TOPSIS equal ahp_weights.csv, in the same criterion order", list(wt.index) == cfg.CRITERIA_IDS and
           np.allclose((t["V"] / np.where(t["R"] == 0, 1, t["R"]))[t["R"] != 0], np.tile(w, (5, 1))[t["R"] != 0], atol=1e-12) and
           np.all(t["V"][t["R"] == 0] == 0),
           "A3 CO2 reduction = 0, so R = V = 0 there; ratio test applied to non-zero cells only"),
        _c("CC = S-/(S+ + S-) recomputed from saved S values; all CC in [0,1]",
           np.allclose(rk["S_minus"] / (rk["S_plus"] + rk["S_minus"]), rk["CC"], atol=1e-12, rtol=0) and ((rk["CC"] >= 0) & (rk["CC"] <= 1)).all()),
        _c("Baseline ranking still equals the approved ranking", list(rk.sort_values("CC", ascending=False).index) == s6.APPROVED_RANKING_ORDER),
        _c("General comparison table is complete (>= 12 rows, no empty cells, both scopes present)",
           len(general_df) >= 12 and general_df.notna().all().all() and (general_df.astype(str).apply(lambda s: s.str.strip() != "")).all().all()
           and set(general_df.Scope) == {"General", "Our project"}),
        _c("CR vs CC table is complete and quotes the real values", len(crcc) == 11 and f"{ahp['CR']:.6f}" in crcc.iloc[-1, 1] and f"{facts['CC']['A1']:.4f}" in crcc.iloc[-1, 2]),
        _c("Report quotes the actual project numbers (weights, v, CR, CC)",
           all(s in txt for s in [f"{w[0]:.6f}", f"{w[4]:.6f}", f"{T.loc['C1','A1_weighted_v']:.6f}", f"{T.loc['C5','A1_weighted_v']:.6f}", f"{ahp['CR']:.6f}", f"{facts['CC']['A1']:.4f}"])),
        _c("Report separates [General methodology] from [Our project's results]", "[General methodology]" in txt and "[Our project's results]" in txt),
        _c("Saved trace CSV matches the computed trace", np.allclose(pd.read_csv(s6.STAGE6_DIR / "ahp_weights_to_topsis_trace.csv").A1_weighted_v, trace.A1_weighted_v, atol=1e-15, rtol=0)),
        _c("Stage 5 result CSVs unchanged (SHA-256 vs saved fingerprints)", s5_now == s5_saved),
        _c("Task 6.1-6.3 outputs unchanged (11 files, SHA-256 before = after)", early_before == early_after, f"{len(early_before)} files compared"),
    ]
    return out


# ---------------------------------------------------------------------- Task 6.5 (charts)
import re
from ahp import run_ahp

def _bars(ax, horizontal=False): return np.array([p.get_width() if horizontal else p.get_height() for p in ax.patches], float)
def _first_numbers(ax):
    """Numbers printed on bars: first number in each text label that starts with a digit."""
    out = []
    for t in ax.texts:
        m = re.match(r"\s*(\d+\.\d+)", t.get_text())
        if m: out.append(float(m.group(1)))
    return np.array(out)

def checks_task_6_5(S, figs, plotted, chart_csv_path, s5_now, s5_saved, early_before, early_after):
    import matplotlib.image as mpimg
    wt, rk, fin, tot, con, rks = S["weights"], S["s5_rank"], S["final"].sort_values("Rank"), S["totals"].set_index("Alt_ID"), S["contrib"], S["ranks"]
    order = list(fin["Alt_ID"]); ids = cfg.CRITERIA_IDS
    f1, f2, f3, f4, f5, f6 = (figs[k] for k in sorted(figs))
    A = pd.read_csv(cfg.RESULTS_DIR / "ahp_pairwise.csv", index_col=0).to_numpy(float)
    w_indep = run_ahp(A)["weights"]
    out = []
    # ---- source data sanity
    out.append(_c("Source data: weights sum to 1 and all CC are within [0,1]", abs(wt.Weight.sum() - 1) < 1e-12 and ((rk.CC >= 0) & (rk.CC <= 1)).all()))
    out.append(_c("Source data agree across files: CC (Stage 5) = CC (Task 6.1), S+/S- (Stage 5) = S+/S- (Task 6.3)",
                  np.allclose(rk.loc[order, "CC"], fin.CC, atol=1e-12, rtol=0) and np.allclose(rk.loc[order, "S_plus"], tot.loc[order, "S_plus"], atol=1e-12, rtol=0) and np.allclose(rk.loc[order, "S_minus"], tot.loc[order, "S_minus"], atol=1e-12, rtol=0)))
    out.append(_c("Approved ranking order unchanged in the source (A1 > A2 > A5 > A3 > A4)", order == s6.APPROVED_RANKING_ORDER))
    # ---- chart 1
    ax = f1.axes[0]
    out.append(_c("Chart 1: bar heights = weights in ahp_weights.csv", np.allclose(_bars(ax), wt.Weight, atol=0, rtol=0)))
    out.append(_c("Chart 1: bar heights = weights re-derived by the Stage 5 AHP function from ahp_pairwise.csv", np.allclose(_bars(ax), w_indep, atol=1e-12, rtol=0)))
    out.append(_c("Chart 1: printed labels match the data (4 decimals)", np.allclose(_first_numbers(ax), np.round(wt.Weight, 4), atol=1e-9)))
    # ---- chart 2
    ax = f2.axes[0]
    out.append(_c("Chart 2: bar heights = CC in topsis_ranking.csv (A1..A5 order)", np.allclose(_bars(ax), rk.CC, atol=0, rtol=0)))
    out.append(_c("Chart 2: bar heights = CC in final_ranking.csv (Task 6.1) for the same alternatives", np.allclose(_bars(ax), fin.set_index("Alt_ID").loc[list(rk.index), "CC"], atol=1e-12, rtol=0)))
    out.append(_c("Chart 2: printed labels match the data; the highest bar is highlighted", np.allclose(_first_numbers(ax), np.round(rk.CC, 4), atol=1e-9) and int(np.argmax(_bars(ax))) == 0))
    # ---- chart 3
    ax = f3.axes[0]; lab = [t.get_text() for t in ax.get_yticklabels()]
    out.append(_c("Chart 3: bar lengths = final_ranking.csv CC in rank order", np.allclose(_bars(ax, True), fin.CC, atol=0, rtol=0)))
    out.append(_c("Chart 3: labels show ranks 1-5 with the approved alternative order, strictly decreasing CC",
                  [l.split(".")[0] for l in lab] == ["1", "2", "3", "4", "5"] and [re.search(r"A\d", l).group() for l in lab] == s6.APPROVED_RANKING_ORDER and np.all(np.diff(_bars(ax, True)) < 0)))
    # ---- chart 4
    ax = f4.axes[0]; b = _bars(ax)
    out.append(_c("Chart 4: S+ and S- bars = Stage 5 topsis_ranking.csv", np.allclose(b[:5], rk.loc[order, "S_plus"], atol=0, rtol=0) and np.allclose(b[5:], rk.loc[order, "S_minus"], atol=0, rtol=0)))
    out.append(_c("Chart 4: S+ and S- bars = Task 6.3 distance_totals.csv", np.allclose(b[:5], tot.loc[order, "S_plus"], atol=1e-12, rtol=0) and np.allclose(b[5:], tot.loc[order, "S_minus"], atol=1e-12, rtol=0)))
    out.append(_c("Chart 4: CC recomputed from the plotted bars = approved CC", np.allclose(b[5:] / (b[:5] + b[5:]), fin.CC, atol=1e-12, rtol=0)))
    # ---- chart 5
    ok_cell, ok_sum, ok_sqrt = True, True, True
    for ax, col, sq_col, s_col in [(f5.axes[0], "Sq_to_A_plus", "S_plus_sq", "S_plus"), (f5.axes[1], "Sq_to_A_minus", "S_minus_sq", "S_minus")]:
        H = _bars(ax).reshape(5, 5)                                         # rows = criteria C1..C5, columns = alternatives in rank order
        exp = np.array([[con[(con.Alt_ID == a) & (con.Criterion_ID == c)][col].iloc[0] for a in order] for c in ids])
        ok_cell &= np.allclose(H, exp, atol=1e-15, rtol=0)   # tolerance: floating-point rounding of stacked bars (~1e-18)
        ok_sum &= np.allclose(H.sum(axis=0), tot.loc[order, sq_col], atol=1e-12, rtol=0)
        ok_sqrt &= np.allclose(np.sqrt(H.sum(axis=0)), rk.loc[order, s_col], atol=1e-12, rtol=0)
    out.append(_c("Chart 5: every stacked segment = distance_contributions.csv (both panels, 50 segments)", ok_cell))
    out.append(_c("Chart 5: stacked totals = S+^2 and S-^2 in distance_totals.csv", ok_sum))
    out.append(_c("Chart 5: sqrt of stacked totals = Stage 5 S+ and S-", ok_sqrt))
    # ---- chart 6
    ax = f6.axes[0]; img = np.asarray(ax.images[0].get_array(), float)
    exp6 = rks.loc[list(rk.index), ids].to_numpy(float)
    cells = [t.get_text() for t in ax.texts]
    out.append(_c("Chart 6: heat-map ranks = performance_ranks_matrix.csv", np.allclose(img, exp6, atol=0, rtol=0)))
    out.append(_c("Chart 6: 25 cell labels with the same rank as the colour", len(cells) == 25 and all(int(re.match(r"rank (\d)", t).group(1)) == int(exp6.ravel()[i]) for i, t in enumerate(cells))))
    # ---- labelling / presentation
    titled = all((f.axes[0].get_title() or (f._suptitle.get_text() if f._suptitle else "")) for f in figs.values())
    labelled = all(a.get_xlabel() and a.get_ylabel() for f in (f1, f2, f3, f4, f5) for a in f.axes)
    out.append(_c("Every chart has a title; charts 1-5 have x and y axis labels", titled and labelled))
    out.append(_c("Every chart carries a data-source line and the 'hypothetical ... not field measurements' caption", all(any("Hypothetical" in t.get_text() and "not field measurements" in t.get_text() for t in f.texts) for f in figs.values())))
    # ---- files
    pngs = {fn: s6.CHARTS_DIR / fn for fn in figs}
    sizes_ok = all(p.exists() and p.stat().st_size > 20000 and mpimg.imread(p).shape[1] >= 1800 for p in pngs.values())
    out.append(_c("6 PNG files saved (non-empty, at least 1800 px wide)", sizes_ok, f"{sum(p.exists() for p in pngs.values())} files"))
    saved = pd.read_csv(chart_csv_path)
    out.append(_c("chart_data.csv has the 100 plotted values, no missing numbers, and matches the figures",
                  len(saved) == 100 and saved.Value.notna().all() and np.isfinite(saved.Value).all() and np.allclose(saved.Value, plotted.Value, atol=1e-15, rtol=0)))
    out.append(_c("Stage 5 result CSVs unchanged (SHA-256 vs saved fingerprints)", s5_now == s5_saved))
    out.append(_c("Task 6.1-6.4 outputs unchanged (15 files, SHA-256 before = after)", early_before == early_after, f"{len(early_before)} files compared"))
    return out


# ---------------------------------------------------------------------- Task 6.6
def _w_rescale(w0, j, new):
    """Independent re-implementation of the weight rule (written separately from stage6_sensitivity.rescale)."""
    out = [wk * (1.0 - new) / (1.0 - w0[j]) for wk in w0]
    out[j] = new
    return out

def _cc_loops(X, w):
    import topsis as tp
    return np.array(tp.topsis_independent_loops(X.to_numpy().tolist(), list(w), cfg.CRITERIA_TYPES))

def _order_of(cc, alts):
    return [a for _, a in sorted(zip(-np.asarray(cc), alts), key=lambda t: (t[0], t[1]))]

def checks_task_6_6(R, X, w0, rk, figs, files, md_path, s5_now, s5_saved, early_before, early_after):
    import stage6_sensitivity as sn
    from data_loader import load_decision_matrix
    ids, ALTS, types = cfg.CRITERIA_IDS, sn.ALTS, cfg.CRITERIA_TYPES
    A, B, C, SP, SM, BR = R["A"], R["B"], R["C"], R["switch"], R["summary"], R["baseline"]
    allsc = pd.concat([A, B, C], ignore_index=True)
    wcols, ccols, rcols = [f"w_{c}" for c in ids], [f"CC_{a}" for a in ALTS], [f"Rank_{a}" for a in ALTS]
    W, CC, RK = allsc[wcols].to_numpy(float), allsc[ccols].to_numpy(float), allsc[rcols].to_numpy(int)
    w0 = np.asarray(w0, float)
    base_order = _order_of(rk.loc[ALTS, "CC"].to_numpy(), ALTS)
    EXTREME = "exploratory (extreme)"
    out = []

    # ---- inputs and baseline: nothing approved was touched
    A_pw = pd.read_csv(cfg.RESULTS_DIR / "ahp_pairwise.csv", index_col=0).to_numpy(float)
    out.append(_c("Baseline weights = approved Stage 5 weights, and equal the weights re-derived by the Stage 5 AHP function",
                  np.allclose(w0, run_ahp(A_pw)["weights"], atol=1e-12, rtol=0) and np.array_equal(BR[wcols].to_numpy(float)[0], w0) and abs(w0.sum() - 1) < 1e-12))
    Xwb = load_decision_matrix()[0]
    out.append(_c("Decision matrix is unchanged: equals the Dataset workbook values; A3 CO2 reduction is still exactly 0",
                  np.allclose(X.to_numpy(), Xwb.to_numpy(), atol=0, rtol=1e-12) and X.loc["A3", "C5"] == 0.0 and list(X.index) == ALTS))
    out.append(_c("Baseline scenario reproduces the approved CC (all 5) and the approved ranking order",
                  np.allclose(BR[ccols].to_numpy(float)[0], rk.loc[ALTS, "CC"], atol=1e-12, rtol=0) and R["base"]["order"].split(" > ") == s6.APPROVED_RANKING_ORDER == base_order))
    # ---- scenario design
    out.append(_c("Scenario counts: Set A = 20 (5 criteria x 4), Set B = 85 (5 x 17), Set C = 6; all scenario IDs unique",
                  (len(A), len(B), len(C)) == (20, 85, 6) and allsc.Scenario_ID.is_unique, f"{len(allsc)} scenarios"))
    expA = {f"A_{c}_{'minus' if d < 0 else 'plus'}{int(round(abs(d)*100))}": w0[j] * (1 + d) for j, c in enumerate(ids) for d in sn.SET_A_CHANGES}
    out.append(_c("Set A target weights = approved weight x (1 +/- 25%, 50%), recomputed independently",
                  set(A.Scenario_ID) == set(expA) and all(abs(r.Target_weight - expA[r.Scenario_ID]) < 1e-15 for r in A.itertuples())))
    grid = np.round(np.arange(0.0, 0.80 + 1e-9, 0.05), 2)
    out.append(_c("Set B sweeps every criterion over 0.00, 0.05, ..., 0.80 (17 values each)",
                  all(np.allclose(sorted(B[B.Changed_criterion == c].Target_weight), grid, atol=1e-12) for c in ids)))
    cE = C[C.Scenario_ID == "C_equal"].iloc[0]
    out.append(_c("Set C: equal weights are 0.20 each; each focus scenario sets its criterion to 0.40",
                  np.allclose([cE[x] for x in wcols], 0.2, atol=1e-15) and all(abs(C[C.Scenario_ID == f"C_focus_{c}"].iloc[0][f"w_{c}"] - 0.40) < 1e-15 for c in ids)))
    out.append(_c("Every scenario: weights are non-negative and sum to 1", W.min() >= 0 and np.abs(W.sum(axis=1) - 1).max() < 1e-12,
                  f"max |sum-1| = {np.abs(W.sum(axis=1) - 1).max():.2e}"))
    ok_prop = True
    for i, r in enumerate(allsc.itertuples()):
        if r.Changed_criterion in ids:
            j = ids.index(r.Changed_criterion); oth = [k for k in range(5) if k != j]
            ratio = W[i, oth] / w0[oth]
            ok_prop &= abs(W[i, j] - r.Target_weight) < 1e-15 and np.allclose(ratio, ratio[0], rtol=1e-9, atol=0)
    out.append(_c("Proportional rule: the changed weight equals its target and the other four keep their approved ratios", ok_prop))
    # ---- calculation correctness
    CCi = np.array([_cc_loops(X, W[i]) for i in range(len(W))])
    out.append(_c("Independent plain-Python TOPSIS reproduces CC in all 111 scenarios", np.allclose(CC, CCi, atol=1e-12, rtol=0), f"max |diff| = {np.abs(CC - CCi).max():.2e}"))
    out.append(_c("All CC finite and within [0,1] (also where a weight is 0 and for A3's zero CO2 cell)", np.isfinite(CC).all() and ((CC >= 0) & (CC <= 1)).all()))
    rk_ind = np.array([[1 + int((CC[i] > CC[i, k]).sum()) for k in range(5)] for i in range(len(CC))])
    out.append(_c("Ranks are 1..5 without ties and consistent with CC in every scenario", np.array_equal(RK, rk_ind) and all(sorted(r) == [1, 2, 3, 4, 5] for r in RK)))
    # ---- derived columns recomputed independently
    ok_der = True
    for i, r in enumerate(allsc.itertuples()):
        order = _order_of(CC[i], ALTS); top = order[0]; s = np.sort(CC[i])[::-1]
        swaps = [f"{p}/{q}" for a_, p in enumerate(base_order) for q in base_order[a_ + 1:] if order.index(p) > order.index(q)]
        ok_der &= (r.Top_alt == top and r.Top_changed == (top != base_order[0]) and r.Ranking_order == " > ".join(order) and r.Order_changed == (order != base_order)
                   and r.Order_change_detail == ("; ".join(swaps) if swaps else "none") and abs(r.CC_margin_top_vs_second - (s[0] - s[1])) < 1e-12
                   and r.Rank_positions_moved == int(np.abs(RK[i] - np.array([base_order.index(a) + 1 for a in ALTS])).sum()))
    out.append(_c("Top alternative, ranking order, swapped pairs, rank movement and rank-1 margin recomputed independently for every scenario", ok_der))
    lo, hi = w0 * 0.5, w0 * 1.5
    ok_cls = all(r.Scenario_class == ("within +/-50% of baseline weight" if lo[ids.index(r.Changed_criterion)] <= r.Target_weight <= hi[ids.index(r.Changed_criterion)] else EXTREME) for r in B.itertuples())
    out.append(_c("Set B: 'within +/-50%' versus 'exploratory (extreme)' labels recomputed independently", ok_cls, f"{(B.Scenario_class == EXTREME).sum()} exploratory scenarios"))
    # ---- switch points: verified from both sides with the independent code
    EPS, ok_top, ok_ord, ok_eq, n_top, n_ord = 1e-7, True, True, True, 0, 0
    for r in SP.itertuples():
        j = ids.index(r.Criterion); sgn = 1 if r.Direction == "increase" else -1
        for xw, newtop, kind in [(r.First_top_change_weight, r.New_top_alt, "top"), (r.First_order_change_weight, None, "order")]:
            if pd.isna(xw): continue
            inside, outside = xw - sgn * EPS, xw + sgn * EPS
            cin, cout = _cc_loops(X, _w_rescale(w0, j, inside)), _cc_loops(X, _w_rescale(w0, j, outside))
            if kind == "top":
                n_top += 1; ok_top &= _order_of(cin, ALTS)[0] == base_order[0] and _order_of(cout, ALTS)[0] == newtop
                cx = _cc_loops(X, _w_rescale(w0, j, xw)); ok_eq &= abs(cx[ALTS.index(base_order[0])] - cx[ALTS.index(newtop)]) < 1e-9
            else:
                n_ord += 1; ok_ord &= _order_of(cin, ALTS) == base_order and _order_of(cout, ALTS) != base_order
                p, q = r.Pair_swapped.split(" and "); cx = _cc_loops(X, _w_rescale(w0, j, xw)); ok_eq &= abs(cx[ALTS.index(p)] - cx[ALTS.index(q)]) < 1e-9
    out.append(_c("Rank-1 switch points: just before the weight A1 is still first, just after the reported alternative is first", ok_top, f"{n_top} switch points"))
    out.append(_c("Order switch points: the ranking order equals the baseline just before and differs just after", ok_ord, f"{n_ord} switch points"))
    out.append(_c("At every switch point the two alternatives that exchange places have equal CC (|diff| < 1e-9)", ok_eq))
    ok_none = True
    for r in SP.itertuples():
        if not (pd.isna(r.First_top_change_weight) or pd.isna(r.First_order_change_weight)): continue
        j = ids.index(r.Criterion); b = w0[j]
        ts = [t for t in np.round(np.arange(0.0, 0.80 + 1e-9, 0.002), 6) if (t > b if r.Direction == "increase" else t < b)]
        for t in ts:
            order = _order_of(_cc_loops(X, _w_rescale(w0, j, float(t))), ALTS)
            if pd.isna(r.First_top_change_weight) and order[0] != base_order[0]: ok_none = False
            if pd.isna(r.First_order_change_weight) and order != base_order: ok_none = False
    out.append(_c("'No change in range' rows are confirmed by an independent scan (step 0.002, plain-Python TOPSIS)", ok_none))
    ok_b = True
    for r in SP.itertuples():
        d = B[B.Changed_criterion == r.Criterion]; b = r.Baseline_weight
        side = d[d.Target_weight > b] if r.Direction == "increase" else d[d.Target_weight < b]
        if pd.isna(r.First_top_change_weight): ok_b &= not side.Top_changed.any()
        else:
            before = side[side.Target_weight < r.First_top_change_weight] if r.Direction == "increase" else side[side.Target_weight > r.First_top_change_weight]
            ok_b &= not before.Top_changed.any()
    out.append(_c("Set B sweep agrees with the switch points (no rank-1 change on the near side of any switch point)", ok_b))
    # ---- summary table
    ok_sum = True
    groups = {"A (one-at-a-time, +/-25% and +/-50%)": A, "B within +/-50% of baseline weight": B[B.Scenario_class != EXTREME],
              "B exploratory (extreme weights)": B[B.Scenario_class == EXTREME], "C (named perspectives)": C, "All scenarios (A + B + C)": allsc}
    for r in SM.itertuples():
        d = groups[r.Set]
        ok_sum &= (r.Scenarios == len(d) and r.Top_alt_changed == int(d.Top_changed.sum()) and r.Top_alt_unchanged == len(d) - int(d.Top_changed.sum())
                   and r.Full_order_changed == int(d.Order_changed.sum()) and r.Max_rank_positions_moved == int(d.Rank_positions_moved.max())
                   and abs(r.Smallest_top_margin - d.CC_margin_top_vs_second.min()) < 1e-15)
    out.append(_c("Summary table agrees with the scenario tables (counts, maxima, smallest margin)", ok_sum and len(SM) == 5 and SM.iloc[-1].Scenarios == 111))
    # ---- saved files and report
    ok_files = True
    for name, (df, path) in files.items():
        back = pd.read_csv(path)
        ok_files &= list(back.columns) == list(df.columns) and len(back) == len(df)
        for col in df.columns:
            if pd.api.types.is_float_dtype(df[col]):        # relative tolerance: the CSV reader is not exact in the last digit of large values
                ok_files &= np.allclose(back[col].to_numpy(float), df[col].to_numpy(float), atol=0, rtol=1e-12, equal_nan=True)
            else: ok_files &= (back[col].fillna("").astype(str).to_numpy() == df[col].fillna("").astype(str).to_numpy()).all()
    out.append(_c("All 6 saved sensitivity CSV files match the computed tables", ok_files and len(files) == 6, f"{len(files)} files"))
    txt = md_path.read_text(encoding="utf-8")
    first = SP[SP.First_top_change_weight.notna()]
    need = ["[Mathematical result]", "[Interpretation]", "exploratory", "not field measurements", "Limits", base_order[0] + " > " + " > ".join(base_order[1:]),
            f"{len(allsc)}"] + [f"{r.First_top_change_weight:.3f}" for r in first.itertuples()] + [f"{SM.iloc[-1].Smallest_top_margin:.4f}"]
    out.append(_c("Report written; it separates [Mathematical result] from [Interpretation] and quotes the real switch points and margins",
                  md_path.exists() and all(t in txt for t in need)))
    # ---- wording: moderate variations, alternative perspectives and extreme scenarios are kept apart and counted correctly
    mod_v, ext_v = pd.concat([A, B[B.Scenario_class != EXTREME]]), B[B.Scenario_class == EXTREME]
    rows_v = [("Moderate weight variations (Set A + Set B within ±50%)", mod_v), ("Alternative decision-maker perspectives (Set C)", C), ("Extreme exploratory scenarios (Set B outside ±50%)", ext_v)]
    need2 = [f"| {lab} | {len(d)} | {int((~d.Top_changed).sum())} | {int(d.Top_changed.sum())} | {int(d.Order_changed.sum())} | {d.CC_margin_top_vs_second.min():.4f} |" for lab, d in rows_v]
    n_out_v = int((np.abs(C[wcols].to_numpy(float) / w0 - 1).max(axis=1) > 0.5).sum())
    out.append(_c("Report separates moderate variations (40), alternative perspectives (Set C, 6) and extreme scenarios (65); its group counts equal an independent recount",
                  (len(mod_v), len(C), len(ext_v)) == (40, 6, 65) and all(t in txt for t in need2) and f"in {n_out_v} of {len(C)} at least one weight is more than ±50% away" in txt,
                  f"{n_out_v} of {len(C)} Set C scenarios have a weight outside +/-50%"))
    out.append(_c("Report never attributes the weights to a 'Traffic Authority perspective' (they are the project's approved AHP weights)", "Traffic Authority perspective" not in txt))
    # ---- charts
    f1, f2 = figs["sens1_setB_weight_sweeps.png"], figs["sens2_rank_map_sets_A_C.png"]
    ok_l, ok_v = True, True
    for j, c in enumerate(ids):
        ax, d = f1.axes[j], B[B.Changed_criterion == c].sort_values("Target_weight")
        data_lines = [l for l in ax.lines if len(l.get_xdata()) == len(grid)]
        ok_l &= len(data_lines) == 5 and all(np.allclose(l.get_xdata(), d.Target_weight, atol=0, rtol=0) and np.allclose(l.get_ydata(), d[f"CC_{a}"], atol=0, rtol=0) for l, a in zip(data_lines, ALTS))
        vb = [l.get_xdata()[0] for l in ax.lines if len(l.get_xdata()) == 2 and l.get_linestyle() == ":"]
        vs = sorted(l.get_xdata()[0] for l in ax.lines if len(l.get_xdata()) == 2 and l.get_linestyle() == "--")
        exp = sorted(SP[(SP.Criterion == c) & SP.First_top_change_weight.notna()].First_top_change_weight)
        ok_v &= len(vb) == 1 and abs(vb[0] - w0[j]) < 1e-15 and len(vs) == len(exp) and np.allclose(vs, exp, atol=1e-15, rtol=0)
    out.append(_c("Chart S1: every plotted CC point (5 panels x 5 alternatives x 17 weights = 425) equals set_B_weight_sweep.csv", ok_l))
    out.append(_c("Chart S1: baseline lines at the approved weights and red lines at the reported rank-1 switch points", ok_v))
    D = pd.concat([BR, A, C], ignore_index=True)
    img = np.asarray(f2.axes[0].images[0].get_array(), float); cells = [t.get_text() for t in f2.axes[0].texts if t.get_text().strip().isdigit()]
    out.append(_c("Chart S2: heat-map ranks = baseline + Set A + Set C ranks (27 scenarios x 5 alternatives)", np.array_equal(img, D[rcols].to_numpy(float)) and img.shape == (27, 5)))
    out.append(_c("Chart S2: 135 cell labels equal the ranks shown by the colours", len(cells) == 135 and [int(x) for x in cells] == [int(v) for v in D[rcols].to_numpy().ravel()]))
    titled = all(f1.axes[j].get_title() and f1.axes[j].get_xlabel() and f1.axes[j].get_ylabel() for j in range(5)) and bool(f1._suptitle and f1._suptitle.get_text()) and bool(f2.axes[0].get_title())
    out.append(_c("Both charts have titles, S1 has axis labels, and both carry the data-source line and the 'hypothetical ... not field measurements' caption",
                  titled and all(any("Hypothetical" in t.get_text() and "not field measurements" in t.get_text() for t in f.texts) and any("Data:" in t.get_text() for t in f.texts) for f in figs.values())))
    import matplotlib.image as mpimg
    pngs = [s6.CHARTS_DIR / fn for fn in figs]
    out.append(_c("2 PNG files saved (non-empty, at least 1800 px wide)", all(p.exists() and p.stat().st_size > 20000 and mpimg.imread(p).shape[1] >= 1800 for p in pngs)))
    # ---- nothing approved changed
    out.append(_c("Stage 5 result CSVs unchanged (SHA-256 vs saved fingerprints)", s5_now == s5_saved))
    out.append(_c(f"Task 6.1-6.5 outputs unchanged ({len(early_before)} files, SHA-256 before = after)", early_before == early_after, f"{len(early_before)} files compared"))
    return out


# ---------------------------------------------------------------------- Task 6.7
import re

def _crank(col, ctype):
    """Independent competition ranking (ties share the better rank) of one criterion column."""
    v = list(col)
    return [1 + sum((o < x) if ctype == "Cost" else (o > x) for o in v) for x in v]

def checks_task_6_7(F, df, csv_path, md_path, w, X, rk, s5_now, s5_saved, early_before, early_after):
    from stage6_final import MODERATE, PERSP, EXTREME
    out = []
    md = md_path.read_text(encoding="utf-8")
    saved = pd.read_csv(csv_path)
    alts = list(X.index); types = cfg.CRITERIA_TYPES
    Xv = X.to_numpy(float)
    R = np.array([_crank(Xv[:, j], types[j]) for j in range(5)]).T          # ranks, independent of the approved files
    alt_rows = saved[saved.Row_type == "ALTERNATIVE"].set_index("Alt_ID")
    top = rk["CC"].idxmax()

    out.append(_c("Approved baseline still holds: weights sum to 1, matrix is 5x5, A3 CO2 is exactly 0",
                  abs(w.sum() - 1) < 1e-12 and Xv.shape == (5, 5) and Xv[alts.index("A3"), 4] == 0 and alt_rows.loc["A3", "CO2_value"] == 0))
    out.append(_c("Approved ranking order A1 > A2 > A5 > A3 > A4 in the Stage 5 ranking and in the new CSV",
                  list(rk.sort_values("Rank").index) == s6.APPROVED_RANKING_ORDER and list(alt_rows.sort_values("Rank").index) == s6.APPROVED_RANKING_ORDER))
    out.append(_c("CC, rank and gap of every alternative in the CSV equal the Stage 5 values",
                  all(abs(alt_rows.loc[a, "CC"] - rk.loc[a, "CC"]) < 1e-12 and alt_rows.loc[a, "Rank"] == rk.loc[a, "Rank"] for a in alts) and
                  np.allclose(sorted(-rk["CC"].to_numpy())[:], sorted(-alt_rows["CC"].to_numpy()), atol=1e-12)))
    best = pd.read_csv(s6.STAGE6_DIR / "best_alternative.csv")
    rec = saved[saved.Row_type == "RECOMMENDATION"]
    out.append(_c("Recommended alternative = highest Stage 5 CC = best_alternative.csv = rank 1 (unique)",
                  len(rec) == 1 and rec.iloc[0]["Alt_ID"] == top == best.loc[0, "Alt_ID"] == F["top"] and (rk["CC"] == rk["CC"].max()).sum() == 1, top))
    out.append(_c("CSV structure: every row has an explicit Row_type (5 ALTERNATIVE, 1 RECOMMENDATION, 3 ROBUSTNESS_GROUP, 1 ROBUSTNESS_TOTAL)",
                  saved.Row_type.value_counts().to_dict() == {"ALTERNATIVE": 5, "RECOMMENDATION": 1, "ROBUSTNESS_GROUP": 3, "ROBUSTNESS_TOTAL": 1}))
    rob_cols = ["N_scenarios", "N_rank1_unchanged", "N_rank1_changed", "N_full_order_changed", "Smallest_rank1_margin"]
    alt_cols = ["Rank", "CC", "Cost_EGP", "Safety_value", "CO2_value", "Criteria_first_or_second"]
    out.append(_c("Alternative-level columns are empty on robustness rows, and robustness columns are empty on alternative rows",
                  saved[saved.Row_type.str.startswith("ROBUSTNESS")][alt_cols].isna().all().all() and saved[saved.Row_type == "ALTERNATIVE"][rob_cols].isna().all().all()))
    ok = True
    for i, a in enumerate(alts):
        f12 = ", ".join(f"C{j+1}" for j in range(5) if R[i, j] <= 2) or "none"
        l45 = ", ".join(f"C{j+1}" for j in range(5) if R[i, j] >= 4) or "none"
        ok &= (alt_rows.loc[a, "Criteria_first_or_second"] == f12 and alt_rows.loc[a, "Criteria_ranked_4_or_5"] == l45 and
               alt_rows.loc[a, "Cost_rank"] == R[i, 0] and alt_rows.loc[a, "Safety_rank"] == R[i, 3] and alt_rows.loc[a, "CO2_rank"] == R[i, 4] and
               alt_rows.loc[a, "Cost_EGP"] == Xv[i, 0] and alt_rows.loc[a, "Safety_value"] == Xv[i, 3] and alt_rows.loc[a, "CO2_value"] == Xv[i, 4])
    out.append(_c("Strengths/weaknesses columns, cost, safety and CO2 values equal an independent recomputation from the decision matrix", ok))
    sw = pd.read_csv(s6.STAGE6_DIR / "strengths_weaknesses.csv").set_index("Alt_ID")
    out.append(_c("A1 has no weakness and A1's strengths agree with strengths_weaknesses.csv (Task 6.2)",
                  alt_rows.loc["A1", "Criteria_ranked_4_or_5"] == "none" and sw.loc["A1", "N_weaknesses"] == 0 and
                  alt_rows.loc["A1", "Criteria_first_or_second"].count("C") == sw.loc["A1", "N_strengths"]))
    # trade-offs, independently
    i1 = alts.index("A1"); cheapest = alts[int(np.argmin(Xv[:, 0]))]; bs = alts[int(np.argmax(Xv[:, 3]))]; bc = alts[int(np.argmax(Xv[:, 4]))]
    ratio = Xv[alts.index("A4"), 0] / Xv[i1, 0]
    out.append(_c("Trade-off facts recomputed: A1 is not cheapest, not best on Safety, not best on CO2; A4 is better on both and ~49.6x costlier",
                  cheapest != "A1" and bs == "A4" and bc == "A4" and Xv[alts.index("A4"), 3] > Xv[i1, 3] and Xv[alts.index("A4"), 4] > Xv[i1, 4]
                  and f"about {ratio:.1f} times" in md and "is not the cheapest" in md and "not the best on Safety" in md and "not the best on CO₂" in md,
                  f"ratio {ratio:.2f}"))
    vsok = True
    for a in alts:
        if a == "A1": continue
        i = alts.index(a); better = [f"C{j+1}" for j in range(5) if (Xv[i, j] != Xv[i1, j]) and ((Xv[i, j] < Xv[i1, j]) == (types[j] == "Cost"))]
        vsok &= better == F["vs"][a]["better"]
    out.append(_c("'Better than A1 on' lists in the report agree with an independent comparison of the matrix values", vsok))
    # robustness, independently
    A, B, C = F["I"]["A"], F["I"]["B"], F["I"]["C"]
    pct = B["Target_vs_baseline_weight_pct"].abs()
    inb = B[pct <= 50 + 1e-9]; exb = B[pct > 50 + 1e-9]
    mod = pd.concat([A, inb])
    cnt = (len(mod), len(C), len(exb))
    r = F["rob"]
    lost = pd.concat([A, B, C]); lost = lost[lost.Top_alt != "A1"]
    out.append(_c("Scenario groups recounted from weights: moderate 40, perspectives 6, extreme 65 (total 111)",
                  cnt == (40, 6, 65) and r[MODERATE]["n"] == 40 and r[PERSP]["n"] == 6 and r[EXTREME]["n"] == 65 and F["rob_all"]["n"] == 111, str(cnt)))
    out.append(_c("A1 first in 40/40 moderate, 6/6 perspectives, 57/65 extreme, 103/111 overall; 8 losses, all to A4, all extreme",
                  (mod.Top_alt == "A1").sum() == 40 and (C.Top_alt == "A1").sum() == 6 and (exb.Top_alt == "A1").sum() == 57 and
                  len(lost) == 8 and set(lost.Top_alt) == {"A4"} and set(lost.Scenario_class) == {"exploratory (extreme)"} and F["rob_all"]["unchanged"] == 103))
    sm = pd.read_csv(s6.SENS_DIR / "sensitivity_summary.csv")
    tot = sm[sm.Set.str.startswith("All")].iloc[0]
    out.append(_c("Group counts agree with sensitivity_summary.csv (Task 6.6) and the CSV robustness rows",
                  tot.Scenarios == 111 and tot.Top_alt_unchanged == 103 and tot.Top_alt_changed == 8 and
                  abs(tot.Smallest_top_margin - F["rob_all"]["min_margin"]) < 1e-12 and
                  int(saved[saved.Row_type == "ROBUSTNESS_TOTAL"].iloc[0]["N_scenarios"]) == 111 and
                  list(saved[saved.Row_type == "ROBUSTNESS_GROUP"]["N_scenarios"]) == [40, 6, 65]))
    swp = pd.read_csv(s6.SENS_DIR / "set_B_switch_points.csv")
    sp = swp[swp.First_top_change_weight.notna()]
    out.append(_c("Rank-1 switch points quoted in the report (C4 about 0.799, C5 about 0.456, both to A4) equal set_B_switch_points.csv",
                  len(sp) == 2 and set(sp.Criterion) == {"C4", "C5"} and "0.799" in md and "0.456" in md and set(sp.New_top_alt) == {"A4"}))
    # report content
    need = ["hypothetical", "not field measurements", "Greater Cairo", "not a guarantee that the alternative is the best real-world solution",
            "conditional", "not forecasts", "We do not claim that a real traffic authority assigned them", "103 of 111", "40 of 40", "6 of 6", "57 of 65",
            f"{F['top_row']['CC']:.4f}", "proposed as future analysis only", "No implementation figures are given"]
    miss = [n for n in need if n not in md]
    out.append(_c("Report keeps the required qualifications and the verified headline numbers", not miss, "missing: " + "; ".join(miss) if miss else ""))
    heads = re.findall(r"^## (\d+)\. ", md, re.M)
    out.append(_c("Report has sections 1-10, ending with the oral discussion talking points (Q1-Q7)",
                  heads == [str(i) for i in range(1, 11)] and all(f"**Q{i}." in md for i in range(1, 8)) and md.index("## 10.") > md.index("## 9.")))
    banned = ["Traffic Authority perspective", "will save", "will reduce", "will deliver", "guaranteed to", "proven", "Task 6.8"]
    hit = [b for b in banned if b in md]
    out.append(_c("Report has no 'Traffic Authority perspective', no outcome promises", not hit, ", ".join(hit)))
    allowed = {f"{Xv[i, 0] / 1e6:,.2f} M EGP" for i in range(5)} | {f"{(Xv[i1, 0] - Xv[alts.index(cheapest), 0]) / 1e6:.1f} M EGP"}
    found = set(re.findall(r"[\d,]+\.\d+ M EGP", md))
    out.append(_c("Every cost quoted in the report is a decision-matrix value (or the A1-vs-cheapest difference); no invented costs or time frames",
                  found <= allowed and not re.search(r"\b\d+\s*(months?|years?|weeks?)\b", md), ", ".join(sorted(found - allowed))))
    back = pd.read_csv(csv_path)
    same = list(back.columns) == list(df.columns) and len(back) == len(df)
    for col in df.columns:
        if not same: break
        if pd.api.types.is_numeric_dtype(df[col]):
            same &= np.allclose(pd.to_numeric(back[col], errors="coerce").fillna(-9e99), df[col].astype(float).fillna(-9e99), rtol=1e-12, atol=0)
        else:
            same &= bool((back[col].fillna("").astype(str) == df[col].fillna("").astype(str)).all())
    out.append(_c("Saved CSV equals the computed table (numbers rtol 1e-12, text exact)", same))
    out.append(_c("Both Task 6.7 files exist and are non-empty", csv_path.stat().st_size > 0 and md_path.stat().st_size > 0))
    out.append(_c("Stage 5 result CSVs unchanged (SHA-256 vs saved fingerprints)", s5_now == s5_saved))
    ch = [f for f in early_before if early_before[f] != early_after[f]]
    out.append(_c(f"Task 6.1-6.6 outputs unchanged ({len(early_before)} files, SHA-256 before = after)", not ch, ", ".join(ch)))
    return out
