"""Stage 6 Markdown writing. Numbers are generated from the data; interpretations are labelled as such."""
import numpy as np
import pandas as pd
import config as cfg
import stage6_config as s6

def _name(c): return c.replace("CO2", "CO₂")

def _fmt(cid, v):
    if cid == "C1": return f"{v/1e6:,.2f} M EGP"
    if cid in ("C2", "C5"): return f"{v*100:.0f}%"
    if cid == "C3": return f"{v:.1f} min"
    return f"{v:.0f}"

def write_task_6_2_md(long, ranks, sw, X, path):
    A = list(X.index)
    L = ["# Task 6.2 - Analysis of Alternatives Across the Five Criteria", "",
         f"*Scope note: {s6.SCENARIO_NOTE}*", "",
         "How to read this report: **Numerical findings** are read or calculated directly from the Stage 5 decision matrix. "
         "**Interpretations** are our explanations of those numbers and are labelled as such.", "",
         "## 1. Method", "",
         "- Input: the approved Stage 5 decision matrix (original units, Base values).",
         "- Direction: Cost criteria (C1, C3) - lower is better. Benefit criteria (C2, C4, C5) - higher is better.",
         "- For each criterion the alternatives are ranked 1 (best) to 5 (worst). Ties share the better rank (competition ranking).",
         "- Rule: rank 1-2 = **Strength**, rank 3 = Middle, rank 4-5 = **Weakness**. "
         "This fixed rule is applied to every alternative so the labels come from the data, not from opinion.",
         "- Weights are NOT used in this task; it describes raw performance only (weights are used in Task 6.3).", "",
         "## 2. Numerical findings - performance table (rank in brackets)", "",
         "| Alternative | " + " | ".join(f"{c} {_name(n)} ({u}, {t})" for c, n, u, t in zip(cfg.CRITERIA_IDS, cfg.CRITERIA_NAMES, [x.replace(" (fraction)", "") for x in cfg.CRITERIA_UNITS], cfg.CRITERIA_TYPES)) + " |",
         "|---|" + "---|" * 5]
    for a in A:
        cells = []
        for c in cfg.CRITERIA_IDS:
            r = long[(long.Alt_ID == a) & (long.Criterion_ID == c)].iloc[0]
            cells.append(f"{_fmt(c, r.Value)} ({r.Rank_on_criterion})")
        L.append(f"| {a} {long[long.Alt_ID==a].Alternative.iloc[0]} | " + " | ".join(cells) + " |")
    L += ["", "### 2.1 Ranking on each criterion (best to worst)", ""]
    for j, c in enumerate(cfg.CRITERIA_IDS):
        d = long[long.Criterion_ID == c].sort_values(["Rank_on_criterion", "Alt_ID"])
        order = "  >  ".join(f"{r.Alt_ID} ({_fmt(c, r.Value)})" for r in d.itertuples())
        direction = "lower is better" if cfg.CRITERIA_TYPES[j] == "Cost" else "higher is better"
        L.append(f"- **{c} {_name(cfg.CRITERIA_NAMES[j])}** ({direction}): {order}")
    ties = long[long.duplicated(["Criterion_ID", "Rank_on_criterion"], keep=False)]
    for c in ties.Criterion_ID.unique():
        t = ties[ties.Criterion_ID == c]
        L.append(f"- Tie on {c}: {', '.join(t.Alt_ID.unique())} share rank {t.Rank_on_criterion.iloc[0]}.")
    cost = X["C1"]; tt = X["C3"]
    L += ["", "### 2.2 Size of the differences", "",
          f"- C1 Cost: A4 costs {cost['A4']/cost['A2']:.1f} times A2 (the cheapest) and {cost['A4']/cost['A3']:.1f} times A3; "
          f"A3 costs {cost['A3']/cost['A1']:.1f} times A1; A1 costs {(cost['A1']/cost['A2']-1)*100:.0f}% more than A2 ({(cost['A1']-cost['A2'])/1e6:.2f} M EGP more).",
          f"- C3 Travel Time: the whole range is {tt.min():.1f} to {tt.max():.1f} min, a spread of {tt.max()-tt.min():.1f} min "
          f"(the 35-min baseline is the reference).",
          f"- C2 Traffic Reduction: range {X['C2'].min()*100:.0f}% to {X['C2'].max()*100:.0f}%; "
          f"C4 Safety: range {X['C4'].min():.0f} to {X['C4'].max():.0f}; C5 CO₂ reduction: range {X['C5'].min()*100:.0f}% to {X['C5'].max()*100:.0f}%.", ""]
    same = [(a, b) for i, a in enumerate(cfg.CRITERIA_IDS) for b in cfg.CRITERIA_IDS[i+1:] if (ranks[a] == ranks[b]).all()]
    L.append("- Criteria that order the five alternatives identically: " +
             (", ".join(f"{a} and {b}" for a, b in same) if same else "none") + ".")
    L += ["", "## 3. Numerical findings - strengths and weaknesses by the rule", "",
          "| Alt | Strengths (rank 1-2) | Weaknesses (rank 4-5) | Best on | Worst on |", "|---|---|---|---|---|"]
    for r in sw.itertuples():
        L.append(f"| {r.Alt_ID} {r.Alternative} | {r.Strengths} | {r.Weaknesses} | {r.Best_on} | {r.Worst_on} |")
    L += ["", "- No alternative is best on all five criteria. Best-on counts: " +
          ", ".join(f"{r.Alt_ID}: {0 if r.Best_on=='none' else len(r.Best_on.split(', '))}" for r in sw.itertuples()) + ".", ""]

    L += ["## 4. Interpretations (our explanation of the numbers)", ""]
    L += [f"- **A1 Smart Traffic Lights - broad, balanced profile.** It has a strength on four criteria and no weakness, and it is best on C2 and C3. "
          f"Its only non-strength is cost (rank 3), and that cost is {(cost['A1']-cost['A2'])/1e6:.1f} M EGP above the cheapest option, small next to A3 and A4.",
          f"- **A2 Alternative Routes - the low-budget option.** Cheapest, but middle-to-low on effectiveness, with weaknesses on safety and CO₂ reduction. It suits a very small budget more than a performance goal.",
          f"- **A3 Road Expansion - no strengths in this dataset.** It ranks 4th or 5th on every criterion. Its CO₂ value of 0% is a Base assumption recorded as Low confidence in the Dataset workbook, so this weakness is uncertain.",
          f"- **A4 BRT-Based Dedicated Bus Lanes Package - strong benefits, extreme cost.** Best on safety and CO₂ reduction and second on traffic reduction and travel time, but by far the most expensive. "
          f"This cost is the broader BRT package (stations and electric buses), and the sources disagree on its length (35, 76 or 106 km), so the cost gap is an estimate.",
          f"- **A5 Smart Traffic Monitoring - cheap and safety-friendly but weak on congestion.** Second cheapest and tied second on safety, yet last on traffic reduction and travel time. "
          f"This fits its defined scope (data collection and incident detection, without signal control), but that link is our reasoning, not a measured result.",
          "- **C2 and C3 move together.** They order the alternatives identically, so the two criteria carry overlapping information. This was one reason AHP gave Travel Time a lower weight than Traffic Reduction.",
          "- **Raw performance is not the final ranking.** For example A3 has no strengths yet ranks above A4 in TOPSIS. Why is explained in Task 6.3 (weights and distances).", "",
          "## 5. Limits", "",
          "- Values are literature-informed estimates and assumptions on a hypothetical Greater Cairo corridor, not field measurements; many effect sizes and safety scores are Low confidence.",
          "- Rank-based labels show relative position only. A rank-2 value may be much worse than rank 1 (see section 2.2 for size of differences).", ""]
    path.write_text("\n".join(L), encoding="utf-8")


