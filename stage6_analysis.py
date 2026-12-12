"""Stage 6 calculations. Task 6.1: extract the best alternative and the final ranking."""
import numpy as np, pandas as pd

def task_6_1_extract(rk):
    """rk = Stage 5 ranking table (index = A1..A5; columns Alternative, S_plus, S_minus, CC, Rank).
    Returns (final_ranking, best_alternative) as DataFrames."""
    best_id = rk["CC"].idxmax()                           # alternative with the highest Closeness Coefficient
    final = rk.sort_values("CC", ascending=False).copy()  # sort by CC, highest first
    final.insert(0, "Alt_ID", final.index)
    final = final.reset_index(drop=True)
    final["Rank"] = np.arange(1, len(final) + 1)          # Rank 1 = highest CC
    # gap to the next alternative below (how clearly each one beats the next)
    final["CC_gap_to_next_rank"] = final["CC"] - final["CC"].shift(-1)
    final = final[["Rank", "Alt_ID", "Alternative", "S_plus", "S_minus", "CC", "CC_gap_to_next_rank"]]

    top, second = final.iloc[0], final.iloc[1]
    best = pd.DataFrame([dict(
        Alt_ID=top["Alt_ID"], Alternative=top["Alternative"], CC=top["CC"],
        S_plus=top["S_plus"], S_minus=top["S_minus"],
        Runner_up_ID=second["Alt_ID"], Runner_up_CC=second["CC"],
        CC_margin_over_runner_up=top["CC"] - second["CC"],
        Selection_rule="Highest TOPSIS Closeness Coefficient (CC = S- / (S+ + S-))")])
    assert best.loc[0, "Alt_ID"] == best_id
    return final, best


# ======================================================================
# Task 6.2 - Analyze results: performance of every alternative on every criterion
# ======================================================================
import config as cfg

STRENGTH_MAX_RANK = 2     # rule: rank 1 or 2 on a criterion  -> Strength
WEAKNESS_MIN_RANK = 4     # rule: rank 4 or 5 on a criterion  -> Weakness (rank 3 = Middle)

def task_6_2_analyze(X, alt_names):
    """X = Stage 5 decision matrix (index A1..A5, columns C1..C5, original units).
    alt_names = dict {Alt_ID: name}.  Direction is respected: Cost -> lower is better, Benefit -> higher is better.
    Returns (long_table, ranks_matrix, strengths_weaknesses)."""
    rows = []
    for j, cid in enumerate(cfg.CRITERIA_IDS):
        col, ctype = X[cid], cfg.CRITERIA_TYPES[j]
        if ctype == "Cost":                                   # lower is better
            rank = col.rank(method="min", ascending=True).astype(int)
            best, worst = col.min(), col.max()
        else:                                                 # Benefit: higher is better
            rank = col.rank(method="min", ascending=False).astype(int)
            best, worst = col.max(), col.min()
        best_alts = ",".join(col.index[col == best]); worst_alts = ",".join(col.index[col == worst])
        for a in X.index:
            v = col[a]
            gap = (v - best) if ctype == "Cost" else (best - v)        # distance from the best value, in original units (>= 0)
            pos = (worst - v) / (worst - best) if ctype == "Cost" else (v - worst) / (best - worst)  # 1 = best, 0 = worst
            r = int(rank[a])
            label = "Strength" if r <= STRENGTH_MAX_RANK else ("Weakness" if r >= WEAKNESS_MIN_RANK else "Middle")
            rows.append(dict(Alt_ID=a, Alternative=alt_names[a], Criterion_ID=cid, Criterion=cfg.CRITERIA_NAMES[j],
                             Unit=cfg.CRITERIA_UNITS[j], Type=ctype, Value=v, Rank_on_criterion=r,
                             Best_value=best, Best_alt=best_alts, Worst_value=worst, Worst_alt=worst_alts,
                             Gap_to_best=gap, Range_position_0worst_1best=pos, Label=label))
    long = pd.DataFrame(rows)
    ranks = long.pivot(index="Alt_ID", columns="Criterion_ID", values="Rank_on_criterion")[cfg.CRITERIA_IDS]

    sw = []
    for a in X.index:
        d = long[long.Alt_ID == a]
        fmt = lambda df: "; ".join(f"{r.Criterion_ID} {r.Criterion} (rank {r.Rank_on_criterion})" for r in df.itertuples()) or "none"
        sw.append(dict(Alt_ID=a, Alternative=alt_names[a],
                       Strengths=fmt(d[d.Label == "Strength"]), N_strengths=int((d.Label == "Strength").sum()),
                       Weaknesses=fmt(d[d.Label == "Weakness"]), N_weaknesses=int((d.Label == "Weakness").sum()),
                       Best_on=", ".join(d[d.Rank_on_criterion == 1].Criterion_ID) or "none",
                       Worst_on=", ".join(d[d.Value == d.Worst_value].Criterion_ID) or "none"))
    return long, ranks, pd.DataFrame(sw)


