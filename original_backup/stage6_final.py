"""Task 6.7 - Final recommendation.

This module only READS approved outputs (Stage 5 weights, Tasks 6.1, 6.2 and 6.6 files) and WRITES two new files:
    results/stage6_results_comparison/final_recommendation.csv
    results/stage6_results_comparison/task_6_7_final_recommendation.md
It does not run TOPSIS or AHP, does not run new scenarios and does not change any matrix value. Every number in the
report is taken from, or counted in, an existing approved file."""
import pandas as pd
import stage6_config as s6

D = s6.STAGE6_DIR
SENS = s6.SENS_DIR
CRIT = ["C1", "C2", "C3", "C4", "C5"]
MODERATE, PERSP, EXTREME = "Moderate weight variations", "Alternative decision-maker perspectives", "Extreme exploratory scenarios"

CSV_COLUMNS = ["Row_type", "Row_ID", "Alt_ID", "Alternative", "Rank", "CC", "CC_gap_to_next_rank",
               "Criteria_first_or_second", "Criteria_ranked_4_or_5", "Cost_EGP", "Cost_rank", "Safety_value", "Safety_rank",
               "CO2_value", "CO2_rank", "Role_in_recommendation",
               "N_scenarios", "N_rank1_unchanged", "N_rank1_changed", "N_full_order_changed", "Smallest_rank1_margin",
               "Statement", "Source_files"]

ROLE = {"A1": "RECOMMENDED under the approved baseline assumptions",
        "A2": "Runner-up: cheapest option, weaker on Safety and CO2",
        "A5": "Third: low cost, but last on Traffic Reduction and Travel Time",
        "A3": "Fourth: no strength on any criterion in this dataset",
        "A4": "Fifth overall: best on Safety and CO2, but by far the highest estimated cost"}


def _nm(c): return c.replace("CO2", "CO₂")


def _fmt(cid, v):
    if cid == "C1": return f"{v / 1e6:,.2f} M EGP"
    if cid in ("C2", "C5"): return f"{v * 100:.0f}%"
    if cid == "C3": return f"{v:.1f} min"
    return f"{v:.0f}"


def load_inputs():
    """Read the approved result files (read-only)."""
    return {"final": pd.read_csv(D / "final_ranking.csv"), "best": pd.read_csv(D / "best_alternative.csv"),
            "perf": pd.read_csv(D / "criteria_performance.csv"), "sw": pd.read_csv(D / "strengths_weaknesses.csv"),
            "weights": pd.read_csv(s6.S5_WEIGHTS, index_col=0),
            "A": pd.read_csv(SENS / "set_A_one_at_a_time.csv"), "B": pd.read_csv(SENS / "set_B_weight_sweep.csv"),
            "C": pd.read_csv(SENS / "set_C_named_perspectives.csv"), "switch": pd.read_csv(SENS / "set_B_switch_points.csv"),
            "summary": pd.read_csv(SENS / "sensitivity_summary.csv")}


def _group_stats(df, top):
    return {"n": len(df), "unchanged": int((df["Top_alt"] == top).sum()), "changed": int((df["Top_alt"] != top).sum()),
            "order_changed": int(df["Order_changed"].sum()), "min_margin": float(df["CC_margin_top_vs_second"].min())}


