"""Compare Python results with the cached values of the Excel workbook (read-only)."""
import numpy as np, pandas as pd, openpyxl
import config as cfg

def _block(ws, top, left, nrows, ncols):
    return np.array([[ws.cell(top + i, left + j).value for j in range(ncols)] for i in range(nrows)], dtype=float)

def compare(ahp, tops, A, X, path=cfg.EXCEL_RESULTS):
    wb = openpyxl.load_workbook(path, data_only=True)
    rows = []
    def add(sheet, item, cells, excel, py):
        excel, py = np.atleast_1d(excel).ravel(), np.atleast_1d(py).ravel()
        for k, (e, p) in enumerate(zip(excel, py)):
            rows.append(dict(sheet=sheet, item=item, element=k + 1, excel=e, python=p,
                             abs_diff=abs(e - p), rel_diff=abs(e - p) / max(1.0, abs(p)),
                             within_tol=abs(e - p) <= cfg.TOL_EXCEL * max(1.0, abs(p))))
    S = lambda n: wb[n]
    # AHP
    add("AHP_Pairwise", "pairwise matrix", "B5:F9", _block(S("AHP_Pairwise"), 5, 2, 5, 5), A)
    add("AHP_Pairwise", "column sums", "B10:F10", _block(S("AHP_Pairwise"), 10, 2, 1, 5), ahp["col_sums"])
    add("AHP_Normalization", "normalized matrix", "B5:F9", _block(S("AHP_Normalization"), 5, 2, 5, 5), ahp["Anorm"])
    add("AHP_Weights", "weights", "E5:E9", _block(S("AHP_Weights"), 5, 5, 5, 1), ahp["weights"])
    c = S("AHP_Consistency")
    add("AHP_Consistency", "weighted sum vector", "B9:B13", _block(c, 9, 2, 5, 1), ahp["wsv"])
    add("AHP_Consistency", "consistency vector", "D9:D13", _block(c, 9, 4, 5, 1), ahp["cv"])
    add("AHP_Consistency", "lambda_max", "B16", c["B16"].value, ahp["lambda_max"])
    add("AHP_Consistency", "CI", "B17", c["B17"].value, ahp["CI"])
    add("AHP_Consistency", "RI", "B18", c["B18"].value, ahp["RI"])
    add("AHP_Consistency", "CR", "B19", c["B19"].value, ahp["CR"])
    # TOPSIS
    add("TOPSIS_Decision_Matrix", "decision matrix", "C8:G12", _block(S("TOPSIS_Decision_Matrix"), 8, 3, 5, 5), X.to_numpy())
    add("TOPSIS_Normalization", "vector lengths", "C12:G12", _block(S("TOPSIS_Normalization"), 12, 3, 1, 5), tops["denom"])
    add("TOPSIS_Normalization", "normalized matrix", "C16:G20", _block(S("TOPSIS_Normalization"), 16, 3, 5, 5), tops["R"])
    add("TOPSIS_Weighted_Matrix", "weighted matrix", "C9:G13", _block(S("TOPSIS_Weighted_Matrix"), 9, 3, 5, 5), tops["V"])
    add("TOPSIS_Ideal_Solutions", "A+", "C6:G6", _block(S("TOPSIS_Ideal_Solutions"), 6, 3, 1, 5), tops["A_plus"])
    add("TOPSIS_Ideal_Solutions", "A-", "C7:G7", _block(S("TOPSIS_Ideal_Solutions"), 7, 3, 1, 5), tops["A_minus"])
    add("TOPSIS_Distances", "S+", "I6:I10", _block(S("TOPSIS_Distances"), 6, 9, 5, 1), tops["S_plus"])
    add("TOPSIS_Distances", "S-", "I14:I18", _block(S("TOPSIS_Distances"), 14, 9, 5, 1), tops["S_minus"])
    add("TOPSIS_Ranking", "closeness coefficient", "E5:E9", _block(S("TOPSIS_Ranking"), 5, 5, 5, 1), tops["CC"])
    add("TOPSIS_Ranking", "final rank", "F5:F9", _block(S("TOPSIS_Ranking"), 5, 6, 5, 1), tops["rank"])
    return pd.DataFrame(rows)