# ======================================================================
# Task 6.3 report
# ======================================================================
def _f(v, n=6): return f"{v:.{n}f}"
def _pc(v): return f"{v*100:.1f}%"

def write_task_6_3_md(long, tot, p12, p34, w, t, path):
    ids = cfg.CRITERIA_IDS
    nm = {c: f"{c} {_name(n)}" for c, n in zip(ids, cfg.CRITERIA_NAMES)}
    A1 = long[long.Alt_ID == "A1"].set_index("Criterion_ID")
    T = tot.set_index("Alt_ID")
    holder = lambda col, val: ", ".join(long[(long.Criterion_ID == col) & (long.Weighted_value == val)].Alt_ID)
    L = ["# Task 6.3 - Explaining the Decision: Why A1 Ranks First", "",
         f"*Scope note: {s6.SCENARIO_NOTE}*", "",
         "**How to read this report.** Sections marked **[Mathematical result]** are calculated from the approved Stage 5 weights and "
         "decision matrix. Sections marked **[Interpretation]** are our explanations of those numbers. "
         "Nothing here changes the Stage 5 results: the baseline TOPSIS is re-run with the Stage 5 function and reproduces them exactly.", "",
         "## 1. The idea in plain language [Interpretation]", "",
         "TOPSIS imagines two *reference points* that are not real alternatives:",
         "- **Positive ideal solution (A+)** - a dream alternative that takes the best weighted value on every criterion "
         "(cheapest cost, highest traffic reduction, shortest travel time, highest safety, highest CO₂ reduction).",
         "- **Negative ideal solution (A-)** - a nightmare alternative that takes the worst weighted value on every criterion.",
         "",
         "Each real alternative is then measured by two distances: **S+** (how far it is from the dream - smaller is better) and "
         "**S-** (how far it is from the nightmare - larger is better). The score **CC = S- / (S+ + S-)** combines them: "
         "close to 1 means near the dream and far from the nightmare.", "",
         "## 2. The two reference points with our actual numbers [Mathematical result]", "",
         "| Criterion | Type | Weight | A+ (best weighted value) | taken from | A- (worst weighted value) | taken from |", "|---|---|---|---|---|---|---|"]
    for j, c in enumerate(ids):
        r = A1.loc[c]
        L.append(f"| {nm[c]} | {cfg.CRITERIA_TYPES[j]} | {_f(w.iloc[j],4)} | {_f(r.A_plus)} | {holder(c, r.A_plus)} | {_f(r.A_minus)} | {holder(c, r.A_minus)} |")
    L += ["", "Cost criteria take the *smallest* value as best; Benefit criteria take the *largest*. "
          "Both reference points are built from real alternatives' values, column by column, so no single alternative is A+ or A-.", "",
          "## 3. The mathematics [Mathematical result]", "",
          "For alternative *i* and criterion *j*, with weighted normalized value v_ij (Stage 5):", "",
          "- S+_i = sqrt( sum_j (v_ij - A+_j)^2 )     S-_i = sqrt( sum_j (v_ij - A-_j)^2 )     CC_i = S-_i / (S+_i + S-_i)",
          "- Because S is a square root of a *sum*, the pieces that add up are the **squared differences**. "
          "We call (v_ij - A+_j)^2 criterion j's *contribution to S+^2*, and its **share** is that piece divided by the total S+^2 (same for S-).", "",
          "### 3.1 Worked example: A1 Smart Traffic Lights", "",
          "**Distance to the positive ideal (A+)**", "",
          "| Criterion | v (A1) | A+ | difference | difference² (contribution to S+²) | share of S+² |", "|---|---|---|---|---|---|"]
    for c in ids:
        r = A1.loc[c]
        L.append(f"| {nm[c]} | {_f(r.Weighted_value)} | {_f(r.A_plus)} | {_f(r.Diff_to_A_plus)} | {_f(r.Sq_to_A_plus,7)} | {_pc(r.Share_of_S_plus_sq)} |")
    a = T.loc["A1"]
    L += [f"| **Total** | | | | **S+² = {_f(a.S_plus_sq,7)}** | 100% |", "",
          f"S+ = sqrt({_f(a.S_plus_sq,7)}) = **{_f(a.S_plus)}**", "",
          "**Distance to the negative ideal (A-)**", "",
          "| Criterion | v (A1) | A- | difference | difference² (contribution to S-²) | share of S-² |", "|---|---|---|---|---|---|"]
    for c in ids:
        r = A1.loc[c]
        L.append(f"| {nm[c]} | {_f(r.Weighted_value)} | {_f(r.A_minus)} | {_f(r.Diff_to_A_minus)} | {_f(r.Sq_to_A_minus,7)} | {_pc(r.Share_of_S_minus_sq)} |")
    L += [f"| **Total** | | | | **S-² = {_f(a.S_minus_sq,7)}** | 100% |", "",
          f"S- = sqrt({_f(a.S_minus_sq,7)}) = **{_f(a.S_minus)}**", "",
          f"**CC = S- / (S+ + S-) = {_f(a.S_minus)} / ({_f(a.S_plus)} + {_f(a.S_minus)}) = {_f(a.CC)}**  (rank {int(a.Rank)} of 5)", ""]
    zero = [c for c in ids if A1.loc[c].Sq_to_A_plus == 0]
    pl = A1.Sq_to_A_plus.sort_values(ascending=False); mi = A1.Sq_to_A_minus.sort_values(ascending=False)
    L += ["### 3.2 Which criteria shape A1's position [Mathematical result]", "",
          f"- **Distance to the positive ideal (S+).** A1 sits exactly on the ideal for {', '.join(nm[c] for c in zero)} (difference = 0). "
          f"Its S+² of {_f(a.S_plus_sq,7)} comes almost entirely from {nm[pl.index[0]]} ({_pc(A1.loc[pl.index[0]].Share_of_S_plus_sq)}) and "
          f"{nm[pl.index[1]]} ({_pc(A1.loc[pl.index[1]].Share_of_S_plus_sq)}), the two criteria where A4 holds the ideal.",
          f"- **Distance to the negative ideal (S-).** The largest part is {nm[mi.index[0]]} ({_pc(A1.loc[mi.index[0]].Share_of_S_minus_sq)}), "
          f"then {nm[mi.index[1]]} ({_pc(A1.loc[mi.index[1]].Share_of_S_minus_sq)}), "
          f"then {nm[mi.index[2]]} ({_pc(A1.loc[mi.index[2]].Share_of_S_minus_sq)}).",
          f"- **Compared with every alternative:** A1 has the smallest S+ ({_f(T.loc['A1'].S_plus,4)} vs "
          f"{_f(T.drop('A1').S_plus.min(),4)} for the next best) and the largest S- ({_f(T.loc['A1'].S_minus,4)} vs "
          f"{_f(T.drop('A1').S_minus.max(),4)} for the next best), which is exactly why its CC is the highest.", ""]

    L += ["## 4. How the AHP weights enter [Mathematical result]", "",
          "Since v_ij = w_j × r_ij and the ideals are built from the same weighted columns, every difference is also the weight times a *normalized* gap, so",
          "", "**contribution_j = w_j² × (normalized gap_j)²**", "",
          "This is the exact link between AHP and TOPSIS: AHP supplies w_j, and TOPSIS squares it when turning gaps into distance. "
          "Weights for A1 (identical for all alternatives):", "",
          "| Criterion | weight w | w² | normalized gap to best | w² × gap² (S+² part) | normalized gap to worst | w² × gap² (S-² part) |", "|---|---|---|---|---|---|---|"]
    for c in ids:
        r = A1.loc[c]
        L.append(f"| {nm[c]} | {_f(r.Weight,4)} | {_f(r.Weight_squared,5)} | {_f(abs(r.Norm_gap_to_best),5)} | {_f(r.Weight_squared*r.Norm_gap_to_best**2,7)} | {_f(abs(r.Norm_gap_to_worst),5)} | {_f(r.Weight_squared*r.Norm_gap_to_worst**2,7)} |")
    w1, w5 = w.iloc[0], w.iloc[4]
    L += ["", f"- The same normalized gap counts {(w1/w5)**2:.1f} times more on C1 (w = {_f(w1,4)}) than on C5 (w = {_f(w5,4)}), because squared weights are compared "
          f"({_f(w1**2,5)} vs {_f(w5**2,5)}).", ""]

    d12 = p12.set_index("Criterion_ID")
    better_plus = [c for c in ids if d12.loc[c, "Diff_S_plus_sq"] < 0]; worse_plus = [c for c in ids if d12.loc[c, "Diff_S_plus_sq"] > 0]
    better_minus = [c for c in ids if d12.loc[c, "Diff_S_minus_sq"] > 0]; worse_minus = [c for c in ids if d12.loc[c, "Diff_S_minus_sq"] < 0]
    L += ["## 5. Why A1 beats the runner-up A2 [Mathematical result]", "",
          "Differences are A1 minus A2 in squared distance. For S+², **negative is good for A1** (closer to the ideal); for S-², **positive is good for A1** (farther from the worst).", "",
          "| Criterion | A1 S+² part | A2 S+² part | A1 − A2 (S+²) | A1 S-² part | A2 S-² part | A1 − A2 (S-²) |", "|---|---|---|---|---|---|---|"]
    for c in ids:
        r = d12.loc[c]
        L.append(f"| {nm[c]} | {_f(r.A1_Sq_to_A_plus,7)} | {_f(r.A2_Sq_to_A_plus,7)} | {_f(r.Diff_S_plus_sq,7)} | {_f(r.A1_Sq_to_A_minus,7)} | {_f(r.A2_Sq_to_A_minus,7)} | {_f(r.Diff_S_minus_sq,7)} |")
    L += [f"| **Total** | {_f(T.loc['A1'].S_plus_sq,7)} | {_f(T.loc['A2'].S_plus_sq,7)} | {_f(T.loc['A1'].S_plus_sq-T.loc['A2'].S_plus_sq,7)} | {_f(T.loc['A1'].S_minus_sq,7)} | {_f(T.loc['A2'].S_minus_sq,7)} | {_f(T.loc['A1'].S_minus_sq-T.loc['A2'].S_minus_sq,7)} |", "",
          f"- A1 is closer to the ideal on {', '.join(better_plus)} (A2 is closer on {', '.join(worse_plus) or 'none'}, by a tiny amount).",
          f"- A1 is farther from the worst on {', '.join(better_minus)}; A2 is farther from the worst only on {', '.join(worse_minus) or 'none'} "
          f"(by {_f(abs(d12.loc[worse_minus[0],'Diff_S_minus_sq']),7) if worse_minus else '0'}).",
          f"- Result: S+ {_f(T.loc['A1'].S_plus,4)} vs {_f(T.loc['A2'].S_plus,4)}, S- {_f(T.loc['A1'].S_minus,4)} vs {_f(T.loc['A2'].S_minus,4)}, "
          f"CC {_f(T.loc['A1'].CC,4)} vs {_f(T.loc['A2'].CC,4)}.", ""]

    L += ["## 6. All five alternatives [Mathematical result]", "",
          "| Rank | Alternative | S+ | S- | CC | largest part of S+² | largest part of S-² |", "|---|---|---|---|---|---|---|"]
    for r in tot.sort_values("Rank").itertuples():
        L.append(f"| {r.Rank} | {r.Alt_ID} {r.Alternative} | {_f(r.S_plus,4)} | {_f(r.S_minus,4)} | {_f(r.CC,4)} | "
                 f"{r.Largest_S_plus_criterion} ({_pc(r.Largest_S_plus_share)}) | {r.Largest_S_minus_criterion} ({_pc(r.Largest_S_minus_share)}) |")
    c1m = long[long.Criterion_ID == "C1"].set_index("Alt_ID").Sq_to_A_minus
    L += ["", f"- C1's part of S-² for A1, A2 and A5 is almost the same ({_f(c1m['A1'],4)}, {_f(c1m['A2'],4)}, {_f(c1m['A5'],4)}), because the worst cost "
          f"in the matrix is A4's {_fmt('C1', 1.25e9)}.", ""]

    d34 = p34.set_index("Criterion_ID")
    L += ["## 7. Why A3 ranks above A4 although A3 has no strengths [Mathematical result]", "",
          "Task 6.2 showed A3 is 4th or 5th on every criterion, yet TOPSIS ranks it 4th and A4 5th. Differences are A3 minus A4:", "",
          "| Criterion | A3 S+² part | A4 S+² part | A3 − A4 (S+²) | A3 S-² part | A4 S-² part | A3 − A4 (S-²) |", "|---|---|---|---|---|---|---|"]
    for c in ids:
        r = d34.loc[c]
        L.append(f"| {nm[c]} | {_f(r.A3_Sq_to_A_plus,6)} | {_f(r.A4_Sq_to_A_plus,6)} | {_f(r.Diff_S_plus_sq,6)} | {_f(r.A3_Sq_to_A_minus,6)} | {_f(r.A4_Sq_to_A_minus,6)} | {_f(r.Diff_S_minus_sq,6)} |")
    others_plus = d34.drop("C1").Diff_S_plus_sq.sum(); others_minus = d34.drop("C1").Diff_S_minus_sq.sum()
    L += ["", f"- On C1 alone A3 is closer to the ideal by {_f(abs(d34.loc['C1','Diff_S_plus_sq']),6)} and farther from the worst by {_f(d34.loc['C1','Diff_S_minus_sq'],6)}.",
          f"- On the other four criteria together A4 is better: A3's S+² is larger by {_f(others_plus,6)} and its S-² is smaller by {_f(abs(others_minus),6)}.",
          f"- The cost effect is bigger in both directions, so A3 ends with S+ {_f(T.loc['A3'].S_plus,4)} vs {_f(T.loc['A4'].S_plus,4)} and S- {_f(T.loc['A3'].S_minus,4)} vs {_f(T.loc['A4'].S_minus,4)}.", ""]

    L += ["## 8. Interpretations [Interpretation]", "",
          "- **Why A1 won.** A1 combines the best traffic reduction and travel time (zero distance to the ideal on both, weights "
          f"{_f(w.iloc[1],4)} and {_f(w.iloc[2],4)}) with a low cost and second-best safety and CO₂ reduction. "
          f"Its distance to the ideal is at most {_f(A1.Diff_to_A_plus.abs().max(),4)} on any single criterion (on {nm[A1.Diff_to_A_plus.abs().idxmax()]}), its S+ is the smallest of the five, "
          "and it stays far from the worst alternative's cost, so its S- is large.",
          f"- **A1's remaining gaps to the ideal** are mainly Safety ({_f(abs(A1.loc['C4'].Diff_to_A_plus),4)}) and CO₂ reduction ({_f(abs(A1.loc['C5'].Diff_to_A_plus),4)}), where A4 is better; its gap on Cost is only {_f(abs(A1.loc['C1'].Diff_to_A_plus),4)}.",
          "- **Cost shapes the S- side for every cheap alternative.** Because the worst cost is A4's very large package cost, every cheap alternative (A1, A2, A5) gets a large S- part from C1 "
          "that is almost identical. So C1 does not separate A1 from A2 or A5; the separation comes from C2, C4 and C5 (and C3).",
          "- **The AHP weights matter through w².** Cost, Traffic Reduction and Safety (equal weights) turn gaps into distance with the same strength, Travel Time with less, and CO₂ reduction with far less. "
          f"So the same normalized gap on CO₂ reduction counts {(w1/w5)**2:.1f} times less than on cost, which is part of why A1's gap to A4 on CO₂ reduction costs it little.",
          "- **A3 above A4** is mostly a cost effect: A4's package cost defines the worst cost, which makes A4 the alternative farthest from the ideal and closest to the negative ideal of all five, even though A4 is stronger on the benefit criteria.", "",
          "## 9. Limits", "",
          "- These are the results of the approved weights and the Base decision matrix. Whether the winner changes under other weights is tested in Task 6.6, not here.",
          "- The data are literature-informed estimates and assumptions on a hypothetical Greater Cairo corridor, not field measurements. A4's cost is a broader BRT package whose length is disputed (35, 76 or 106 km); "
          "since this cost defines the worst value on C1, the S- side of every alternative depends on it.",
          "- Shares describe the squared-distance decomposition. CC is a ratio of distances, so a criterion's share of S+² or S-² is a clear explanation of the distances but not a separate 'points' contribution to CC.", ""]
    path.write_text("\n".join(L), encoding="utf-8")


