"""Stage 6 data access: READ the approved Stage 5 results and re-run the Stage 5 TOPSIS function as a baseline check."""
import csv, hashlib
import numpy as np, pandas as pd
import config as cfg
import stage6_config as s6
from topsis import run_topsis          # reused Stage 5 function (not copied, not modified)

def load_stage5():
    """Return the approved weights, decision matrix and ranking table exactly as saved by Stage 5."""
    w = pd.read_csv(s6.S5_WEIGHTS, index_col=0)["Weight"]
    X = pd.read_csv(s6.S5_MATRIX, index_col=0)
    rk = pd.read_csv(s6.S5_RANKING, index_col=0)
    return w, X, rk

def recompute_baseline(w, X):
    """Run the Stage 5 run_topsis() again on the saved weights + matrix (baseline re-verification)."""
    return run_topsis(X.to_numpy(), w.to_numpy(), cfg.CRITERIA_TYPES)

def _canonical_bytes(path):
    """Canonical text of a CSV used ONLY for the fingerprint: line endings (CRLF/LF) are ignored and every number is
    rounded to 10 decimals, so the same results give the same fingerprint on Windows, Linux and macOS even when NumPy
    differs in the last floating-point digit (~1e-16). Any real change (a value, a header, a row) still changes it."""
    lines = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            cells = []
            for c in row:
                c = c.strip()
                try:
                    x = float(c)
                except ValueError:
                    cells.append(c)
                    continue
                x = 0.0 if abs(x) < 5e-11 else x          # also removes the sign of -0.0
                cells.append(f"{x:.10f}")
            lines.append(",".join(cells))
    return "\n".join(lines).encode("utf-8")

def file_hashes(folder=cfg.RESULTS_DIR):
    """SHA-256 fingerprint of each Stage 5 CSV in results/ (top level only), computed on the canonical form above."""
    return {p.name: hashlib.sha256(_canonical_bytes(p)).hexdigest() for p in sorted(folder.glob("*.csv"))}

def save_or_load_manifest(current):
    """First run: save fingerprints. Later runs: return the saved ones so changes can be detected."""
    s6.STAGE6_DIR.mkdir(parents=True, exist_ok=True)
    if s6.S5_HASH_MANIFEST.exists():
        saved = pd.read_csv(s6.S5_HASH_MANIFEST).set_index("file")["sha256"].to_dict()
        return saved, False
    pd.DataFrame(sorted(current.items()), columns=["file", "sha256"]).to_csv(s6.S5_HASH_MANIFEST, index=False)
    return dict(current), True


# ---------------------------------------------------------------------- Task 6.4
def load_stage5_ahp():
    """READ the approved Stage 5 AHP result files (pairwise matrix, normalized matrix, weights table, consistency row)."""
    A = pd.read_csv(cfg.RESULTS_DIR / "ahp_pairwise.csv", index_col=0)
    Anorm = pd.read_csv(cfg.RESULTS_DIR / "ahp_normalized.csv", index_col=0)
    wt = pd.read_csv(cfg.RESULTS_DIR / "ahp_weights.csv", index_col=0)
    cons = pd.read_csv(cfg.RESULTS_DIR / "ahp_consistency.csv").iloc[0]
    return A, Anorm, wt, cons
