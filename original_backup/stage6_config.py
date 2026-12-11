"""Stage 6 settings. Imports Stage 5 config READ-ONLY and adds Stage 6 paths and constants.
Nothing in Stage 5 (config.py, results/*.csv) is modified by Stage 6."""
import config as cfg   # Stage 5 configuration (criteria IDs, types, names, paths)

STAGE6_DIR = cfg.RESULTS_DIR / "stage6_results_comparison"
CHARTS_DIR = STAGE6_DIR / "charts"
SENS_DIR = STAGE6_DIR / "sensitivity"

# Stage 5 result files that Stage 6 is allowed to READ (never write)
S5_WEIGHTS = cfg.RESULTS_DIR / "ahp_weights.csv"
S5_MATRIX = cfg.RESULTS_DIR / "topsis_decision_matrix.csv"
S5_RANKING = cfg.RESULTS_DIR / "topsis_ranking.csv"

# Fingerprint (SHA-256) list of Stage 5 CSVs, saved once so any later change is detected
S5_HASH_MANIFEST = STAGE6_DIR / "stage5_file_hashes.csv"

# The approved Stage 5 ranking (given by the project owner) - used ONLY as a check, never as an input
APPROVED_RANKING_ORDER = ["A1", "A2", "A5", "A3", "A4"]

TOL = 1e-12   # tolerance when the baseline recomputation is compared with the saved Stage 5 values

SCENARIO_NOTE = ("Hypothetical Alexandria Traffic Management Authority. The dataset represents a Greater Cairo "
                 "corridor scenario (literature-informed estimates and assumptions), not Alexandria field measurements.")