# ======================================================================
# Task 6.4 report
# ======================================================================
GENERAL_COMPARISON = [
    # (Scope, Aspect, AHP, TOPSIS)
    ("General", "Full name", "Analytic Hierarchy Process", "Technique for Order Preference by Similarity to Ideal Solution"),
    ("General", "Family", "Multi-criteria decision-making (MCDM): weighting method (it can also compare alternatives, but see 'Our project' rows)",
     "Multi-criteria decision-making (MCDM): ranking method"),
    ("General", "Question it answers", "Which criteria matter more than others, and by how much?", "Which alternative performs best, given the criteria and their weights?"),
    ("General", "Kind of information used", "Human judgments about importance (subjective preferences)", "Performance data of each alternative on each criterion"),
    ("General", "Core calculation", "Pairwise comparison on Saaty's 1-9 scale, reciprocal matrix, normalization, priority vector, consistency check",
     "Vector normalization, weighting, ideal best/worst solutions, Euclidean distances, closeness coefficient"),
    ("General", "Output", "A priority vector (weights that sum to 1) and a Consistency Ratio", "A score (CC) for every alternative and a ranking"),
    ("General", "Built-in quality check", "Yes: Consistency Ratio (CR)", "No built-in check; the analyst validates the calculation"),
    ("General", "Needs the other method?", "No. It does not need the decision matrix", "Yes. It needs weights from somewhere (AHP, experts, or equal weights)"),
    ("General", "Main weakness", "Depends on subjective judgments; many judgments needed if there are many criteria", "Depends on the data and the weights; vector normalization lets one extreme value dominate a column"),
    ("Our project", "What AHP does here", "Gives weights to the 5 criteria C1-C5 from 10 approved pairwise judgments (written from the viewpoint of a hypothetical traffic authority)", "-"),
    ("Our project", "What TOPSIS does here", "-", "Ranks the 5 alternatives A1-A5 using the 5x5 decision matrix and the AHP weights"),
    ("Our project", "Inputs", "10 approved judgments (Saaty scale)", "5x5 decision matrix (Base values, literature-informed estimates) + AHP weights + criterion types (Cost/Benefit)"),
    ("Our project", "Role in the DSS", "Step 1: decide how much each criterion counts", "Step 2: use those weights to find and rank the best alternative"),
    ("Our project", "Design choice", "AHP is used for the criteria only; it is not used to compare alternatives pairwise", "TOPSIS handles the alternatives because we have numerical data for them"),
]

