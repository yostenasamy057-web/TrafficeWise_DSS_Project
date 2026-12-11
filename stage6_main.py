"""Entry point for Stage 6.   python stage6_main.py            -> runs the tasks implemented so far
                                  python stage6_main.py --task 6.1 -> runs only Task 6.1
                                  python stage6_main.py --all      -> runs all tasks in order, stops at the first failed validation
Reads Stage 5 results (read-only) and writes ONLY into results/stage6_results_comparison/."""
import argparse, sys
import pandas as pd
import stage6_config as s6
import stage6_load as ld
import stage6_analysis as an
import stage6_validation as val
import stage6_report as rep

def task_6_1():
    s6.STAGE6_DIR.mkdir(parents=True, exist_ok=True)
    hashes_now = ld.file_hashes()
    hashes_saved, first_run = ld.save_or_load_manifest(hashes_now)

    w, X, rk = ld.load_stage5()                 # approved Stage 5 results
    base = ld.recompute_baseline(w, X)          # re-run Stage 5 run_topsis() as a check
    final, best = an.task_6_1_extract(rk)       # Task 6.1 itself

    final.to_csv(s6.STAGE6_DIR / "final_ranking.csv", index=False)
    best.to_csv(s6.STAGE6_DIR / "best_alternative.csv", index=False)

    checks = val.checks_task_6_1(w, X, rk, base, final, best, ld.file_hashes(), hashes_saved, first_run)

    pd.options.display.float_format = "{:.4f}".format      # rounding for DISPLAY only
    print("\nTASK 6.1 - FINAL RANKING (from Stage 5 TOPSIS results)\n")
    print(final.to_string(index=False))
    b = best.iloc[0]
    print(f"\nBEST ALTERNATIVE: {b['Alt_ID']} - {b['Alternative']}  (CC = {b['CC']:.4f})")
    print(f"Margin over runner-up {b['Runner_up_ID']}: {b['CC_margin_over_runner_up']:.4f}")
    print("\nVALIDATION")
    for n, ok, d in checks: print(f"  [{'PASS' if ok else 'FAIL'}] {n}" + (f"  ({d})" if d else ""))
    print(f"\n{sum(ok for _, ok, _ in checks)}/{len(checks)} checks passed. Outputs in {s6.STAGE6_DIR}")
    return all(ok for _, ok, _ in checks)


def task_6_2():
    import numpy as np
    s6.STAGE6_DIR.mkdir(parents=True, exist_ok=True)
    t61 = lambda: {f: val.sha(s6.STAGE6_DIR / f) for f in ("final_ranking.csv", "best_alternative.csv")}
    t61_before = t61()                                   # fingerprints of the completed Task 6.1 outputs
    s5_saved, _ = ld.save_or_load_manifest(ld.file_hashes())

    w, X, rk = ld.load_stage5()
    names = rk["Alternative"].to_dict()
    long, ranks, sw = an.task_6_2_analyze(X, names)

    long.to_csv(s6.STAGE6_DIR / "criteria_performance.csv", index=False)
    ranks.to_csv(s6.STAGE6_DIR / "performance_ranks_matrix.csv")
    sw.to_csv(s6.STAGE6_DIR / "strengths_weaknesses.csv", index=False)
    md = s6.STAGE6_DIR / "task_6_2_analysis.md"
    rep.write_task_6_2_md(long, ranks, sw, X, md)

    checks = val.checks_task_6_2(X, long, ranks, sw, md, ld.file_hashes(), s5_saved, t61_before, t61())

    pd.options.display.float_format = "{:.4f}".format
    print("\nTASK 6.2 - RANK OF EACH ALTERNATIVE ON EACH CRITERION (1 = best, direction respected)\n")
    print(ranks.to_string())
    print("\nSTRENGTHS / WEAKNESSES (rule: rank 1-2 strength, rank 4-5 weakness)\n")
    print(sw[["Alt_ID", "Strengths", "Weaknesses", "Best_on", "Worst_on"]].to_string(index=False))
    print("\nVALIDATION")
    for n, ok, d in checks: print(f"  [{'PASS' if ok else 'FAIL'}] {n}" + (f"  ({d})" if d else ""))
    print(f"\n{sum(ok for _, ok, _ in checks)}/{len(checks)} checks passed. Outputs in {s6.STAGE6_DIR}")
    return all(ok for _, ok, _ in checks)

EARLY_OUTPUTS = ("final_ranking.csv", "best_alternative.csv", "criteria_performance.csv", "performance_ranks_matrix.csv",
                 "strengths_weaknesses.csv", "task_6_2_analysis.md", "stage5_file_hashes.csv")

