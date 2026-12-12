# TrafficWise — Project Audit & Validation Report

**Audit date:** 11 December 2026  
**Project:** TrafficWise Dynamic Backend / DSS Project 2026–2027  
**Source files:** `DSS_Project.pdf` and `TrafficWise_Dynamic_Backend_v1.zip`

## Executive outcome

- **Original batch project:** PASS — `python run_all.py` completed successfully.
- **Stage 5:** PASS — 28/28 validation checks.
- **Stage 6:** PASS — 173/173 validation checks across Tasks 6.1–6.7.
- **Dynamic backend regression suite:** PASS — 7/7 tests after the correction.
- **Independent mathematical recomputation:** PASS — AHP and TOPSIS agree to floating-point precision.
- **Dynamic input experiments:** PASS — edits to decision scores and AHP judgments changed dependent outputs; restoring inputs reproduced baseline results.
- **Confirmed code correction:** PASS — dynamic AHP input validation now enforces the Saaty range `[1/9, 9]`.
- **Streamlit UI source:** CREATED and Python syntax-compiled, but **not runtime-tested** because Streamlit is not installed in this execution environment and package installation failed due unavailable network access.
- **UI mockups:** CREATED as design mockups, not screenshots of a running application.

## 1. Project understanding

TrafficWise is a multi-criteria Decision Support System for comparing five traffic-management alternatives using five criteria.

### Business problem

Compare traffic-management alternatives for a hypothetical Greater Cairo corridor. The project documentation explicitly says the figures are literature-informed estimates and assumptions, not field measurements from Alexandria.

### Decision alternatives

| ID | Alternative |
|---|---|
| A1 | Smart Traffic Lights |
| A2 | Alternative Routes |
| A3 | Road Expansion |
| A4 | BRT-Based Dedicated Bus Lanes Package |
| A5 | Smart Traffic Monitoring |

### Criteria and directions

| ID | Criterion | Direction |
|---|---|---|
| C1 | Implementation Cost | Cost |
| C2 | Traffic Reduction | Benefit |
| C3 | Travel Time | Cost |
| C4 | Safety | Benefit |
| C5 | CO₂ Emission Reduction | Benefit |

### Implemented methodology

1. **AHP:** ten approved pairwise judgments form a 5×5 reciprocal comparison matrix. Column normalization and row averages produce criteria weights. The consistency index and ratio are calculated.
2. **TOPSIS:** the 5×5 alternative decision matrix is vector-normalized, multiplied by the AHP weights, compared with positive and negative ideal solutions, and converted to separation distances and closeness coefficients.
3. **Stage 6:** additional analysis includes final ranking, criterion-level performance, distance contributions, AHP/TOPSIS comparison, charts, weight sensitivity and final recommendation.

AHP answers “what matters most?”; TOPSIS answers “which alternative performs best under those weights?”

## 2. Files inspected

The uploaded ZIP contained 106 archive entries. The Python source tree was inspected, including:

- `ahp.py`
- `topsis.py`
- `config.py`
- `data_loader.py`
- `validation.py`
- `compare_excel.py`
- `main.py`
- `run_all.py`
- `dynamic_backend.py`
- `run_dynamic.py`
- `report.py`
- `stage6_config.py`
- `stage6_load.py`
- `stage6_analysis.py`
- `stage6_validation.py`
- `stage6_main.py`
- `stage6_sensitivity.py`
- `stage6_sens_charts.py`
- `stage6_charts.py`
- `stage6_final.py`
- `stage6_report.py`
- `tests/test_dynamic_backend.py`

Also inspected:
- `README.md`
- `BACKEND_INTEGRATION_GUIDE.md`
- `requirements.txt`
- Excel datasets and approved AHP judgments under `data/`
- Decision-matrix CSV
- Saved Stage 5 and Stage 6 outputs, reports, charts, dynamic-run outputs and sensitivity tables

A full backup of the original extracted project was created before changes at `../TrafficWise_Dynamic_Backend_BACKUP/`. The originally uploaded ZIP was not modified.

## 3. Baseline execution

### Commands executed

```bash
python tests/test_dynamic_backend.py
python main.py
python stage6_main.py --all
python run_all.py
python run_dynamic.py
```

### Baseline AHP

| Criterion | Weight |
|---|---:|
| C1 Cost | 0.259855 |
| C2 Traffic Reduction | 0.259855 |
| C3 Travel Time | 0.138261 |
| C4 Safety | 0.259855 |
| C5 CO₂ Reduction | 0.082174 |
| **Total** | **1.000000** |

- λ max = 5.009974
- CI = 0.002494
- RI = 1.12
- CR = 0.002226
- CR < 0.10: acceptable

### Baseline TOPSIS ranking

