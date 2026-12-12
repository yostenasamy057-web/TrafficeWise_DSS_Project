# Stage 5 - AHP + TOPSIS in Python

## Run
```
pip install -r requirements.txt     # numpy, pandas, openpyxl
python main.py
```
Output: console summary, CSV tables and `verification_report.md` in `results/`.
Exit code 1 if any validation check fails. Paths are set in `config.py`.

## Files
| File | Purpose |
|---|---|
| `config.py` | Paths, criteria IDs/types, A-E -> A1-A5 mapping, Saaty RI table, tolerances |
| `data/approved_ahp_judgments.csv` | The 10 approved upper-triangle AHP judgments |
| `data_loader.py` | `load_judgments` (builds 5x5 matrix with reciprocals), `load_decision_matrix` (reads unrounded Base values + types from the Dataset workbook), `load_decision_csv` (cross-check only) |
| `ahp.py` | `normalize`, `weights_row_average`, `weights_eigenvector` (cross-check), `consistency` (WSV, CV, lambda_max, CI, RI, CR), `run_ahp` |
| `topsis.py` | `vector_normalize`, `weighted`, `ideal_solutions`, `distances`, `closeness`, `rank_desc`, `run_topsis`, `topsis_independent_loops` (second, loop-based implementation) |
| `validation.py` | 28 checks on inputs, AHP and TOPSIS (`validate_inputs/_ahp/_topsis`) |
| `compare_excel.py` | Reads the Excel workbook (read-only) and compares 184 values with Python |
| `report.py` | Saves result CSVs and the markdown verification report |
| `main.py` | Runs the whole pipeline |

Original files and the Excel workbook are only read, never written.

# Stage 6 - Results Comparison and Decision Explanation

Stage 6 only READS the approved Stage 5 results and writes ONLY into `results/stage6_results_comparison/`.
Run Stage 5 first (`python main.py`) so that `results/` exists, then:

```
python stage6_main.py --task 6.1     # Extract Best Alternative
python stage6_main.py --task 6.2     # Analyze Results
python stage6_main.py --task 6.3     # Explain the Decision
python stage6_main.py --task 6.4     # AHP vs TOPSIS Comparison
python stage6_main.py --task 6.5     # Graphs & Charts
python stage6_main.py --task 6.6     # Sensitivity Analysis (weights: Sets A, B, C)
python stage6_main.py --task 6.7     # Final Recommendation (reads approved outputs only; no new calculation)
python stage6_main.py --all          # all tasks in order; stops at the first failed validation
```
Tasks 6.2-6.7 need the outputs of the earlier tasks, so run them in order (or use `--all`).
Each task runs its own validation checks and the program exits with code 1 if any check fails.

| File | Purpose |
|---|---|
| `stage6_config.py` | Stage 6 paths and constants (reads Stage 5 `config.py`) |
| `stage6_load.py` | Reads the approved Stage 5 results, SHA-256 fingerprints of Stage 5 CSVs |
| `stage6_analysis.py` | Calculations for Tasks 6.1-6.3 |
| `stage6_report.py` | Markdown reports for Tasks 6.2-6.7 and the Task 6.4 tables |
| `stage6_charts.py` | The six charts of Task 6.5 |
| `stage6_validation.py` | Validation checks for Tasks 6.1-6.7 |
| `stage6_main.py` | Runs the tasks (`--task` or `--all`) |
| `stage6_final.py` | Task 6.7: final recommendation (reads approved outputs, writes `final_recommendation.csv` and `task_6_7_final_recommendation.md`) |
| `stage6_sensitivity.py`, `stage6_sens_charts.py` | Task 6.6: weight scenarios (Sets A, B, C), switch points, and the two sensitivity charts |

Important: the data are literature-informed estimates and assumptions for a hypothetical Greater Cairo corridor, not field measurements.

## Running on another computer (Windows / Linux / macOS)

```
python -m venv .venv
.venv\Scripts\activate            # Windows PowerShell   (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python run_all.py               # EVERYTHING in one command: Stage 5 (main.py) and then Stage 6 (Tasks 6.1 - 6.7), stops at the first failure
```
Or step by step:
```
python main.py                    # Stage 5 only (recomputes AHP + TOPSIS; results/ is already included)
python stage6_main.py --all       # Stage 6 only: runs and validates Tasks 6.1 - 6.7
```
Stage 6 compares SHA-256 fingerprints of the Stage 5 CSVs with `results/stage6_results_comparison/stage5_file_hashes.csv`
to prove Stage 5 was not changed. The comparison ignores line endings (Windows CRLF vs Linux LF) and floating-point noise below 1e-10 (numbers are compared to 10 decimals); any real change to a value, header or row is detected.
If the fingerprint check fails, first look at the other Task 6.1 lines: if CC and the ranking still equal the approved values, only the
fingerprint file is out of date, so delete `results/stage6_results_comparison/stage5_file_hashes.csv` (it is recreated on the next run).

---

## Dynamic backend API (for the interface developer)

A UI-independent in-memory calculation API is available in `dynamic_backend.py`:

```python
from dynamic_backend import run_dss
result = run_dss(decision_matrix=current_matrix_df, pairwise_matrix=current_ahp_df)
```

Call `run_dss(...)` when the user presses **Calculate**. It recalculates AHP, TOPSIS, Tasks 6.1-6.7, and chart-ready datasets from the current inputs without reading prior result CSVs or overwriting the approved baseline. See `BACKEND_INTEGRATION_GUIDE.md` for input contracts, return values, and examples.

To test edited CSV inputs without a UI, edit the two templates in `data/editable_inputs/` and run:

```powershell
python run_dynamic.py
```

Dynamic outputs are isolated under `results/dynamic_run/`. The original baseline pipeline remains `python run_all.py`.