def task_6_3():
    s6.STAGE6_DIR.mkdir(parents=True, exist_ok=True)
    early = lambda: {f: val.sha(s6.STAGE6_DIR / f) for f in EARLY_OUTPUTS}
    early_before = early()                                    # fingerprints of completed Task 6.1 / 6.2 outputs
    s5_saved, _ = ld.save_or_load_manifest(ld.file_hashes())

    w, X, rk = ld.load_stage5()
    names = rk["Alternative"].to_dict()
    long, tot, t = an.task_6_3_contributions(X, w, names)
    p12, p34 = an.task_6_3_pair(long, "A1", "A2"), an.task_6_3_pair(long, "A3", "A4")

    long.to_csv(s6.STAGE6_DIR / "distance_contributions.csv", index=False)
    tot.to_csv(s6.STAGE6_DIR / "distance_totals.csv", index=False)
    pd.concat([p12.rename(columns=lambda c: c), p34], ignore_index=True).to_csv(s6.STAGE6_DIR / "pair_comparisons.csv", index=False)
    md = s6.STAGE6_DIR / "task_6_3_explanation.md"
    rep.write_task_6_3_md(long, tot, p12, p34, w, t, md)

    checks = val.checks_task_6_3(X, w, long, tot, p12, p34, t, md, ld.file_hashes(), s5_saved, early_before, early())

    pd.options.display.float_format = "{:.6f}".format
    a1 = long[long.Alt_ID == "A1"].set_index("Criterion_ID")
    print("\nTASK 6.3 - A1: CONTRIBUTION OF EACH CRITERION TO S+^2 AND S-^2\n")
    print(a1[["Weight", "Sq_to_A_plus", "Share_of_S_plus_sq", "Sq_to_A_minus", "Share_of_S_minus_sq"]].to_string())
    print("\nTOTALS (all alternatives)\n")
    print(tot[["Alt_ID", "S_plus", "S_minus", "CC", "Rank", "Largest_S_plus_criterion", "Largest_S_minus_criterion"]].to_string(index=False))
    print("\nVALIDATION")
    for n, ok, d in checks: print(f"  [{'PASS' if ok else 'FAIL'}] {n}" + (f"  ({d})" if d else ""))
    print(f"\n{sum(ok for _, ok, _ in checks)}/{len(checks)} checks passed. Outputs in {s6.STAGE6_DIR}")
    return all(ok for _, ok, _ in checks)

EARLY_OUTPUTS_6_4 = EARLY_OUTPUTS + ("distance_contributions.csv", "distance_totals.csv", "pair_comparisons.csv", "task_6_3_explanation.md")

def task_6_4():
    s6.STAGE6_DIR.mkdir(parents=True, exist_ok=True)
    early = lambda: {f: val.sha(s6.STAGE6_DIR / f) for f in EARLY_OUTPUTS_6_4}
    early_before = early()                                   # fingerprints of completed Task 6.1-6.3 outputs
    s5_saved, _ = ld.save_or_load_manifest(ld.file_hashes())

    w, X, rk = ld.load_stage5()
    A_df, Anorm_df, wt, cons = ld.load_stage5_ahp()
    trace, crcc, facts = an.task_6_4_build(A_df, X, rk)
    general = pd.DataFrame(rep.GENERAL_COMPARISON, columns=["Scope", "Aspect", "AHP", "TOPSIS"])

    general.to_csv(s6.STAGE6_DIR / "ahp_vs_topsis_comparison.csv", index=False)
    trace.to_csv(s6.STAGE6_DIR / "ahp_weights_to_topsis_trace.csv", index=False)
    crcc.to_csv(s6.STAGE6_DIR / "cr_vs_cc_comparison.csv", index=False)
    md = s6.STAGE6_DIR / "task_6_4_comparison.md"
    rep.write_task_6_4_md(trace, crcc, facts, md)

    checks = val.checks_task_6_4(A_df, Anorm_df, wt, cons, X, rk, trace, crcc, facts, general, md, ld.file_hashes(), s5_saved, early_before, early())

    pd.options.display.float_format = "{:.6f}".format
    print("\nTASK 6.4 - FROM AHP WEIGHT TO TOPSIS WEIGHTED VALUE (alternative A1)\n")
    print(trace[["Criterion_ID", "AHP_weight", "A1_raw_value", "A1_normalized_r", "A1_weighted_v"]].to_string(index=False))
    print(f"\nCR (AHP) = {facts['ahp']['CR']:.6f}   |   CC (TOPSIS): " + ", ".join(f"{a} {v:.4f}" for a, v in facts['CC'].items()))
    print("\nVALIDATION")
    for n, ok, d in checks: print(f"  [{'PASS' if ok else 'FAIL'}] {n}" + (f"  ({d})" if d else ""))
    print(f"\n{sum(ok for _, ok, _ in checks)}/{len(checks)} checks passed. Outputs in {s6.STAGE6_DIR}")
    return all(ok for _, ok, _ in checks)