| Rank | ID | Alternative | CC |
|---:|---|---|---:|
| 1 | A1 | Smart Traffic Lights | 0.909288 |
| 2 | A2 | Alternative Routes | 0.738509 |
| 3 | A5 | Smart Traffic Monitoring | 0.681647 |
| 4 | A3 | Road Expansion | 0.597622 |
| 5 | A4 | BRT-Based Dedicated Bus Lanes Package | 0.335645 |

The Stage 5 Excel comparison reported 0 of 184 values outside configured tolerance; maximum absolute difference was 4.29e-06, with maximum relative difference 3.38e-15.

## 4. Dynamic input experiments

All experiments used the in-memory `run_dss()` calculation API.

| Test | Changed input | Original value | New value | Expected behavior | Actual behavior | Status |
|---|---|---:|---:|---|---|---|
| 1 | A1 / C1 cost | 25,200,000 EGP | 30,240,000 EGP | TOPSIS-dependent values update; AHP weights stay unchanged | A1 CC changed 0.909288 → 0.908792; baseline order remained the same | PASS |
| 2 | A3 / C2 traffic reduction | 0.05 | 0.50 | A3's normalized/weighted score, distances, CC and ranking update | A3 CC changed 0.597622 → 0.745945 and moved to rank 1 | PASS |
| 3 | C1 vs C2 AHP judgment | 1 | 5 (reciprocal 0.2) | AHP weights/CR and all dependent TOPSIS results update | C1 weight changed 0.259855 → 0.349101; CR recalculated to 0.077082 | PASS |
| 4 | Three inputs together | A1/C1 25.2M; A3/C2 0.05; C1:C2 1 | 22.68M; 0.50; 3 | All dependent calculations update together | A3 became rank 1; ranking became A3 > A1 > A2 > A5 > A4 | PASS |
| 5 | Restore all original inputs | Edited values | Approved baseline values | Baseline outputs reproduce | Maximum CC difference from the baseline was within floating-point tolerance | PASS |

### Dependency behavior

- Decision-matrix changes do not change AHP weights or CR.
- AHP judgment changes do change AHP weights and CR, and flow into TOPSIS.
- Both input types affect the final ranking when mathematically relevant.
- Sensitivity analysis is recalculated from the current decision matrix and current AHP weights when requested.
- The in-memory backend reports `reads_previous_result_files=False` and `writes_files=False`.

A guard test temporarily intercepted pandas CSV reads and raised if a path under `results/` was accessed. The dynamic calculation API completed without reading a results CSV.

## 5. Invalid and boundary input tests

| Test | Input | Actual behavior | Status |
|---|---|---|---|
| Negative score | Negative decision-matrix value | Rejected | PASS |
| Missing score | NaN decision-matrix value | Rejected | PASS |
| Constant criterion | All five alternatives have the same criterion value | Rejected | PASS |
| Zero-only criterion | All values in one criterion are zero | Rejected | PASS |
| Non-reciprocal AHP | Reciprocal pair does not multiply to 1 | Rejected | PASS |
| Invalid diagonal | Diagonal value differs from 1 | Rejected | PASS |
| Out-of-range judgment | Reciprocal pair 10 and 0.1 | Rejected after correction | PASS |
| Saaty boundary | 9 and 1/9 | Accepted as in-range; CR=0.154149 is flagged unacceptable | PASS |

The boundary case demonstrates that range validity and judgment consistency are separate checks. The backend returns the result but sets `acceptable=False` when CR is at least 0.10; the UI warns the user.

## 6. Independent mathematical validation

A separate plain-Python implementation was used for AHP and TOPSIS, rather than calling the production calculation functions.

| Calculation | Maximum absolute difference |
|---|---:|
| AHP weights | 5.55e-17 |
| λ max | 8.88e-16 |
| CI | 2.22e-16 |
| CR | 1.98e-16 |
| TOPSIS normalized matrix | 0 |
| Weighted normalized matrix | 5.55e-17 |
| Positive ideal solution | 2.78e-17 |
| Negative ideal solution | 5.55e-17 |
| S+ | 5.55e-17 |
| S− | 5.55e-17 |
| CC | 1.11e-16 |

Checks included:
- Pairwise matrix dimensions, diagonal and reciprocity.
- Column normalization and priority-weight sum.
- AHP CI/CR formulas and eigenvector cross-check in the original validation.
- TOPSIS vector normalization and weight application.
- Cost/benefit direction in ideal-solution selection.
- Distances, closeness coefficients and ranking order.
- Handling of the valid zero CO₂ value for A3.

No mathematical discrepancy was found in the approved baseline.

## 7. Confirmed issue and correction

### Issue

The original dynamic backend checked that pairwise values were positive and reciprocal but did not enforce the Saaty interval `[1/9, 9]`. The original Stage 5 validation did enforce this interval.

### Correction

`dynamic_backend.py` now rejects values outside `[1/9, 9]` with an explicit validation message.

