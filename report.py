"""Writes result tables (CSV) and the markdown verification report. Never touches the inputs or the Excel file."""
import numpy as np, pandas as pd
from datetime import datetime
import config as cfg

def _md(df, floatfmt="{:.6f}"):
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(floatfmt.format(v) if isinstance(v, (float, np.floating)) else str(v) for v in r) + " |")
    return "\n".join(lines)

def save_results(ahp, tops, X, names, out=cfg.RESULTS_DIR):
    out.mkdir(exist_ok=True)
    c, a = cfg.CRITERIA_IDS, X.index
    pd.DataFrame(ahp["A"], index=c, columns=c).to_csv(out / "ahp_pairwise.csv")
    pd.DataFrame(ahp["Anorm"], index=c, columns=c).to_csv(out / "ahp_normalized.csv")
    pd.DataFrame(dict(Criterion=cfg.CRITERIA_NAMES, Weight=ahp["weights"], Percent=ahp["weights"] * 100,
                      Eigenvector_Weight=ahp["weights_eig"]), index=c).to_csv(out / "ahp_weights.csv")
    pd.DataFrame(dict(WSV=ahp["wsv"], ConsistencyVector=ahp["cv"]), index=c).to_csv(out / "ahp_consistency_vectors.csv")
    pd.DataFrame(dict(lambda_max=[ahp["lambda_max"]], CI=[ahp["CI"]], RI=[ahp["RI"]], CR=[ahp["CR"]],
                      acceptable=[ahp["acceptable"]])).to_csv(out / "ahp_consistency.csv", index=False)
    X.to_csv(out / "topsis_decision_matrix.csv")
    pd.DataFrame(tops["R"], index=a, columns=c).to_csv(out / "topsis_normalized.csv")
    pd.DataFrame(tops["V"], index=a, columns=c).to_csv(out / "topsis_weighted.csv")
    pd.DataFrame(dict(A_plus=tops["A_plus"], A_minus=tops["A_minus"]), index=c).to_csv(out / "topsis_ideals.csv")
    rk = pd.DataFrame(dict(Alternative=names, S_plus=tops["S_plus"], S_minus=tops["S_minus"],
                           CC=tops["CC"], Rank=tops["rank"]), index=a)
    rk.to_csv(out / "topsis_ranking.csv")
    return rk

def write_report(ahp, tops, X, names, checks, cmp_df, path=cfg.RESULTS_DIR / "verification_report.md"):
    rk = pd.DataFrame(dict(Alt=X.index, Alternative=names, S_plus=tops["S_plus"], S_minus=tops["S_minus"],
                           CC=tops["CC"], Rank=tops["rank"])).sort_values("Rank")
    n_pass = sum(1 for _, ok, _ in checks if ok)
    n_bad = int((~cmp_df["within_tol"]).sum())
    L = [f"# Stage 5 - Python Implementation & Verification Report",
         f"Generated {datetime.now():%Y-%m-%d %H:%M}. Inputs read from project files; Excel workbook read-only.", "",
         "## 1. AHP results (Python, full precision)", "",
         _md(pd.DataFrame(dict(ID=cfg.CRITERIA_IDS, Criterion=cfg.CRITERIA_NAMES, Weight=ahp["weights"],
                               Percent=ahp["weights"] * 100, Eigenvector=ahp["weights_eig"])), "{:.8f}"), "",
         f"- lambda_max = {ahp['lambda_max']:.10f}   (principal eigenvalue = {ahp['lambda_eig']:.10f})",
         f"- CI = {ahp['CI']:.10f}   RI = {ahp['RI']:.2f}   **CR = {ahp['CR']:.10f}** -> "
         f"{'ACCEPTABLE (< 0.10)' if ahp['acceptable'] else 'REVIEW JUDGMENTS'}",
         f"- Sum of weights = {ahp['weights'].sum():.15f}", "",
         "## 2. TOPSIS ranking (Python)", "", _md(rk, "{:.6f}"), "",
         "## 3. Validation checks", "", f"**{n_pass} of {len(checks)} passed.**", "",
         "| # | Check | Result | Detail |", "|---|---|---|---|"]
    for i, (nm, ok, d) in enumerate(checks, 1):
        L.append(f"| {i} | {nm} | {'PASS' if ok else '**FAIL**'} | {d} |")
    L += ["", "## 4. Python vs Excel comparison", "",
          f"- Values compared: {len(cmp_df)}  |  outside tolerance ({cfg.TOL_EXCEL:g}): **{n_bad}**",
          f"- Largest absolute difference: {cmp_df['abs_diff'].max():.3e}  |  largest relative difference: {cmp_df['rel_diff'].max():.3e}",
          "- Tolerance is relative: |Excel - Python| <= 1e-9 x max(1, |value|), because costs are ~1e9 and a tiny relative error is a large absolute number.", "",
          _md(cmp_df.groupby(["sheet", "item"], sort=False).agg(values=("abs_diff", "size"),
              max_abs_diff=("abs_diff", "max"), max_rel_diff=("rel_diff", "max"), all_within_tol=("within_tol", "all")).reset_index(), "{:.3e}"), ""]
    if n_bad:
        L += ["### Discrepancies", "", _md(cmp_df[~cmp_df["within_tol"]], "{:.12g}"), ""]
    else:
        L += ["No discrepancies: every Excel value agrees with Python to within floating-point rounding.", ""]
    path.write_text("\n".join(L), encoding="utf-8")
    return path