# ======================================================================
# Task 6.3 - Explain the decision: per-criterion contributions to S+ and S-
# ======================================================================
from topsis import run_topsis       # reused Stage 5 function (read-only use)

def task_6_3_contributions(X, w, alt_names):
    """Re-run the Stage 5 TOPSIS function on the approved weights + matrix, then split each alternative's
    distances into per-criterion parts.
      S+^2 = sum_j (v_ij - A+_j)^2      S-^2 = sum_j (v_ij - A-_j)^2      (so S = sqrt of the sum)
    Because S is a square root, the additive pieces are the SQUARED differences, and each criterion's
    'share' is its squared difference divided by the total squared distance.
    Returns (long_table, totals_table, tops) where tops is the raw run_topsis() output."""
    wv = w.to_numpy(float)
    t = run_topsis(X.to_numpy(), wv, cfg.CRITERIA_TYPES)
    V, R, Ap, Am = t["V"], t["R"], t["A_plus"], t["A_minus"]
    d_plus, d_minus = V - Ap, V - Am                       # signed differences (weighted space)
    sq_plus, sq_minus = d_plus ** 2, d_minus ** 2
    tot_plus, tot_minus = sq_plus.sum(axis=1), sq_minus.sum(axis=1)
    rows = []
    for i, a in enumerate(X.index):
        for j, c in enumerate(cfg.CRITERIA_IDS):
            rows.append(dict(
                Alt_ID=a, Alternative=alt_names[a], Criterion_ID=c, Criterion=cfg.CRITERIA_NAMES[j],
                Type=cfg.CRITERIA_TYPES[j], Weight=wv[j], Weight_squared=wv[j] ** 2,
                Weighted_value=V[i, j], A_plus=Ap[j], A_minus=Am[j],
                Diff_to_A_plus=d_plus[i, j], Sq_to_A_plus=sq_plus[i, j], Share_of_S_plus_sq=(sq_plus[i, j] / tot_plus[i] if tot_plus[i] > 0 else 0.0),
                Diff_to_A_minus=d_minus[i, j], Sq_to_A_minus=sq_minus[i, j], Share_of_S_minus_sq=(sq_minus[i, j] / tot_minus[i] if tot_minus[i] > 0 else 0.0),
                Norm_gap_to_best=d_plus[i, j] / wv[j], Norm_gap_to_worst=d_minus[i, j] / wv[j]))
    long = pd.DataFrame(rows)
    tot = []
    for i, a in enumerate(X.index):
        cp = long[long.Alt_ID == a]
        tp, tm = cp.loc[cp.Sq_to_A_plus.idxmax()], cp.loc[cp.Sq_to_A_minus.idxmax()]
        tot.append(dict(Alt_ID=a, Alternative=alt_names[a], S_plus_sq=tot_plus[i], S_plus=np.sqrt(tot_plus[i]),
                        S_minus_sq=tot_minus[i], S_minus=np.sqrt(tot_minus[i]), CC=t["CC"][i], Rank=int(t["rank"][i]),
                        Largest_S_plus_criterion=tp.Criterion_ID, Largest_S_plus_share=tp.Share_of_S_plus_sq,
                        Largest_S_minus_criterion=tm.Criterion_ID, Largest_S_minus_share=tm.Share_of_S_minus_sq))
    return long, pd.DataFrame(tot), t

def task_6_3_pair(long, x, y):
    """Criterion-by-criterion comparison of two alternatives (x minus y) on the squared distances."""
    rows = []
    for c in cfg.CRITERIA_IDS:
        a = long[(long.Alt_ID == x) & (long.Criterion_ID == c)].iloc[0]
        b = long[(long.Alt_ID == y) & (long.Criterion_ID == c)].iloc[0]
        rows.append(dict(Pair=f"{x} vs {y}", Criterion_ID=c,
                         **{f"{x}_Sq_to_A_plus": a.Sq_to_A_plus, f"{y}_Sq_to_A_plus": b.Sq_to_A_plus,
                            "Diff_S_plus_sq": a.Sq_to_A_plus - b.Sq_to_A_plus,
                            f"{x}_Sq_to_A_minus": a.Sq_to_A_minus, f"{y}_Sq_to_A_minus": b.Sq_to_A_minus,
                            "Diff_S_minus_sq": a.Sq_to_A_minus - b.Sq_to_A_minus}))
    return pd.DataFrame(rows)