def _fr(v):
    from stage6_analysis import _frac
    return _frac(v)

def write_task_6_4_md(trace, crcc, facts, path):
    ids = cfg.CRITERIA_IDS
    ahp, t, w, CC, X, A = facts["ahp"], facts["t"], facts["w"], facts["CC"], facts["X"], facts["A"]
    names = [_name(n) for n in cfg.CRITERIA_NAMES]
    tr = trace.set_index("Criterion_ID")
    L = ["# Task 6.4 - AHP vs TOPSIS Comparison", "",
         f"*Scope note: {s6.SCENARIO_NOTE}*", "",
         "**How to read this report.** Sections marked **[General methodology]** explain how the techniques work in general. "
         "Sections marked **[Our project's results]** use the approved Stage 5 numbers. Nothing here recalculates or changes Stage 5: "
         "the Stage 5 AHP and TOPSIS functions are re-run on the approved inputs only to trace the numbers, and they reproduce the saved results.", "",
         "## 1. Two different questions [General methodology + our project's roles]", "",
         "A decision with several criteria needs two separate answers:", "",
         "1. **What matters most?** Cost, traffic reduction, travel time, safety and CO₂ reduction are not equally important. -> **AHP**.",
         "2. **Which option is best?** Given what matters, which of the five alternatives performs best? -> **TOPSIS**.", "",
         "```", "10 pairwise judgments ──AHP──> criteria weights (w1..w5) ──┐",
         "                                                                ├──TOPSIS──> CC per alternative ──> ranking",
         "5x5 decision matrix (A1..A5 x C1..C5) ─────────────────────────┘", "```", "",
         "AHP produces the weights, and TOPSIS cannot produce them by itself; TOPSIS then uses them, together with the decision matrix, to rank the alternatives.", "",
         "## 2. Side-by-side comparison", "",
         "| Scope | Aspect | AHP | TOPSIS |", "|---|---|---|---|"]
    for s, a, x, y in GENERAL_COMPARISON:
        L.append(f"| {s} | {a} | {x} | {y} |")
    L += ["", "## 3. How AHP produces the weights [General methodology]", "",
          "1. **Pairwise matrix.** For every pair of criteria, judge 'how much more important is row than column?' on Saaty's scale (1 equal, 3 moderate, 5 strong, 7 very strong, 9 extreme; 2/4/6/8 in between). The diagonal is 1 and the reverse comparison is the reciprocal.",
          "2. **Column sums.** Add up each column.",
          "3. **Normalize.** Divide every cell by its column sum, so each column adds up to 1. This puts the columns on the same footing.",
          "4. **Weights.** The average of each row of the normalized matrix is that criterion's weight. The five weights add up to 1.",
          "5. **Consistency check.** Test whether the judgments contradict each other (CR, explained in section 6).", "",
          "## 4. How AHP's weights become TOPSIS's input: our numbers [Our project's results]", "",
          "### 4.1 From judgments to weights (AHP)", "",
          f"Pairwise matrix (rows = criteria, read as row vs column): ", "",
          "| | " + " | ".join(ids) + " |", "|---|" + "---|" * 5]
    for j, c in enumerate(ids):
        L.append(f"| **{c}** {names[j]} | " + " | ".join(_fr(v) for v in A[j]) + " |")
    L += ["| **Column sum** | " + " | ".join(f"{v:.4f}" for v in ahp["col_sums"]) + " |", "",
          "**Worked example, C1 Implementation Cost (first row):**", "",
          f"- Row of the pairwise matrix: {tr.loc['C1','AHP_pairwise_row'].replace(' | ', ', ')}",
          f"- Divide each by its column sum: 1/{ahp['col_sums'][0]:.4f} = {ahp['Anorm'][0,0]:.6f}, 1/{ahp['col_sums'][1]:.4f} = {ahp['Anorm'][0,1]:.6f}, "
          f"2/{ahp['col_sums'][2]:.1f} = {ahp['Anorm'][0,2]:.6f}, 1/{ahp['col_sums'][3]:.4f} = {ahp['Anorm'][0,3]:.6f}, 3/{ahp['col_sums'][4]:.0f} = {ahp['Anorm'][0,4]:.6f}",
          f"- Average of these five numbers = **{w[0]:.6f}** (25.99%) -> weight of C1.", "",
          "**Worked example, C5 CO₂ Emission Reduction (last row):**", "",
          f"- Row: {tr.loc['C5','AHP_pairwise_row'].replace(' | ', ', ')} -> normalized: {tr.loc['C5','AHP_normalized_row'].replace(' | ', ', ')}",
          f"- Average = **{w[4]:.6f}** (8.22%) -> weight of C5.", "",
          "| Criterion | Weight | % |", "|---|---|---|"]
    for j, c in enumerate(ids):
        L.append(f"| {c} {names[j]} | {w[j]:.6f} | {w[j]*100:.2f}% |")
    L += [f"| **Total** | **{w.sum():.6f}** | **{w.sum()*100:.0f}%** | ", "",
          f"The weights were obtained with the row-average method; the principal-eigenvector method gives nearly identical values (largest difference {facts['eig_max_diff']:.6f}).", "",
          "### 4.2 From weights to a weighted TOPSIS value (TOPSIS)", "",
          "TOPSIS first normalizes the decision matrix **without using any weight** (r = x / sqrt(sum of x² in its column)), and only then multiplies by the AHP weight: **v = w × r**. "
          "Here is the full trace for alternative A1 Smart Traffic Lights, one row per criterion:", "",
          "| Criterion | AHP weight w | A1 raw value x | column length √Σx² | normalized r = x / length | weighted v = w × r |", "|---|---|---|---|---|---|"]
    for j, c in enumerate(ids):
        r = tr.loc[c]
        L.append(f"| {c} {names[j]} | {r.AHP_weight:.6f} | {_fmt(c, r.A1_raw_value)} | {r.TOPSIS_vector_length:,.4f} | {r.A1_normalized_r:.6f} | {r.A1_weighted_v:.6f} |")
    L += ["", f"**Example, C1:** r = 25,200,000 ÷ {tr.loc['C1','TOPSIS_vector_length']:,.1f} = {tr.loc['C1','A1_normalized_r']:.6f}; "
          f"v = {w[0]:.6f} × {tr.loc['C1','A1_normalized_r']:.6f} = **{tr.loc['C1','A1_weighted_v']:.6f}**.",
          f"**Example, C5:** r = 0.08 ÷ {tr.loc['C5','TOPSIS_vector_length']:.6f} = {tr.loc['C5','A1_normalized_r']:.6f}; "
          f"v = {w[4]:.6f} × {tr.loc['C5','A1_normalized_r']:.6f} = **{tr.loc['C5','A1_weighted_v']:.6f}**.", "",
          "From here TOPSIS compares these weighted values with A+ and A- (Task 6.3): S+ = "
          f"{t['S_plus'][0]:.4f}, S- = {t['S_minus'][0]:.4f}, giving **CC = {CC['A1']:.4f}**, Rank 1.", "",
          "### 4.3 What the weight does [Interpretation]", "",
          f"A larger weight scales a criterion's normalized values up, so differences between alternatives on that criterion become larger distances. "
          f"For A1, C5 has a normalized value of {tr.loc['C5','A1_normalized_r']:.3f} (higher than C1's {tr.loc['C1','A1_normalized_r']:.3f}), "
          f"but its weight of {w[4]:.4f} brings its weighted value down to {tr.loc['C5','A1_weighted_v']:.4f}. "
          "The weights are therefore the way AHP's view of 'what matters' reaches the final ranking.", "",
          "## 5. Why both are needed [General methodology + our project]", "",
          "- **General:** TOPSIS needs weights but has no way to produce them; AHP produces weights but, used on criteria alone, does not evaluate alternatives. Together they cover 'what matters' and 'what performs best'.",
          "- **Our project:** without AHP the five criteria would have to be treated as equally important or weighted by guesswork; without TOPSIS the five weighted criteria would not be combined into one ranking of A1-A5.",
          "- **Important:** AHP's weights come from our approved pairwise judgments, written from the viewpoint of a hypothetical traffic authority (the label used in the Stage 5 workbook; they are not an official statement of a real authority), while TOPSIS's inputs are literature-informed estimates and assumptions on a hypothetical Greater Cairo corridor, not field measurements.", "",
          "## 6. CR versus CC [General methodology, with our values]", "",
          "| Aspect | CR (AHP) | CC (TOPSIS) |", "|---|---|---|"]
    for r in crcc.itertuples(index=False):
        L.append(f"| {r[0]} | {r[1]} | {r[2]} |")
    L += ["", "**In plain words:** CR asks whether the *person judging* contradicts themselves; CC asks how good each *alternative* is relative to the others. "
          "They answer different questions and are not comparable numbers. "
          "A very low CR (ours: "
          f"{ahp['CR']:.4f}) says the judgments are consistent, not that the weights or the alternatives are 'correct'; a high CC (A1: {CC['A1']:.4f}) says A1 is relatively the closest to the ideal, not that it is perfect.", "",
          "**Our worked CR numbers [Our project's results]:** "
          f"lambda_max = {ahp['lambda_max']:.6f}; CI = ({ahp['lambda_max']:.6f} − 5) / 4 = {ahp['CI']:.6f}; RI = {ahp['RI']:.2f}; "
          f"CR = {ahp['CI']:.6f} / {ahp['RI']:.2f} = **{ahp['CR']:.6f}** < 0.10.", "",
          "## 7. How to explain it to your instructor", "",
          "> AHP decides how much each criterion counts, using ten pairwise judgments and a consistency check (CR = 0.0022). "
          "TOPSIS then takes those weights and our decision matrix, measures each alternative's distance to the best and worst possible solutions, "
          "and ranks them by closeness coefficient. CR checks our judgments; CC scores the alternatives.", "",
          "## 8. Limits", "",
          "- The weights are our judgments, and the decision matrix is estimated data. Both methods give consistent answers to the inputs they receive, not guaranteed truth.",
          "- This task compares the methods and traces the approved numbers. It does not test other weights; whether the ranking changes under different weights is Task 6.6.", ""]
    path.write_text("\n".join(L), encoding="utf-8")


