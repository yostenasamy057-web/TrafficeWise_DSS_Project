"""Central configuration: file locations, labels, constants and tolerances.
Nothing here is a calculation; change paths here (or via command-line args in main.py)."""
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
RESULTS_DIR = PROJECT_DIR / "results"

# --- input files (originals are only READ, never written) ---
# All inputs live in the 'data' folder next to main.py, so the project works on any computer.
DATASET_XLSX = DATA_DIR / "Traffic_DSS_Phase3_Dataset.xlsx"
DECISION_CSV = DATA_DIR / "decision_matrix.csv"                           # rounded costs: cross-check only
JUDGMENTS_CSV = DATA_DIR / "approved_ahp_judgments.csv"                   # the 10 approved judgments
EXCEL_RESULTS = DATA_DIR / "Traffic_DSS_Stage5_AHP_TOPSIS.xlsx"           # compared, never modified

# --- labels ---
CRITERIA_IDS = ["C1", "C2", "C3", "C4", "C5"]
CRITERIA_NAMES = ["Implementation Cost", "Traffic Reduction", "Travel Time", "Safety", "CO2 Emission Reduction"]
CRITERIA_UNITS = ["EGP", "% (fraction)", "minutes", "score 1-10", "% (fraction)"]
# approved criterion types (also cross-checked against the 'Type:' row of the Dataset sheet)
CRITERIA_TYPES = ["Cost", "Benefit", "Cost", "Benefit", "Benefit"]

# Dataset codes A-E -> approved codes A1-A5 (A4 renamed as approved)
ALT_CODE_MAP = {"A": "A1", "B": "A2", "C": "A3", "D": "A4", "E": "A5"}
ALT_NAME_OVERRIDE = {"A4": "BRT-Based Dedicated Bus Lanes Package"}

# Location of the Base decision matrix in the Dataset sheet
DATASET_SHEET = "Dataset"
DATASET_FIRST_ROW, DATASET_LAST_ROW = 7, 11     # A..E rows
DATASET_FIRST_COL = 3                            # column C (C1) ... G (C5)
DATASET_TYPE_ROW = 6

# --- AHP constants ---
SAATY_RI = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
CR_THRESHOLD = 0.10

# --- tolerances ---
TOL_EXCEL = 1e-9      # Python vs Excel comparison
TOL_STRICT = 1e-12    # internal identity checks (sums, reciprocals)
TOL_EIGEN = 5e-3      # row-average weights vs principal-eigenvector weights (approximation)