def build(I):
    """Collect every fact the report needs from the approved files."""
    F = {"I": I}
    fin = I["final"].sort_values("Rank").reset_index(drop=True)
    F["final"] = fin
    top = fin.loc[0, "Alt_ID"]
    F["top"], F["top_row"], F["second"] = top, fin.loc[0], fin.loc[1]
    perf = I["perf"]
    F["val"] = perf.pivot(index="Alt_ID", columns="Criterion_ID", values="Value")
    F["rnk"] = perf.pivot(index="Alt_ID", columns="Criterion_ID", values="Rank_on_criterion").astype(int)
    F["ctype"] = perf.drop_duplicates("Criterion_ID").set_index("Criterion_ID")["Type"].to_dict()
    F["cname"] = perf.drop_duplicates("Criterion_ID").set_index("Criterion_ID")["Criterion"].to_dict()
    F["alt_name"] = fin.set_index("Alt_ID")["Alternative"].to_dict()
    F["w"] = I["weights"]["Weight"].to_dict()
    # ---- trade-offs of every alternative against the recommended one (from the values and the Cost/Benefit type)
    vs = {}
    for a in fin["Alt_ID"]:
        if a == top: continue
        better, worse, tie = [], [], []
        for c in CRIT:
            x, y = F["val"].loc[a, c], F["val"].loc[top, c]
            if x == y: tie.append(c)
            elif (x < y) == (F["ctype"][c] == "Cost"): better.append(c)
            else: worse.append(c)
        vs[a] = {"better": better, "worse": worse, "tie": tie}
    F["vs"] = vs
    # ---- robustness groups, counted from the scenario files (not from the summary file)
    A, B, C = I["A"], I["B"], I["C"]
    inrange = B[B["Scenario_class"].str.startswith("within")]
    extreme = B[B["Scenario_class"] == "exploratory (extreme)"]
    F["rob"] = {MODERATE: _group_stats(pd.concat([A, inrange]), top), PERSP: _group_stats(C, top),
                EXTREME: _group_stats(extreme, top)}
    allsc = pd.concat([A, B, C])
    F["rob_all"] = _group_stats(allsc, top)
    lost = allsc[allsc["Top_alt"] != top]
    F["lost"] = lost[["Scenario_ID", "Top_alt", "CC_margin_top_vs_second", "Scenario_class"]].reset_index(drop=True)
    F["C"] = C
    sp = I["switch"]
    F["sw_top"] = sp[sp["First_top_change_weight"].notna()].reset_index(drop=True)
    F["sw_order"] = sp[sp["First_order_change_weight"].notna()].reset_index(drop=True)
    return F


# ------------------------------------------------------------------------------------------------ CSV
def build_csv(F):
    rows, fin, perf = [], F["final"], F["I"]["perf"]
    sw = F["I"]["sw"].set_index("Alt_ID")
    val, rnk = F["val"], F["rnk"]
    for _, r in fin.iterrows():
        a = r["Alt_ID"]
        top2 = ", ".join(c for c in CRIT if rnk.loc[a, c] <= 2) or "none"
        low = ", ".join(c for c in CRIT if rnk.loc[a, c] >= 4) or "none"
        rows.append({"Row_type": "ALTERNATIVE", "Row_ID": a, "Alt_ID": a, "Alternative": r["Alternative"], "Rank": int(r["Rank"]),
                     "CC": r["CC"], "CC_gap_to_next_rank": r["CC_gap_to_next_rank"],
                     "Criteria_first_or_second": top2, "Criteria_ranked_4_or_5": low,
                     "Cost_EGP": val.loc[a, "C1"], "Cost_rank": rnk.loc[a, "C1"],
                     "Safety_value": val.loc[a, "C4"], "Safety_rank": rnk.loc[a, "C4"],
                     "CO2_value": val.loc[a, "C5"], "CO2_rank": rnk.loc[a, "C5"],
                     "Role_in_recommendation": ROLE.get(a, ""),
                     "Source_files": "final_ranking.csv; criteria_performance.csv; strengths_weaknesses.csv"})
    t = F["top_row"]
    rows.append({"Row_type": "RECOMMENDATION", "Row_ID": "RECOMMENDATION", "Alt_ID": F["top"], "Alternative": t["Alternative"],
                 "Rank": int(t["Rank"]), "CC": t["CC"], "CC_gap_to_next_rank": t["CC_gap_to_next_rank"],
                 "Statement": ("Recommended under the approved baseline assumptions (approved AHP weights, literature-informed decision matrix "
                               "for a hypothetical Greater Cairo corridor). Not guaranteed to be the best real-world solution."),
                 "Source_files": "best_alternative.csv; final_ranking.csv"})
    for g, s in F["rob"].items():
        rows.append({"Row_type": "ROBUSTNESS_GROUP", "Row_ID": g, "N_scenarios": s["n"], "N_rank1_unchanged": s["unchanged"],
                     "N_rank1_changed": s["changed"], "N_full_order_changed": s["order_changed"], "Smallest_rank1_margin": s["min_margin"],
                     "Statement": "Hypothetical what-if weight scenarios (Task 6.6); not forecasts.",
                     "Source_files": "sensitivity/set_A_one_at_a_time.csv; set_B_weight_sweep.csv; set_C_named_perspectives.csv"})
    s = F["rob_all"]
    rows.append({"Row_type": "ROBUSTNESS_TOTAL", "Row_ID": "All scenarios", "N_scenarios": s["n"], "N_rank1_unchanged": s["unchanged"],
                 "N_rank1_changed": s["changed"], "N_full_order_changed": s["order_changed"], "Smallest_rank1_margin": s["min_margin"],
                 "Statement": "Rank 1 lost only in extreme exploratory scenarios, always to " + ", ".join(sorted(set(F["lost"]["Top_alt"]))) + ".",
                 "Source_files": "sensitivity/sensitivity_summary.csv"})
    return pd.DataFrame(rows).reindex(columns=CSV_COLUMNS)