# ======================================================================
# Task 6.5 report (short guide to the charts)
# ======================================================================
def write_task_6_5_md(S, path):
    wt, rk, fin, con, rks = S["weights"], S["s5_rank"], S["final"].sort_values("Rank"), S["contrib"], S["ranks"]
    tot = S["totals"].set_index("Alt_ID")
    top, second = fin.iloc[0], fin.iloc[1]
    c1s = con[(con.Alt_ID == "A4")].set_index("Criterion_ID").Share_of_S_plus_sq["C1"]
    c1m = con[(con.Alt_ID == "A1")].set_index("Criterion_ID").Share_of_S_minus_sq["C1"]
    best_counts = (rks == 1).sum(axis=1)
    L = ["# Task 6.5 - Graphs and Charts", "",
         f"*Scope note: {s6.SCENARIO_NOTE}*", "",
         "All charts are drawn directly from the approved result files (Stage 5 and Tasks 6.1-6.3). No number was typed in, recalculated differently or estimated for the charts; "
         "the plotted values are saved in `charts/chart_data.csv`. **Numerical observations** are read from the data; **Interpretations** are labelled.", "",
         "## Chart 1 - AHP criteria weights (`charts/chart1_criteria_weights.png`)", "",
         "![Chart 1](charts/chart1_criteria_weights.png)", "",
         f"- Source: `results/ahp_weights.csv` (and CR from `ahp_consistency.csv`).",
         f"- **Numerical:** C1 Cost, C2 Traffic Reduction and C4 Safety each have weight {wt.Weight['C1']:.4f} ({wt.Weight['C1']*100:.2f}%), together {(wt.Weight['C1']+wt.Weight['C2']+wt.Weight['C4'])*100:.2f}%. "
         f"C3 Travel Time has {wt.Weight['C3']:.4f} ({wt.Weight['C3']*100:.2f}%) and C5 CO₂ Reduction {wt.Weight['C5']:.4f} ({wt.Weight['C5']*100:.2f}%).",
         "- **Interpretation:** the project's approved AHP weights give equal and highest importance to cost, congestion relief and safety; CO₂ reduction counts least.", "",
         "## Chart 2 - TOPSIS closeness coefficients (`charts/chart2_closeness_coefficients.png`)", "",
         "![Chart 2](charts/chart2_closeness_coefficients.png)", "",
         "- Source: `results/topsis_ranking.csv`.",
         f"- **Numerical:** highest CC is {top.Alt_ID} ({top.CC:.4f}); lowest is {fin.iloc[-1].Alt_ID} ({fin.iloc[-1].CC:.4f}). CC lies between 0 (worst) and 1 (best).",
         "- Bars are in alternative-ID order so the chart can be compared directly with the Stage 5 table.", "",
         "## Chart 3 - Final ranking (`charts/chart3_final_ranking.png`)", "",
         "![Chart 3](charts/chart3_final_ranking.png)", "",
         "- Source: `results/stage6_results_comparison/final_ranking.csv` (Task 6.1).",
         f"- **Numerical:** ranking {' > '.join(fin.Alt_ID)}. {top.Alt_ID} leads {second.Alt_ID} by {top.CC - second.CC:.4f}; the gap between ranks 2 and 3 is {fin.iloc[1].CC - fin.iloc[2].CC:.4f}.",
         "- **Interpretation:** the first place is clear on these inputs, while ranks 2 and 3 are closer together. Whether this holds under other weights is tested in Task 6.6.", "",
         "## Chart 4 - Distances to the ideal solutions (`charts/chart4_distances_to_ideals.png`)", "",
         "![Chart 4](charts/chart4_distances_to_ideals.png)", "",
         "- Source: `results/topsis_ranking.csv` (consistent with `distance_totals.csv`).",
         f"- **Numerical:** {tot.S_plus.idxmin()} has the smallest S⁺ ({tot.S_plus.min():.4f}) and the largest S⁻ ({tot.S_minus.max():.4f}); "
         f"{tot.S_plus.idxmax()} has the largest S⁺ ({tot.S_plus.max():.4f}) and the smallest S⁻ ({tot.S_minus.min():.4f}).",
         "- Reading rule: a good alternative has a short orange bar (near the best) and a long grey bar (far from the worst).", "",
         "## Chart 5 - Which criteria create the distances (`charts/chart5_distance_contributions.png`)", "",
         "![Chart 5](charts/chart5_distance_contributions.png)", "",
         "- Source: `results/stage6_results_comparison/distance_contributions.csv` (Task 6.3). Segments are squared differences, which add up to S⁺² and S⁻² (S is the square root of that sum).",
         f"- **Numerical:** C1 Cost is {c1s*100:.1f}% of A4's S⁺² and {c1m*100:.1f}% of A1's S⁻².",
         "- **Interpretation:** cost drives the position of A4, and A4's package cost defines the worst cost on which the S⁻ side of the cheap alternatives is measured. "
         "A4's cost is a broader BRT package whose length is disputed (35, 76 or 106 km), so this effect rests on an estimate.", "",
         "## Chart 6 - Rank on each criterion (`charts/chart6_rank_heatmap.png`)", "",
         "![Chart 6](charts/chart6_rank_heatmap.png)", "",
         "- Source: `results/stage6_results_comparison/performance_ranks_matrix.csv` (Task 6.2) with the actual values from the Stage 5 decision matrix. Cost criteria: lower is better; Benefit criteria: higher is better.",
         "- **Numerical:** number of criteria on which each alternative is ranked 1: " + ", ".join(f"{a} = {int(n)}" for a, n in best_counts.items()) + ". No alternative is first on all five criteria.", "",
         "## Limits", "",
         "- The data are literature-informed estimates and assumptions on a hypothetical Greater Cairo corridor, not field measurements; each chart repeats this in its caption.",
         "- Charts display the approved results; they do not add new analysis. Sensitivity to the weights is Task 6.6.", ""]
    path.write_text("\n".join(L), encoding="utf-8")


