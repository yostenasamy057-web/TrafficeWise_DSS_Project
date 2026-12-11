"""Validation checks. Each check returns (name, passed, detail). Nothing is adjusted to force a pass."""
import numpy as np
import config as cfg
import topsis as tp

def _chk(name, ok, detail=""):
    return (name, bool(ok), detail)

def validate_inputs(A, X, types_in_file, csv_matrix):
    n = A.shape[0]
    out = [
        _chk("Pairwise matrix is 5x5", A.shape == (5, 5), str(A.shape)),
        _chk("Pairwise diagonal = 1", np.allclose(np.diag(A), 1, atol=cfg.TOL_STRICT)),
        _chk("Pairwise reciprocals: a_ij * a_ji = 1", np.allclose(A * A.T, 1, atol=cfg.TOL_STRICT)),
        _chk("All judgments within Saaty range [1/9, 9]", ((A >= 1/9 - 1e-12) & (A <= 9 + 1e-12)).all()),
        _chk("Decision matrix is 5x5", X.shape == (5, 5), str(X.shape)),
        _chk("Decision matrix has no missing/NaN values", not np.isnan(X.to_numpy()).any()),
        _chk("Decision matrix: all values numeric and finite", np.isfinite(X.to_numpy()).all()),
        _chk("Criterion types in Dataset file match approved types", types_in_file == cfg.CRITERIA_TYPES,
             f"file={types_in_file}"),
        _chk("Workbook matrix agrees with CSV (CSV costs are rounded to whole EGP)",
             np.allclose(X.to_numpy()[:, 1:], csv_matrix[:, 1:], atol=1e-12) and
             np.allclose(X.to_numpy()[:, 0], csv_matrix[:, 0], atol=0.5),
             f"max cost difference = {np.abs(X.to_numpy()[:,0]-csv_matrix[:,0]).max():.6f} EGP (rounding only)"),
    ]
    return out

def validate_ahp(r):
    w = r["weights"]
    return [
        _chk("Normalized AHP columns each sum to 1", np.allclose(r["Anorm"].sum(axis=0), 1, atol=cfg.TOL_STRICT)),
        _chk("AHP weights sum to 1", abs(w.sum() - 1) < cfg.TOL_STRICT, f"sum = {w.sum():.15f}"),
        _chk("AHP weights all positive", (w > 0).all()),
        _chk("lambda_max >= n (theory)", r["lambda_max"] >= 5 - 1e-12, f"{r['lambda_max']:.8f}"),
        _chk("CI = (lambda_max - n)/(n-1)", abs(r["CI"] - (r["lambda_max"] - 5) / 4) < cfg.TOL_STRICT),
        _chk("RI for n=5 equals 1.12", r["RI"] == 1.12),
        _chk("CR = CI / RI", abs(r["CR"] - r["CI"] / r["RI"]) < cfg.TOL_STRICT, f"{r['CR']:.8f}"),
        _chk("CR < 0.10 (acceptable consistency)", r["CR"] < cfg.CR_THRESHOLD, f"CR = {r['CR']:.6f}"),
        _chk("Row-average weights ~ principal-eigenvector weights",
             np.abs(w - r["weights_eig"]).max() < cfg.TOL_EIGEN,
             f"max |diff| = {np.abs(w - r['weights_eig']).max():.6f}"),
        _chk("lambda_max (row-average) ~ eigenvalue", abs(r["lambda_max"] - r["lambda_eig"]) < 1e-3,
             f"{r['lambda_max']:.6f} vs {r['lambda_eig']:.6f}"),
    ]

def validate_topsis(t, X, w, types):
    cc, rk = t["CC"], t["rank"]
    cc_loop = np.array(tp.topsis_independent_loops(X.to_numpy().tolist(), list(w), types))
    is_ben = np.array([x == "Benefit" for x in types])
    # direction check on weighted values: benefit A+ >= A-, cost A+ <= A-
    dir_ok = np.all(np.where(is_ben, t["A_plus"] >= t["A_minus"], t["A_plus"] <= t["A_minus"]))
    order = np.argsort(rk)
    return [
        _chk("Normalized columns have unit vector length (sum r^2 = 1)", np.allclose((t["R"]**2).sum(axis=0), 1, atol=cfg.TOL_STRICT)),
        _chk("Weights applied to the matching criterion (V = w_j * R, zero stays zero)",
             np.allclose(t["V"], t["R"] * np.asarray(w)[None, :], atol=1e-15, rtol=1e-12) and
             np.all(t["V"][t["R"] == 0] == 0) and
             np.allclose((t["V"] / np.where(t["R"] == 0, 1, t["R"]))[t["R"] != 0],
                         np.broadcast_to(w, t["R"].shape)[t["R"] != 0], atol=1e-12),
             "A3 CO2 reduction = 0 -> R = V = 0; ratio test skipped for zero cells only"),
        _chk("Ideal directions correct (Benefit: A+>=A-, Cost: A+<=A-)", dir_ok),
        _chk("Every weighted value lies between A- and A+ (per column)",
             np.all((t["V"] <= np.maximum(t["A_plus"], t["A_minus"]) + 1e-15) &
                    (t["V"] >= np.minimum(t["A_plus"], t["A_minus"]) - 1e-15))),
        _chk("S+ and S- are non-negative", (t["S_plus"] >= 0).all() and (t["S_minus"] >= 0).all()),
        _chk("0 <= CC <= 1 for all alternatives", ((cc >= 0) & (cc <= 1)).all(), str(np.round(cc, 4))),
        _chk("Ranks are a permutation of 1..5 (no ties)", sorted(rk) == [1, 2, 3, 4, 5]),
        _chk("Ranking is consistent with CC (rank 1 = highest, descending)", np.all(np.diff(cc[order]) < 0)),
        _chk("Independent loop-based TOPSIS gives identical CC", np.allclose(cc, cc_loop, atol=1e-12, rtol=0),
             f"max |diff| = {np.abs(cc-cc_loop).max():.2e}"),
    ]