`tests/test_dynamic_backend.py` now contains regression coverage for this rule, invalid decision-matrix values, and the in-range but inconsistent CR boundary case.

### Regression results

**7/7 dynamic backend tests passed.**

## 8. Code health and static-result findings

### Positive findings

- Calculation modules are separated from the presentation layer.
- The dynamic backend recalculates AHP, TOPSIS and Stage 6 from current in-memory matrices.
- The batch pipeline validates results and compares them with the Excel workbook.
- Stage 6 checks saved outputs and fingerprints to detect unintended changes.
- Original Stage 5 and Stage 6 outputs remained consistent during the full run.
- All Python source files passed syntax compilation after the additions.

### Static and hardcoded values

The repository contains approved baseline result CSVs, dynamic-run CSVs, reports and PNG charts. These are useful for reproducibility and documentation, but must not be used as the current result source after a user edits inputs.

The existing Stage 6 chart/report scripts load saved result CSVs. They are baseline reporting utilities, not a dynamic UI calculation path.

The new Streamlit interface instead calls `run_dss()` and builds charts from its returned current results.

Project-specific fixed configuration remains:
- Five alternatives A1–A5.
- Five criteria C1–C5.
- Criterion names, units and Cost/Benefit directions.
- Approved starting judgments and baseline values.

These are project configuration and scope constraints, not hidden final scores. The backend intentionally rejects a different alternative count in this project version.

## 9. Sensitivity analysis interpretation

The baseline weight sensitivity analysis reports 111 scenarios:
- A: 20 one-at-a-time variations.
- B: 85 weight-sweep scenarios.
- C: 6 named perspectives.
- A1 remains first in 103 of 111 scenarios.
- Eight scenarios change the top-ranked alternative; all are extreme exploratory cases.
- Reported A1 rank-1 switch points are approximately C4 = 0.7987 and C5 = 0.4564.

**Important limitation:** this is sensitivity to criteria weights, not uncertainty in the decision-matrix values. The original Stage 6 report itself identifies further uncertainty testing of estimated costs and CO₂ inputs as future work.

## 10. Streamlit application

### Created files

- `app.py`
- Updated `requirements.txt` with Streamlit
- Updated `README.md`
- Updated `BACKEND_INTEGRATION_GUIDE.md`

### Proposed navigation

1. Overview
2. Problem & Alternatives
3. Data & Inputs
4. AHP Analysis
5. TOPSIS Results
6. Sensitivity
7. About

The input page edits the five-by-five decision matrix and ten upper-triangle pairwise judgments. The Calculate action calls the dynamic backend. The AHP, TOPSIS, sensitivity and recommendation pages use the returned calculation object.

### Runtime limitation

Streamlit was not installed in the provided environment. An installation attempt failed because the environment could not reach the package index. Therefore:
- `app.py` passed Python syntax compilation.
- The dynamic backend and its integration were tested independently.
- The Streamlit process itself was not launched.
- Widget rendering, Streamlit version compatibility and browser interaction remain to be verified in an environment with Streamlit installed.

Launch command after installing requirements:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 11. UI mockups

Four project-specific mockup images were created:
- `01_overview_dashboard.png`
- `02_data_inputs.png`
- `03_analysis_calculations.png`
- `04_final_results.png`

They use the approved project baseline values and illustrate the intended interface. They are design mockups, not screenshots of a live Streamlit session.

## 12. Remaining limitations and recommendations

1. Install Streamlit in an internet-connected environment and run the app end-to-end.
2. Test data-editor behavior and page navigation in a real browser.
3. Keep the hypothetical-data disclaimer visible on result and export screens.
4. Collect actual corridor data before treating the ranking as a real-world recommendation.
5. Review AHP judgments with real decision-makers.
6. Extend uncertainty analysis to decision-matrix estimates, not only weights.
7. Consider a future configurable alternative/criterion count only if the project scope is expanded and the methodology is updated accordingly.

## 13. Final status

| Area | Status |
|---|---|
| Project understanding and requirements mapping | PASS |
| Original baseline pipeline | PASS |
| Stage 5 validation | PASS — 28/28 |
| Stage 6 validation | PASS — 173/173 |
| Dynamic regression tests | PASS — 7/7 |
| Change-based experiments | PASS |
| Independent AHP/TOPSIS validation | PASS |
| Saaty range validation correction | PASS |
| Python syntax compilation | PASS |
| Dynamic CSV runner | PASS |
| Streamlit source implementation | CREATED |
| Streamlit runtime launch | WARNING — environment dependency unavailable |
| UI mockup images | CREATED |

**Conclusion:** The supplied TrafficWise calculation project runs successfully, its baseline AHP/TOPSIS calculations are independently validated, and the dynamic backend responds to tested input changes. A confirmed validation inconsistency was fixed. The Streamlit interface source and visual mockups are prepared, but the UI still needs a live runtime check after Streamlit is installed.