# ======================================================================
# Task 6.4 - AHP vs TOPSIS: numerical trace from AHP weights into TOPSIS
# ======================================================================
from fractions import Fraction
from ahp import run_ahp                   # reused Stage 5 functions
from topsis import vector_normalize

def _frac(v):
    """Display a pairwise value the way Saaty's scale is written (1/3, 1/2, 2, 3 ...)."""
    f = Fraction(float(v)).limit_denominator(9)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"

def task_6_4_build(A_df, X, rk, focus_alt="A1"):
    """Re-run the Stage 5 AHP and TOPSIS functions on the approved inputs and build:
       trace  - for each criterion: AHP pairwise row -> normalized row -> weight -> raw value of focus_alt (default A1) -> normalized -> weighted
       crcc   - CR (AHP) versus CC (TOPSIS): what each measures, with our actual values
       facts  - the numbers the report quotes"""
    A = A_df.to_numpy(float)
    ahp = run_ahp(A)                                                    # Stage 5 AHP function
    w = ahp["weights"]
    t = run_topsis(X.to_numpy(), w, cfg.CRITERIA_TYPES)                 # Stage 5 TOPSIS function
    i = list(X.index).index(focus_alt)
    rows = []
    for j, c in enumerate(cfg.CRITERIA_IDS):
        rows.append(dict(
            Criterion_ID=c, Criterion=cfg.CRITERIA_NAMES[j], Type=cfg.CRITERIA_TYPES[j], Unit=cfg.CRITERIA_UNITS[j],
            AHP_pairwise_row=" | ".join(_frac(v) for v in A[j]),
            AHP_column_sums=" | ".join(f"{v:.4f}" for v in ahp["col_sums"]) if j == 0 else "",
            AHP_normalized_row=" | ".join(f"{v:.6f}" for v in ahp["Anorm"][j]),
            AHP_weight=w[j],
            **{f"{focus_alt}_raw_value": X.iloc[i, j]}, TOPSIS_vector_length=t["denom"][j],
            **{f"{focus_alt}_normalized_r": t["R"][i, j], f"{focus_alt}_weighted_v": t["V"][i, j]},
            Check_v_equals_w_times_r=bool(np.isclose(t["V"][i, j], w[j] * t["R"][i, j], atol=1e-15, rtol=0))))
    trace = pd.DataFrame(rows)
    CC = dict(zip(X.index, t["CC"]))
    crcc = pd.DataFrame([
        ("Belongs to", "AHP", "TOPSIS"),
        ("Question it answers", "Are my pairwise judgments consistent with each other?",
         "How close is an alternative to the best possible and how far from the worst possible?"),
        ("What it measures", "Quality of the judgments (a check on the AHP INPUT)", "Performance score of each alternative (the TOPSIS OUTPUT)"),
        ("Formula", "CR = CI / RI, with CI = (lambda_max - n) / (n - 1)", "CC = S- / (S+ + S-)"),
        ("Data it uses", "Only the pairwise comparison matrix and the Random Index", "Decision matrix + AHP weights + criterion types"),
        ("How many values", "One number for the whole judgment matrix", "One number per alternative"),
        ("Range and good direction", "0 or more; LOWER is better (0 = perfectly consistent)", "Between 0 and 1; HIGHER is better"),
        ("Decision rule", "CR < 0.10 = acceptable consistency (rule of thumb)", "No pass/fail threshold; used to rank (highest = Rank 1)"),
        ("Depends on the other alternatives?", "No (alternatives are not involved)", "Yes (A+ and A- are built from the alternatives being compared)"),
        ("What it cannot tell you", "Whether the judgments are RIGHT (only that they do not contradict each other)",
         "Whether an alternative is good in absolute terms (only relative to the others in this matrix)"),
        ("Our project's value", f"CR = {ahp['CR']:.6f} (acceptable, below 0.10)",
         "; ".join(f"{a} = {CC[a]:.4f}" for a in X.index)),
    ], columns=["Aspect", "CR (AHP)", "CC (TOPSIS)"])
    facts = dict(ahp=ahp, t=t, w=w, CC=CC, X=X, A=A,
                 eig_max_diff=float(np.abs(ahp["weights"] - ahp["weights_eig"]).max()))
    return trace, crcc, facts