EARLY_OUTPUTS_6_5 = EARLY_OUTPUTS_6_4 + ("ahp_vs_topsis_comparison.csv", "ahp_weights_to_topsis_trace.csv", "cr_vs_cc_comparison.csv", "task_6_4_comparison.md")

def task_6_5():
    import stage6_charts as ch
    s6.STAGE6_DIR.mkdir(parents=True, exist_ok=True)
    early = lambda: {f: val.sha(s6.STAGE6_DIR / f) for f in EARLY_OUTPUTS_6_5}
    early_before = early()                                   # fingerprints of completed Task 6.1-6.4 outputs
    s5_saved, _ = ld.save_or_load_manifest(ld.file_hashes())

    S, figs, plotted = ch.build_all()                        # charts drawn ONLY from approved result CSVs
    ch.save_all(figs)
    chart_csv = s6.CHARTS_DIR / "chart_data.csv"
    plotted.to_csv(chart_csv, index=False)
    md = s6.STAGE6_DIR / "task_6_5_charts.md"
    rep.write_task_6_5_md(S, md)

    checks = val.checks_task_6_5(S, figs, plotted, chart_csv, ld.file_hashes(), s5_saved, early_before, early())
    import matplotlib.pyplot as plt; plt.close("all")

    print("\nTASK 6.5 - CHARTS SAVED IN", s6.CHARTS_DIR)
    for fn in figs: print("  ", fn)
    print("\nVALIDATION")
    for n, ok, d in checks: print(f"  [{'PASS' if ok else 'FAIL'}] {n}" + (f"  ({d})" if d else ""))
    print(f"\n{sum(ok for _, ok, _ in checks)}/{len(checks)} checks passed. Outputs in {s6.STAGE6_DIR}")
    return all(ok for _, ok, _ in checks)

CHART_FILES_6_5 = ("chart1_criteria_weights.png", "chart2_closeness_coefficients.png", "chart3_final_ranking.png",
                   "chart4_distances_to_ideals.png", "chart5_distance_contributions.png", "chart6_rank_heatmap.png", "chart_data.csv")
EARLY_OUTPUTS_6_6 = EARLY_OUTPUTS_6_5 + ("task_6_5_charts.md",) + tuple("charts/" + f for f in CHART_FILES_6_5)

def task_6_6():
    import matplotlib.pyplot as plt
    import stage6_sensitivity as sn
    import stage6_sens_charts as sc
    s6.STAGE6_DIR.mkdir(parents=True, exist_ok=True); s6.SENS_DIR.mkdir(parents=True, exist_ok=True)
    early = lambda: {f: val.sha(s6.STAGE6_DIR / f) for f in EARLY_OUTPUTS_6_6}
    early_before = early()                                   # fingerprints of completed Task 6.1-6.5 outputs
    s5_saved, _ = ld.save_or_load_manifest(ld.file_hashes())

    w, X, rk = ld.load_stage5()
    w0 = w.to_numpy(float)
    R = sn.run_all(X, w0)                                    # decision matrix and types unchanged; only the weights vary
    files = {"sensitivity_baseline.csv": (R["baseline"], s6.SENS_DIR / "sensitivity_baseline.csv"),
             "set_A_one_at_a_time.csv": (R["A"], s6.SENS_DIR / "set_A_one_at_a_time.csv"),
             "set_B_weight_sweep.csv": (R["B"], s6.SENS_DIR / "set_B_weight_sweep.csv"),
             "set_B_switch_points.csv": (R["switch"], s6.SENS_DIR / "set_B_switch_points.csv"),
             "set_C_named_perspectives.csv": (R["C"], s6.SENS_DIR / "set_C_named_perspectives.csv"),
             "sensitivity_summary.csv": (R["summary"], s6.SENS_DIR / "sensitivity_summary.csv")}
    for df, path in files.values(): df.to_csv(path, index=False)
    f1 = sc.build_sweeps(R, w0); f2, _ = sc.build_rank_map(R)
    figs = {"sens1_setB_weight_sweeps.png": f1, "sens2_rank_map_sets_A_C.png": f2}
    sc.save(figs)
    md = s6.STAGE6_DIR / "task_6_6_sensitivity.md"
    rep.write_task_6_6_md(R, w0, md)

    checks = val.checks_task_6_6(R, X, w0, rk, figs, files, md, ld.file_hashes(), s5_saved, early_before, early())
    plt.close("all")

    pd.options.display.float_format = "{:.4f}".format
    print("\nTASK 6.6 - SENSITIVITY OF THE RANKING TO THE CRITERIA WEIGHTS (baseline: " + R["base"]["order"] + ")\n")
    print(R["summary"][["Set", "Scenarios", "Top_alt_changed", "Top_alt_unchanged", "Full_order_changed", "Smallest_top_margin"]].to_string(index=False))
    sp = R["switch"][R["switch"].First_top_change_weight.notna()]
    print("\nRANK-1 SWITCH POINTS (weight at which A1 stops being first)")
    print(sp[["Criterion", "Direction", "First_top_change_weight", "New_top_alt", "Top_change_class"]].to_string(index=False) if len(sp) else "  none in the scanned range")
    print("\nVALIDATION")
    for n, ok, d in checks: print(f"  [{'PASS' if ok else 'FAIL'}] {n}" + (f"  ({d})" if d else ""))
    print(f"\n{sum(ok for _, ok, _ in checks)}/{len(checks)} checks passed. Outputs in {s6.STAGE6_DIR}")
    return all(ok for _, ok, _ in checks)