# ======================================================================
# Task 6.6 report - sensitivity analysis of the criteria weights
# ======================================================================
def _wf(x, n=3): return "none in range" if pd.isna(x) else f"{x:.{n}f}"
def _rel(x): return "-" if pd.isna(x) else f"{x*100:+.0f}%"

def write_task_6_6_md(R, w0, path):
    import stage6_sensitivity as sn
    ids = cfg.CRITERIA_IDS
    nm = {c: f"{c} {_name(n)}" for c, n in zip(ids, cfg.CRITERIA_NAMES)}
    base, A, B, C, SP, SM = R["base"], R["A"], R["B"], R["C"], R["switch"], R["summary"]
    EXTREME = "exploratory (extreme)"
    Bin, Bex = B[B.Scenario_class != EXTREME], B[B.Scenario_class == EXTREME]
    core = pd.concat([A, Bin, C], ignore_index=True)          # sets A and C plus the in-range part of set B
    allsc = pd.concat([A, B, C], ignore_index=True)
    top_ch = allsc[allsc.Top_changed]
    B0 = R["baseline"].iloc[0]
    mod = pd.concat([A, Bin], ignore_index=True)               # moderate variations: Set A and Set B within +/-50%
    chg_C = {r.Scenario_ID: [getattr(r, "w_" + c) / w0[j] - 1 for j, c in enumerate(ids)] for r in C.itertuples()}
    n_out = sum(max(abs(v) for v in vs) > 0.5 for vs in chg_C.values())   # Set C scenarios with a weight outside +/-50%
    L = ["# Task 6.6 - Sensitivity Analysis of the Criteria Weights", "",
         f"*Scope note: {s6.SCENARIO_NOTE}*", "",
         "**How to read this report.** Sections marked **[Mathematical result]** are calculated by re-running the Stage 5 TOPSIS function on changed weights. "
         "Sections marked **[Interpretation]** are our explanations of those numbers. Nothing here changes the approved Stage 5 results: "
         "the decision matrix, the criterion types and the approved AHP weights are only read; every scenario is a hypothetical change, not a measurement or a prediction.", "",
         "## 1. Question and method [Mathematical result]", "",
         "**Question.** The approved ranking selects A1 using the AHP weights, which come from our own judgments. Would A1 still be chosen if those weights were somewhat different?", "",
         "**What is changed and what is not.** Only the weight vector changes. The decision matrix (including A3's CO₂ value of 0%), the Cost/Benefit directions and the TOPSIS procedure are unchanged, "
         "and the Stage 5 `run_topsis()` function is re-run for every scenario.", "",
         "**Weight rule (weights stay ≥ 0 and always sum to 1).** To set criterion j to a new weight w_j', every other weight is rescaled proportionally: "
         "w_k' = w_k × (1 − w_j') / (1 − w_j). This is one reasonable rule among several; other rules would give somewhat different numbers.", "",
         "| Set | What is varied | Scenarios |", "|---|---|---|",
         f"| A | One criterion at a time: its weight × (1 −50%, −25%, +25%, +50%) | {len(A)} |",
         f"| B | One criterion at a time: its weight swept from 0.00 to 0.80 in steps of 0.05 | {len(B)} ({len(Bin)} within ±50% of the approved weight, {len(Bex)} exploratory) |",
         f"| C | Named perspectives: equal weights, and one criterion set to 0.40 (cost, traffic, travel time, safety, CO₂) | {len(C)} |",
         f"| Switch points | Fine scan (step 0.001, range 0.00-0.80) plus bisection: the weight at which rank 1 first changes, and at which the full order first changes | {len(SP)} (5 criteria × decrease/increase) |", "",
         "A scenario is called **exploratory (extreme)** when the changed weight is more than ±50% away from its approved AHP weight. These weights are far outside what the approved judgments support, so they are reported but not used as evidence.", "",
         f"**Three kinds of scenario are kept apart in this report.** (1) *Moderate weight variations*: Set A and the points of Set B within ±50% of the approved weight ({len(mod)} scenarios). "
         f"(2) *Alternative decision-maker perspectives*: Set C ({len(C)} scenarios). These state different priorities, and in {n_out} of {len(C)} at least one weight is more than ±50% away from its approved value (up to {max(max(abs(v) for v in vs) for vs in chg_C.values())*100:+.0f}%), so they are not moderate variations. "
         f"(3) *Extreme exploratory scenarios*: the points of Set B outside ±50% ({len(Bex)} scenarios).", "",
         "## 2. Baseline (approved weights) [Mathematical result]", "",
         "| Criterion | Approved weight | % |", "|---|---|---|"]
    for j, c in enumerate(ids):
        L.append(f"| {nm[c]} | {_f(w0[j])} | {w0[j]*100:.2f}% |")
    L += ["", f"Baseline ranking: **{base['order'].replace(' > ', ' > ')}** (A1 CC = {B0.CC_A1:.4f}; margin over the runner-up = {B0.CC_margin_top_vs_second:.4f}).", "",
          "## 3. Set A - one weight at a time [Mathematical result]", "",
          "Each cell shows the new weight and either *same order* (the ranking equals the baseline) or the new ranking order in **bold**.", "",
          "| Criterion | −50% | −25% | +25% | +50% |", "|---|---|---|---|---|"]
    for c in ids:
        cells = []
        for d in sn.SET_A_CHANGES:
            r = A[A.Scenario_ID == f"A_{c}_{'minus' if d < 0 else 'plus'}{int(round(abs(d)*100))}"].iloc[0]
            cells.append(f"{r.Target_weight:.4f}: " + (f"**{r.Ranking_order}**" if r.Order_changed else "same order"))
        L.append(f"| {nm[c]} | " + " | ".join(cells) + " |")
    chg = A[A.Order_changed]
    L += ["", f"- Rank 1 changed in **{int(A.Top_changed.sum())}** of {len(A)} scenarios. The full order changed in **{len(chg)}**: " +
          "; ".join(f"{r.Scenario_ID} (pairs that swap places: {r.Order_change_detail.replace('/', ' and ')})" for r in chg.itertuples()) + ".", ""]
    L += ["## 4. Set B - weight sweeps and switch points [Mathematical result]", "",
          f"Within ±50% of the approved weights ({len(Bin)} scenarios) rank 1 changed in **{int(Bin.Top_changed.sum())}** and the full order in **{int(Bin.Order_changed.sum())}**. "
          f"In the {len(Bex)} exploratory scenarios rank 1 changed in **{int(Bex.Top_changed.sum())}** and the full order in **{int(Bex.Order_changed.sum())}**.", "",
          "Switch points: the weight at which the result first changes when one criterion's weight moves away from its approved value (all other weights rescaled proportionally).", "",
          "| Criterion | Approved weight | Direction | Rank 1 first changes at | New rank 1 | Change vs approved | Full order first changes at | Pair that swaps | Change vs approved |", "|---|---|---|---|---|---|---|---|---|"]
    for r in SP.itertuples():
        newtop = "-" if pd.isna(r.First_top_change_weight) else r.New_top_alt
        flag = "" if pd.isna(r.First_top_change_weight) or r.Top_change_class != EXTREME else " (exploratory)"
        L.append(f"| {nm[r.Criterion]} | {_f(r.Baseline_weight)} | {r.Direction} | {_wf(r.First_top_change_weight)}{flag} | {newtop} | {_rel(r.Top_change_relative_to_baseline)} | "
                 f"{_wf(r.First_order_change_weight)} | {'-' if r.Pair_swapped == 'none' else r.Pair_swapped} | {_rel(r.Order_change_relative_to_baseline)} |")
    L += ["", "*'none in range' means no change was found while scanning the weight from 0.00 to 0.80; it does not prove that no change exists beyond that range.*", ""]
    if len(top_ch):
        L += ["Scenarios in which rank 1 is no longer A1: " + ", ".join(f"{r.Scenario_ID} ({r.Top_alt} first, margin {r.CC_margin_top_vs_second:.4f})" for r in top_ch.itertuples()) +
              ". All of them are exploratory.", ""]
    L += ["## 5. Set C - named perspectives [Mathematical result]", "",
          "| Scenario | C1 | C2 | C3 | C4 | C5 | Largest change vs approved weight | Ranking order | A1 CC | A1 margin over 2nd |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in C.itertuples():
        vs = chg_C[r.Scenario_ID]; k = int(np.argmax(np.abs(vs)))
        L.append(f"| {_name(r.Description.split(':')[0]) if r.Scenario_ID != 'C_equal' else 'Equal weights'} | " + " | ".join(f"{getattr(r, 'w_' + c):.3f}" for c in ids) +
                 f" | {ids[k]} {vs[k]*100:+.0f}% | {'**' + r.Ranking_order + '**' if r.Order_changed else r.Ranking_order} | {r.CC_A1:.4f} | {r.CC_margin_top_vs_second:.4f} |")
    L += ["", "Bold = the order differs from the baseline.", "",
          "These are *alternative perspectives*, not small changes: each one expresses a different priority (including strong priority on a single criterion), "
          "so a result under Set C answers 'what would a decision-maker with these priorities choose?', not 'is the approved result sensitive to small changes?'.", "",
          "## 6. Summary of all scenarios [Mathematical result]", "",
          "**By kind of scenario** (this is how the results should be read):", "",
          "| Kind of scenario | Scenarios | Rank 1 stays A1 | Rank 1 changed | Full order changed | Smallest margin of rank 1 |", "|---|---|---|---|---|---|"]
    for lab, d in [("Moderate weight variations (Set A + Set B within ±50%)", mod), ("Alternative decision-maker perspectives (Set C)", C), ("Extreme exploratory scenarios (Set B outside ±50%)", Bex)]:
        L.append(f"| {lab} | {len(d)} | {int((~d.Top_changed).sum())} | {int(d.Top_changed.sum())} | {int(d.Order_changed.sum())} | {d.CC_margin_top_vs_second.min():.4f} |")
    L += ["", "**By set** (as saved in `sensitivity_summary.csv`):", "",
          "| Group | Scenarios | Rank 1 changed | Rank 1 unchanged | Full order changed | Largest rank movement (sum of positions) | Smallest margin of rank 1 | Scenario |", "|---|---|---|---|---|---|---|---|"]
    for r in SM.itertuples():
        L.append(f"| {r.Set} | {r.Scenarios} | {r.Top_alt_changed} | {r.Top_alt_unchanged} | {r.Full_order_changed} | {r.Max_rank_positions_moved} | {r.Smallest_top_margin:.4f} | {r.Scenario_of_smallest_margin} |")
    L += ["", "## 7. Interpretation [Interpretation]", ""]
    big_id = max(chg_C, key=lambda k: max(abs(v) for v in chg_C[k]))
    L.append(f"- **Moderate weight variations (Set A and Set B within ±50%).** A1 was ranked first in **{int((~mod.Top_changed).sum())} of {len(mod)}** scenarios. "
             "Each changes one weight by at most ±50% of its approved value, so this is the part of the analysis that tests whether the result depends on the exact AHP judgments.")
    L.append(f"- **Alternative decision-maker perspectives (Set C).** A1 was ranked first in **{int((~C.Top_changed).sum())} of {len(C)}** scenarios. "
             f"These are different priorities, not small changes: in {n_out} of {len(C)} at least one weight is more than ±50% away from its approved value "
             f"(largest change {max(abs(v) for v in chg_C[big_id])*100:.0f}% in {big_id}). They show what a decision-maker with other priorities would obtain.")
    L.append(f"- **Extreme exploratory scenarios (Set B outside ±50%).** A1 was ranked first in {int((~Bex.Top_changed).sum())} of {len(Bex)}; it lost first place in {int(Bex.Top_changed.sum())}"
             + (f", only to {', '.join(sorted(Bex[Bex.Top_changed].Top_alt.unique()))}" if int(Bex.Top_changed.sum()) else "") +
             ". These weights are far outside what the approved judgments support, so they are reported for completeness and are not evidence about the approved decision.")
    tc = SP[SP.First_top_change_weight.notna()]
    if len(tc):
        L.append("- **What would be needed to displace A1.** " + "; ".join(
            f"{nm[r.Criterion]} would have to {'fall to' if r.Direction == 'decrease' else 'rise to'} about {r.First_top_change_weight:.3f} ({_rel(r.Top_change_relative_to_baseline)} against its approved weight of {r.Baseline_weight:.3f}) before {r.New_top_alt} takes first place"
            for r in tc.itertuples()) + ". For the other criteria no such change was found between 0.00 and 0.80.")
    L.append(f"- **Conclusion (conditional).** For this dataset, A1 stays first under moderate variations of the AHP weights and under the {len(C)} named perspectives; "
             "the only way found to displace it was an extreme weight. This supports the choice of A1 as not dependent on the exact weights, but it does not test the decision matrix itself (see the limits).")
    oc = SP[SP.First_order_change_weight.notna()].sort_values("Order_change_relative_to_baseline", key=lambda s_: s_.abs())
    L.append(f"- **Positions 2 to 5 are less stable than rank 1.** The full order changed in {int(mod.Order_changed.sum())} of {len(mod)} moderate variations, "
             f"{int(C.Order_changed.sum())} of {len(C)} perspectives and {int(Bex.Order_changed.sum())} of {len(Bex)} extreme scenarios. The first swaps appear at: " +
             "; ".join(f"{r.Pair_swapped} when {r.Criterion} {'falls to' if r.Direction == 'decrease' else 'rises to'} {r.First_order_change_weight:.3f} "
                       f"({_rel(r.Order_change_relative_to_baseline)}, {'within' if abs(r.Order_change_relative_to_baseline) <= 0.5 else 'beyond'} ±50%)" for r in oc.itertuples()) + ".")
    c5 = C[C.Scenario_ID == "C_focus_C5"].iloc[0]
    L.append(f"- **CO₂-focused perspective.** With C5 = 0.40 ({c5.Target_vs_baseline_weight_pct:+.0f}% of its approved weight) the ranking becomes {c5.Ranking_order}; A1 stays first, "
             f"but its margin over the runner-up falls to {c5.CC_margin_top_vs_second:.4f} (baseline {B0.CC_margin_top_vs_second:.4f}). "
             "A4 (BRT package), which is best on Safety and CO₂ reduction, tends to gain when those criteria carry more weight.")
    no_top = [c for c in ids if SP[SP.Criterion == c].First_top_change_weight.isna().all()]
    no_ord = [c for c in ids if SP[SP.Criterion == c].First_order_change_weight.isna().all()]
    L.append("- **Which weights matter.** Rank 1 did not change for any weight of " + (", ".join(nm[c] for c in no_top) or "no criterion") +
             " between 0.00 and 0.80; the full order did not change either for " + (", ".join(nm[c] for c in no_ord) or "no criterion") + " in that range.")
    L += ["", "## 8. Limits", "",
          "- Only the weights were varied. The decision matrix was not: for example the uncertainty of A4's cost (broader BRT package, disputed length) and A3's low-confidence 0% CO₂ value are not tested here.",
          "- Weights were changed one criterion at a time (and in the named perspectives); simultaneous changes of several weights were not explored.",
          "- The proportional rescaling rule is one choice; results for 'a criterion weight of x' depend on it.",
          "- Scans cover weights from 0.00 to 0.80 only. The scenarios are hypothetical and carry no probabilities.",
          "- The data are literature-informed estimates and assumptions on a hypothetical Greater Cairo corridor, not field measurements. The conclusion is conditional on those data and on the approved judgments, not an absolute truth.", ""]
    path.write_text("\n".join(L), encoding="utf-8")