# ------------------------------------------------------------------------------------------------ report
def _list(ids, F):
    return ", ".join(f"{c} {_nm(F['cname'][c])}" for c in ids) if ids else "none"


def build_md(F):
    I, fin, val, rnk, w = F["I"], F["final"], F["val"], F["rnk"], F["w"]
    top, t, sec = F["top"], F["top_row"], F["second"]
    tn = F["alt_name"][top]
    rob, ra = F["rob"], F["rob_all"]
    nm = F["alt_name"]
    L = []
    P = L.append
    sp = F["sw_top"]

    P("# Task 6.7 - Final Recommendation\n")
    P(f"*Scope note: {s6.SCENARIO_NOTE}*\n")
    P("**How to read this report.** It synthesizes the approved results of Stage 5 and Tasks 6.1-6.6. It contains no new calculation: "
      "every number is read from, or counted in, an approved output file (listed in section 4). Statements marked **[Evidence]** come from those files; "
      "statements marked **[Judgment]** are our reading of the evidence.\n")

    # 1
    P("## 1. Recommendation at a glance\n")
    P(f"**Recommended alternative: {top} {tn}** (TOPSIS CC = {t['CC']:.4f}, rank 1 of 5; margin over the runner-up {sec['Alt_ID']} {sec['Alternative']} = {t['CC_gap_to_next_rank']:.4f}).\n")
    P(f"**Why, in one sentence.** {top} is best on Traffic Reduction and Travel Time, second on Safety and CO₂ reduction, has no weakness on any criterion, "
      f"and costs only {_fmt('C1', val.loc[top, 'C1'])}, so it is the alternative closest to the ideal solution under the approved weights.\n")
    P(f"**How robust.** {top} stayed first in {ra['unchanged']} of {ra['n']} hypothetical weight scenarios, including all {rob[MODERATE]['n']} moderate variations and all {rob[PERSP]['n']} "
      f"alternative perspectives; it lost first place only in {ra['changed']} extreme exploratory scenarios (all to {', '.join(sorted(set(F['lost']['Top_alt'])))}).\n")
    P("> **Important qualification.** This is a recommendation *under the approved baseline assumptions* (the approved AHP weights and the literature-informed decision matrix). "
      "It is not a guarantee that the alternative is the best real-world solution, and it must not be read as a forecast of measured results.\n")

    # 2
    P("## 2. Scope and basis [Evidence]\n")
    P("- **Setting.** A hypothetical Alexandria traffic authority. The data describe a Greater Cairo corridor scenario; they are literature-informed estimates and assumptions, **not** field measurements and **not** measured Alexandria traffic conditions.")
    P("- **Method.** AHP gives the criteria weights; TOPSIS ranks the alternatives (Stage 5). Tasks 6.1-6.6 describe, explain, compare, chart and stress-test that ranking.")
    P("- **Weights.** The weights are the project's approved AHP weights (from our approved pairwise judgments, CR = 0.0022). We do not claim that a real traffic authority assigned them.")
    wl = "; ".join(f"{c} {_nm(F['cname'][c])} {w[c]:.4f}" for c in CRIT)
    P(f"- **Approved weights:** {wl}.")
    P("- **What the ranking means.** The ranking is conditional on the approved criteria, weights, decision matrix and assumptions. The sensitivity scenarios of Task 6.6 are hypothetical what-if tests, not forecasts and not new stakeholder judgments.\n")

    # 3 ranking
    P("## 3. Why " + top + " is preferred [Evidence]\n")
    P("### 3.1 Final ranking (Task 6.1)\n")
    P("| Rank | Alternative | CC | S+ | S- | Gap to the next rank |\n|---|---|---|---|---|---|")
    for _, r in fin.iterrows():
        gap = "-" if pd.isna(r["CC_gap_to_next_rank"]) else f"{r['CC_gap_to_next_rank']:.4f}"
        P(f"| {int(r['Rank'])} | {r['Alt_ID']} {r['Alternative']} | {r['CC']:.6f} | {r['S_plus']:.4f} | {r['S_minus']:.4f} | {gap} |")
    P("")
    P(f"CC is the closeness to the ideal solution (0 = worst, 1 = best). {top} has the smallest distance to the ideal (S+ = {t['S_plus']:.4f}) and the largest distance from the worst solution (S- = {t['S_minus']:.4f}).\n")
    P("### 3.2 Performance on each criterion, with rank in brackets (Task 6.2)\n")
    P("| Alternative | " + " | ".join(f"{c} {_nm(F['cname'][c])} ({F['ctype'][c]})" for c in CRIT) + " |\n|---|" + "---|" * 5)
    for a in fin["Alt_ID"]:
        P(f"| {a} {nm[a]} | " + " | ".join(f"{_fmt(c, val.loc[a, c])} ({rnk.loc[a, c]})" for c in CRIT) + " |")
    P("")
    P("Cost criteria: lower is better. Benefit criteria: higher is better. Ties share the better rank.\n")

    # 4 evidence trail
    P("## 4. Evidence trail\n")
    P("| Claim in this report | Task | Source file |\n|---|---|---|")
    P("| Approved weights and consistency | Stage 5 | `results/ahp_weights.csv` |")
    P(f"| {top} ranks first; CC, S+, S-, gaps | 6.1 | `final_ranking.csv`, `best_alternative.csv` |")
    P("| Performance values and ranks on each criterion; strengths and weaknesses | 6.2 | `criteria_performance.csv`, `strengths_weaknesses.csv`, `task_6_2_analysis.md` |")
    P("| Why the distances look as they do (cost effect, w² effect) | 6.3 | `task_6_3_explanation.md`, `distance_contributions.csv` |")
    P("| Roles of AHP and TOPSIS | 6.4 | `task_6_4_comparison.md` |")
    P("| Charts | 6.5 | `charts/chart1` to `chart6`, `task_6_5_charts.md` |")
    P("| Robustness of the ranking to the weights | 6.6 | `sensitivity/*.csv`, `task_6_6_sensitivity.md`, `charts/sens1`, `sens2` |\n")

    # 5 strengths / weaknesses
    P(f"## 5. Strengths and weaknesses of {top} [Evidence]\n")
    srt = F["I"]["sw"].set_index("Alt_ID").loc[top]
    P(f"- **Strengths (rank 1-2 on a criterion):** {srt['Strengths'].replace('CO2', 'CO₂')}.")
    P(f"- **Weaknesses (rank 4-5):** {srt['Weaknesses'] if srt['Weaknesses'] != 'none' else 'none'}.")
    mid = [c for c in CRIT if rnk.loc[top, c] == 3]
    P(f"- **Middle (rank 3):** {_list(mid, F)}: {', '.join(_fmt(c, val.loc[top, c]) for c in mid)}.\n")
    P("### Honest trade-offs of the recommended alternative\n")
    cheap = fin.copy(); cheap["cost"] = [val.loc[a, "C1"] for a in cheap["Alt_ID"]]
    cheapest = cheap.sort_values("cost").iloc[0]["Alt_ID"]
    best_safety = rnk["C4"].idxmin(); best_co2 = rnk["C5"].idxmin()
    d_cost = val.loc[top, "C1"] - val.loc[cheapest, "C1"]
    P(f"- **{top} is not the cheapest.** Its estimated cost is {_fmt('C1', val.loc[top, 'C1'])}, rank {rnk.loc[top, 'C1']} on cost; "
      f"{cheapest} {nm[cheapest]} is cheapest at {_fmt('C1', val.loc[cheapest, 'C1'])} ({d_cost / 1e6:.1f} M EGP less).")
    P(f"- **{top} is not the best on Safety.** Its Safety score is {_fmt('C4', val.loc[top, 'C4'])} (rank {rnk.loc[top, 'C4']}); "
      f"{best_safety} {nm[best_safety]} scores {_fmt('C4', val.loc[best_safety, 'C4'])}.")
    P(f"- **{top} is not the best on CO₂ reduction.** Its CO₂ reduction is {_fmt('C5', val.loc[top, 'C5'])} (rank {rnk.loc[top, 'C5']}); "
      f"{best_co2} {nm[best_co2]} reaches {_fmt('C5', val.loc[best_co2, 'C5'])}.")
    ratio = val.loc[best_co2, "C1"] / val.loc[top, "C1"]
    P(f"- **The price of those two advantages is very large.** {best_co2} {nm[best_co2]} performs better than {top} on Safety and on CO₂ reduction, "
      f"but its estimated cost is {_fmt('C1', val.loc[best_co2, 'C1'])}, about {ratio:.1f} times the cost of {top}. "
      f"This is a broader BRT package, and the sources disagree on its length (35, 76 or 106 km), so the cost gap is an estimate.\n")
    P(f"[Judgment] {top} wins not by being best everywhere but because it is strong on the criteria that carry the largest weights "
      f"(Traffic Reduction {w['C2']:.4f}, Safety {w['C4']:.4f}, Cost {w['C1']:.4f}) while avoiding any weakness. The CO₂ criterion, where {top} is only second, carries the smallest weight ({w['C5']:.4f}).\n")

    # 6 trade offs
    P("## 6. Trade-offs against the other alternatives [Evidence]\n")
    P(f"Compared with {top}, using the actual values and the Cost/Benefit direction of each criterion:\n")
    P(f"| Alternative | Better than {top} on | Worse than {top} on | Reading |\n|---|---|---|---|")
    reading = {
        "A2": "Cheapest option, but behind on traffic reduction, travel time, safety and CO₂ reduction.",
        "A5": "Low cost, but the weakest on traffic reduction and travel time; its safety equals " + top + "'s.",
        "A3": "Never better than " + top + "; no strength on any criterion in this dataset (its CO₂ value of 0% is a Low-confidence assumption).",
        "A4": "Best on safety and CO₂ reduction, but at an estimated cost of " + _fmt("C1", val.loc["A4", "C1"]) + "; the high cost is why it ranks last."}
    for a in fin["Alt_ID"]:
        if a == top: continue
        v = F["vs"][a]
        tie = f" (equal on {_list(v['tie'], F)})" if v["tie"] else ""
        P(f"| {a} {nm[a]} | {_list(v['better'], F)} | {_list(v['worse'], F)}{tie} | {reading.get(a, '')} |")
    P("")

    # 7 robustness
    P("## 7. How robust is the recommendation? (Task 6.6) [Evidence]\n")
    P("Only the criteria weights were varied; the decision matrix was not. The 111 scenarios are hypothetical what-if tests. "
      "The three kinds of scenario are kept apart because they mean different things:\n")
    P(f"| Kind of scenario | Scenarios | Rank 1 stays {top} | Rank 1 changed | Full order changed | Smallest rank-1 margin |\n|---|---|---|---|---|---|")
    desc = {MODERATE: "Moderate weight variations (Set A, and Set B within ±50% of the approved weight)",
            PERSP: "Alternative decision-maker perspectives (Set C: equal weights and five single-criterion priorities of 0.40)",
            EXTREME: "Extreme exploratory scenarios (Set B outside ±50%)"}
    for g, s in rob.items():
        P(f"| {desc[g]} | {s['n']} | {s['unchanged']} | {s['changed']} | {s['order_changed']} | {s['min_margin']:.4f} |")
    P(f"| **All scenarios** | **{ra['n']}** | **{ra['unchanged']}** | **{ra['changed']}** | **{ra['order_changed']}** | **{ra['min_margin']:.4f}** |\n")
    lost = F["lost"]
    P(f"- **Moderate variations:** {top} stayed first in {rob[MODERATE]['unchanged']} of {rob[MODERATE]['n']}. This is the part that tests whether the result depends on the exact AHP judgments.")
    P(f"- **Alternative perspectives:** {top} stayed first in {rob[PERSP]['unchanged']} of {rob[PERSP]['n']}. These are different priorities, not small changes (in all of them at least one weight is more than ±50% away from its approved value). "
      f"Under the CO₂-focused perspective the margin falls to {F['C'].set_index('Scenario_ID').loc['C_focus_C5', 'CC_margin_top_vs_second']:.4f} (approved baseline {t['CC_gap_to_next_rank']:.4f}).")
    P(f"- **Extreme exploratory scenarios:** {top} stayed first in {rob[EXTREME]['unchanged']} of {rob[EXTREME]['n']} and lost first place in {len(lost)}, all to {', '.join(sorted(set(lost['Top_alt'])))}: "
      + ", ".join(f"{r['Scenario_ID']}" for _, r in lost.iterrows()) + ". These weights are far outside what the approved judgments support, so they are reported for completeness and are not evidence about the approved decision.")
    if len(sp):
        parts = []
        for _, r in sp.iterrows():
            parts.append(f"{r['Criterion']} {_nm(F['cname'][r['Criterion']])} would have to {r['Direction']} from {r['Baseline_weight']:.3f} to about {r['First_top_change_weight']:.3f} "
                         f"({r['Top_change_relative_to_baseline'] * 100:+.0f}%), after which {r['New_top_alt']} ranks first")
        P("- **What it would take to displace the recommendation** (one weight moved, the others rescaled proportionally): " + "; ".join(parts) + ". For the other criteria no change in rank 1 was found when scanning 0.00-0.80.")
    P(f"- **Positions 2 to 5 are less stable than rank 1.** The full order changed in {rob[MODERATE]['order_changed']} of {rob[MODERATE]['n']} moderate variations, {rob[PERSP]['order_changed']} of {rob[PERSP]['n']} perspectives and {rob[EXTREME]['order_changed']} of {rob[EXTREME]['n']} extreme scenarios; "
      "the ranks of the alternatives below the first should be read as indicative, not as firm.\n")
    P(f"[Judgment] For this dataset the choice of {top} does not depend on the exact AHP weights: it survives moderate changes and the six named priorities, and was displaced only by extreme weights. "
      "This says nothing about the decision matrix, which was not tested (section 8).\n")

    # 8 limitations
    P("## 8. Limitations and uncertainties\n")
    P("1. **The data are estimates.** The decision matrix uses literature-informed estimates and assumptions for a hypothetical Greater Cairo corridor, not field measurements; many effect sizes and safety scores are Low confidence.")
    P("2. **The decision matrix was not stress-tested.** Task 6.6 varied only the weights. For example, the uncertain cost of the broader BRT package and the Low-confidence 0% CO₂ value of Road Expansion were not varied, and no extra scenario was run for this report. "
      "Testing the effect of such uncertainty on the ranking is proposed as future analysis only (section 9).")
    P("3. **The weights are the project's approved AHP judgments**, not the views of a real authority; other decision-makers might weigh the criteria differently. Weights were changed one at a time (and in six named perspectives); simultaneous changes of several weights were not explored, and the proportional rescaling rule is one choice among several.")
    P("4. **Scenarios are hypothetical.** They carry no probabilities and are not forecasts. The scans cover weights from 0.00 to 0.80 only.")
    P("5. **TOPSIS is conditional and relative.** CC measures closeness to an ideal built from the five alternatives themselves, using vector normalization; one extreme value (such as the very high BRT package cost) influences every alternative's score. Adding or removing alternatives could change the ranking.")
    P("6. **No implementation figures are given.** This report does not state implementation timelines, measured benefits or guaranteed outcomes; the only costs shown are the estimated values already in the decision matrix.\n")

    # 9 next steps
    P("## 9. Suggested next steps before any real-world implementation\n")
    P("These are proposals for further work. None of them was performed in this project and none of them is part of the calculations above.\n")
    P("1. **Replace estimates with local data** for the real corridor: measured traffic volumes, travel times, crash records, and cost quotations.")
    P("2. **Review the AHP judgments** with the real decision-makers and stakeholders, and recompute the weights if their judgments differ.")
    P("3. **Run a decision-matrix uncertainty analysis (proposed future analysis).** Examine how the ranking responds to plausible ranges of the uncertain inputs, in particular the BRT package cost and length, and the CO₂ values of Road Expansion and of the other alternatives.")
    P("4. **Check the practical fit of the recommended alternative** (technical feasibility, maintenance, integration with existing signals and data systems, institutional responsibility) before any commitment.")
    P("5. **Consider a limited pilot** with before/after monitoring, so that the real effect on congestion, travel time, safety and emissions can be measured rather than assumed.")
    P("6. **Reconsider complementary options.** The alternatives were ranked as separate options; whether a combination (for example the recommended option together with a lower-cost one) is worthwhile was not analysed here.\n")

    # 10 talking points
    P("## 10. Oral discussion talking points\n")
    P(f"**Q1. Which alternative do you recommend, and why?**  \n{top} {tn}. It has the highest CC ({t['CC']:.4f}), the smallest distance to the ideal solution, the best traffic reduction and travel time, second-best safety and CO₂ reduction, and no weakness. It is the best compromise under the approved weights.\n")
    P(f"**Q2. Is {top} the best on everything?**  \nNo. It is not the cheapest ({cheapest} is cheaper) and not the best on Safety or CO₂ reduction ({best_safety} is better on both). We say so openly: the recommendation is a compromise, not a perfect score.\n")
    P(f"**Q3. Why is {best_safety} not chosen if it is best on Safety and CO₂?**  \nIts estimated cost is about {ratio:.1f} times higher and the cost criterion carries a large weight ({w['C1']:.4f}). The cost also defines the worst value on that criterion, which pushes {best_safety} far from the ideal solution.\n")
    P(f"**Q4. How sure are you about the result?**  \nOn these inputs, {top} stayed first in {ra['unchanged']} of {ra['n']} hypothetical weight scenarios and in every moderate variation and named perspective. It lost first place only when one weight was pushed to an extreme (Safety near {sp[sp['Criterion'] == 'C4']['First_top_change_weight'].iloc[0]:.2f} or CO₂ near {sp[sp['Criterion'] == 'C5']['First_top_change_weight'].iloc[0]:.2f}). That is robustness to the weights only, under these assumptions.\n" if len(sp) else "")
    P("**Q5. Are these real Alexandria measurements?**  \nNo. The scenario is hypothetical and the values are literature-informed estimates and assumptions for a Greater Cairo corridor. The recommendation is conditional on them.\n")
    P("**Q6. Did a real traffic authority choose the weights?**  \nNo. The weights come from the project's approved AHP pairwise judgments. We do not claim they represent a real authority.\n")
    P("**Q7. What would you do next?**  \nCollect local data, review the judgments with real decision-makers, test the uncertainty of the decision matrix (not done here), and pilot before full implementation.\n")
    return "\n".join(L)


def write_outputs(F):
    df = build_csv(F)
    csv_path = D / "final_recommendation.csv"
    md_path = D / "task_6_7_final_recommendation.md"
    df.to_csv(csv_path, index=False)
    md_path.write_text(build_md(F), encoding="utf-8")
    return df, csv_path, md_path