SENS_FILES_6_6 = ("sensitivity_baseline.csv", "set_A_one_at_a_time.csv", "set_B_weight_sweep.csv", "set_B_switch_points.csv",
                  "set_C_named_perspectives.csv", "sensitivity_summary.csv")
EARLY_OUTPUTS_6_7 = EARLY_OUTPUTS_6_6 + ("task_6_6_sensitivity.md", "charts/sens1_setB_weight_sweeps.png",
                                         "charts/sens2_rank_map_sets_A_C.png") + tuple("sensitivity/" + f for f in SENS_FILES_6_6)

def task_6_7():
    import stage6_final as fin
    s6.STAGE6_DIR.mkdir(parents=True, exist_ok=True)
    early = lambda: {f: val.sha(s6.STAGE6_DIR / f) for f in EARLY_OUTPUTS_6_7}
    early_before = early()                                   # fingerprints of completed Task 6.1-6.6 outputs
    s5_saved, _ = ld.save_or_load_manifest(ld.file_hashes())
    F = fin.build(fin.load_inputs())                         # read-only: approved outputs only, no new scenarios
    df, csv_path, md_path = fin.write_outputs(F)
    w, X, rk = ld.load_stage5()
    checks = val.checks_task_6_7(F, df, csv_path, md_path, w, X, rk, ld.file_hashes(), s5_saved, early_before, early())
    print("\nTASK 6.7 - FINAL RECOMMENDATION:", F["top"], F["alt_name"][F["top"]], f"(CC = {F['top_row']['CC']:.4f})\n")
    for g, st in F["rob"].items(): print(f"  {g}: {st['unchanged']}/{st['n']} keep {F['top']} first")
    print("\nVALIDATION")
    for n, ok, d in checks: print(f"  [{'PASS' if ok else 'FAIL'}] {n}" + (f"  ({d})" if d else ""))
    print(f"\n{sum(ok for _, ok, _ in checks)}/{len(checks)} checks passed. Outputs in {s6.STAGE6_DIR}")
    return all(ok for _, ok, _ in checks)

TASKS = {"6.1": task_6_1, "6.2": task_6_2, "6.3": task_6_3, "6.4": task_6_4, "6.5": task_6_5, "6.6": task_6_6, "6.7": task_6_7}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    grp = ap.add_mutually_exclusive_group()
    grp.add_argument("--task", choices=list(TASKS), default=None)
    grp.add_argument("--all", action="store_true", help="run every implemented task in order; stop at the first failure")
    args = ap.parse_args()
    if args.all:                                   # --all: sequential, validate after each task, stop at the first failure
        for t in TASKS:
            print(f"\n{'=' * 70}\nRunning Task {t}\n{'=' * 70}")
            if not TASKS[t]():
                print(f"\nSTOPPED: Task {t} has a failed validation check. Later tasks were not run.")
                sys.exit(1)
        print(f"\nALL TASKS ({', '.join(TASKS)}) PASSED their validation checks.")
        sys.exit(0)
    ok = True
    for t in ([args.task] if args.task else list(TASKS)):
        ok = TASKS[t]() and ok
    sys.exit(0 if ok else 1)
