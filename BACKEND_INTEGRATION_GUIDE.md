# TrafficWise Dynamic Backend Integration Guide

## What changed

`dynamic_backend.py` adds an in-memory backend API for the calculation part of TrafficWise. It is independent of Streamlit, HTML, CSS, and any other interface framework. The existing approved Stage 5/6 batch scripts and their baseline output files are retained.

The new calculation path does **not** read old Stage 5 result CSVs as calculation inputs. It accepts the current Decision Matrix and AHP Pairwise Matrix, validates them, recalculates AHP and TOPSIS, and passes those fresh results into Tasks 6.1-6.7 analysis functions.

## Main API

```python
from dynamic_backend import run_dss

result = run_dss(
    decision_matrix=decision_matrix_df,  # rows A1-A5, columns C1-C5
    pairwise_matrix=pairwise_df,         # rows/columns C1-C5
    run_sensitivity=True,
)
```

If no arguments are passed, the approved baseline inputs are loaded from the original project input files:

```python
result = run_dss()
```

### Return structure

- `result["inputs"]`: validated input matrices, alternative names, criterion directions.
- `result["stage5"]["ahp"]`: normalized matrix, weights, lambda max, CI, RI, CR, eigenvector cross-check.
- `result["stage5"]["weights"]`: criteria and current weights.
- `result["stage5"]["topsis"]`: normalized/weighted matrices, ideals, distances, closeness coefficients, ranks.
- `result["stage5"]["ranking"]`: freshly calculated ranking.
- `result["stage6"]["task_6_1"]` through `task_6_7`: fresh task outputs and chart-ready data.
- `result["metadata"]`: confirms this is in-memory mode, with no file writes and no UI.

Most table results are pandas DataFrames. The AHP/TOPSIS calculation details are dictionaries containing NumPy arrays and scalar values. The interface developer can convert DataFrames using `.to_dict(orient="records")` and NumPy arrays using `.tolist()` when serializing to JSON.

## Input requirements

### Decision Matrix

- Exactly five alternatives in this project version (A1-A5).
- Columns must be `C1`, `C2`, `C3`, `C4`, `C5` in that order.
- Numeric, finite, non-negative values only.
- Every criterion must distinguish at least two alternatives and have a non-zero normalization denominator.
- Keep the original units: EGP, fraction/percentage, minutes, 1-10 score, fraction/percentage.

### AHP Pairwise Matrix

- Exactly 5x5, rows and columns `C1`-`C5`.
- Positive numeric values.
- Diagonal values equal 1.
- Reciprocal values: `a[j,i] = 1 / a[i,j]`.
- CR is recalculated and returned. If CR is at least 0.10, the result is still reported but `ahp["acceptable"]` is False; the interface should prominently warn the user and avoid presenting the weights as consistent.

## Stage 6 and interface responsibilities

The backend returns the calculated information; it does not render screens. Task 6.5 returns chart-ready tables for the UI to visualize. Task 6.6 sensitivity is recalculated against the current decision matrix and current AHP weights when `run_sensitivity=True`. Task 6.7's recommendation is generated from the current ranking and sensitivity results.

The UI should collect edited matrices, call `run_dss(...)` when the user presses **Calculate**, and render the returned values. Do not calculate or hardcode AHP/TOPSIS formulas separately in the UI. Do not display the old static result CSVs after a user edits the inputs.

Example conversion for a JSON/API response:

```python
ranking_records = result["stage5"]["ranking"].reset_index(names="Alternative_ID").to_dict(orient="records")
weights_records = result["stage5"]["weights"].reset_index().to_dict(orient="records")
```

## Save edited inputs (optional)

`save_dynamic_inputs(decision_matrix, pairwise_matrix)` writes new editable input copies under `data/editable_inputs/`. It does not overwrite the approved source files. `run_from_csv(matrix_path, pairwise_path)` runs the same in-memory calculation path from those CSV files.

## Tests

Run from the project root:

```powershell
python tests\test_dynamic_backend.py
```

The tests verify that the approved baseline is reproduced, changing the Decision Matrix changes dependent TOPSIS and Stage 6 outputs, changing AHP judgments changes weights and TOPSIS, and invalid reciprocal inputs are rejected.

The existing batch pipeline remains available:

```powershell
python run_all.py
```

This command runs the original approved baseline pipeline. It is not the interface's dynamic Calculate action; the interface should call `run_dss(...)` directly.
