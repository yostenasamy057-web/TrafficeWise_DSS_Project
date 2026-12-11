"""Reading project inputs. The decision matrix is READ from the Dataset workbook (never typed in)."""
import numpy as np, pandas as pd, openpyxl
import config as cfg

def load_judgments(path=cfg.JUDGMENTS_CSV):
    """Return the 5x5 pairwise matrix built from the 10 approved upper-triangle judgments.
    Diagonal = 1, lower triangle = reciprocal (Saaty rules)."""
    df = pd.read_csv(path)
    ids = cfg.CRITERIA_IDS; n = len(ids)
    A = np.eye(n)
    for _, r in df.iterrows():
        i, j = ids.index(r["row"]), ids.index(r["col"])
        A[i, j] = float(r["value"]); A[j, i] = 1.0 / float(r["value"])
    if len(df) != n * (n - 1) // 2:
        raise ValueError(f"Expected {n*(n-1)//2} judgments, found {len(df)}")
    return A, df

def load_decision_matrix(path=cfg.DATASET_XLSX):
    """Read the Base decision matrix (unrounded) and criterion types from Dataset!C7:G11.
    data_only=True returns the values cached by Excel for the Dataset formulas (full precision)."""
    ws = openpyxl.load_workbook(path, data_only=True)[cfg.DATASET_SHEET]
    codes, names, rows = [], [], []
    for r in range(cfg.DATASET_FIRST_ROW, cfg.DATASET_LAST_ROW + 1):
        code = cfg.ALT_CODE_MAP[ws.cell(r, 1).value]
        codes.append(code)
        names.append(cfg.ALT_NAME_OVERRIDE.get(code, ws.cell(r, 2).value))
        rows.append([float(ws.cell(r, cfg.DATASET_FIRST_COL + k).value) for k in range(5)])
    types_in_file = [str(ws.cell(cfg.DATASET_TYPE_ROW, cfg.DATASET_FIRST_COL + k).value).replace("Type:", "").strip()
                     for k in range(5)]
    X = pd.DataFrame(rows, index=codes, columns=cfg.CRITERIA_IDS)
    return X, names, types_in_file

def load_decision_csv(path=cfg.DECISION_CSV):
    """Read the (rounded-cost) CSV; used only to cross-check the workbook values."""
    df = pd.read_csv(path, encoding="utf-8-sig")
    return df.iloc[:, 2:7].to_numpy(dtype=float)
