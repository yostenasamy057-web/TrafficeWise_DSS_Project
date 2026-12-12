# TrafficWise DSS - Dashboard

Redesigned dashboard for the existing AHP + TOPSIS backend. The original project had no UI
(it was supplied as "Backend Only"), so nothing was replaced or deleted.

## Run

```
pip install -r requirements.txt      # numpy, pandas, openpyxl, matplotlib, flask
python app.py                        # then open http://127.0.0.1:5000
```
Options: `python app.py --port 8080`. On Windows use `py app.py` if `python` is not found.
Needs Python 3.10+ and an internet connection is NOT required (no CDN, fonts or libraries are loaded).

## Using it

1. **Dashboard** loads with the approved baseline (live recalculated by the backend).
2. Edit any value in **Decision Matrix Input** (cost in million EGP, traffic/CO2 reduction in %, travel time in minutes, safety 1-10).
3. Edit any cell of the **AHP Pairwise Matrix** (decimal or fraction, e.g. `1/3`, range 1/9 to 9). The mirrored cell updates to its reciprocal automatically.
4. Press **Calculate** (or Enter inside a cell). Weights, CR and consistency status, ideal solutions, closeness
   coefficients, ranking, charts and the recommendation all update.
5. Edited cells are shaded amber. **Reset to Baseline** restores the approved values (press Calculate to refresh results).
6. **Baseline vs Modified Results** lists every changed input and how weights, CC and ranks moved.

If CR >= 0.10 the dashboard shows a warning and a red "Not acceptable" badge.

## How it connects to the existing code

```
web/ (HTML, CSS, JS)  --JSON-->  app.py  -->  dynamic_backend.run_dss(decision_matrix, pairwise_matrix)
                                                 -> ahp.py, topsis.py, stage6_analysis.py, stage6_sensitivity.py
```
* `app.py` has no AHP/TOPSIS formulas. It validates the request, calls `run_dss`, and serialises the result.
* Nothing is read from result CSVs and nothing is written; `data/` and `results/` are untouched.
* Endpoints: `GET /api/baseline`, `POST /api/calculate` (`{decision_matrix: 5x5 in EGP/fractions/min/score, pairwise: 5x5}`).

## New files
`app.py`, `web/index.html`, `web/style.css`, `web/app.js`, `web/assets/logo.png`, `tests/test_app.py`, `README_UI.md`.
Changed: `requirements.txt` (added `flask`; original saved as `requirements.original.txt`).

## Tests
```
python tests/test_dynamic_backend.py   # existing backend tests (9)
python tests/test_app.py               # dashboard API tests (5)
```
