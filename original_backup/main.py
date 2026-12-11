"""Entry point:  python main.py
Pipeline: load inputs -> validate inputs -> AHP -> TOPSIS -> validate -> compare with Excel -> write results/report."""
import sys, numpy as np, pandas as pd
import config as cfg
from data_loader import load_judgments, load_decision_matrix, load_decision_csv
from ahp import run_ahp
from topsis import run_topsis
from validation import validate_inputs, validate_ahp, validate_topsis
from compare_excel import compare
from report import save_results, write_report

def main():
    A, _ = load_judgments()
    X, names, types_in_file = load_decision_matrix()
    csv_matrix = load_decision_csv()

    checks = validate_inputs(A, X, types_in_file, csv_matrix)
    ahp = run_ahp(A)
    checks += validate_ahp(ahp)
    tops = run_topsis(X.to_numpy(), ahp["weights"], cfg.CRITERIA_TYPES)
    checks += validate_topsis(tops, X, ahp["weights"], cfg.CRITERIA_TYPES)

    rk = save_results(ahp, tops, X, names)
    cmp_df = compare(ahp, tops, A, X)
    cmp_df.to_csv(cfg.RESULTS_DIR / "python_vs_excel_comparison.csv", index=False)
    rep = write_report(ahp, tops, X, names, checks, cmp_df)

    pd.options.display.float_format = "{:.6f}".format   # rounding for DISPLAY only
    print("AHP weights:", dict(zip(cfg.CRITERIA_IDS, np.round(ahp["weights"], 6))))
    print(f"lambda_max={ahp['lambda_max']:.6f} CI={ahp['CI']:.6f} RI={ahp['RI']} CR={ahp['CR']:.6f}")
    print(rk.sort_values("Rank").to_string())
    print(f"Validation: {sum(ok for _, ok, _ in checks)}/{len(checks)} checks passed")
    print(f"Excel comparison: {int((~cmp_df['within_tol']).sum())} of {len(cmp_df)} values outside tolerance; "
          f"max abs diff = {cmp_df['abs_diff'].max():.2e}, max rel diff = {cmp_df['rel_diff'].max():.2e}")
    print("Report:", rep)
    failed = [n for n, ok, _ in checks if not ok]
    if failed: print("FAILED CHECKS:", failed); sys.exit(1)

if __name__ == "__main__":
    main()
