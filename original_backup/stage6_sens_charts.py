"""Task 6.6 charts, drawn ONLY from the saved sensitivity result tables (nothing recomputed or typed in)."""
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import config as cfg
import stage6_config as s6
import stage6_sensitivity as sn

ALT_COLOR = {"A1": "#2E7D32", "A2": "#0072B2", "A3": "#E69F00", "A4": "#D55E00", "A5": "#CC79A7"}
ALT_STYLE = {"A1": "-", "A2": "-", "A3": "--", "A4": "-", "A5": "--"}
CAPTION = ("Hypothetical Alexandria Traffic Management Authority; Greater Cairo corridor scenario (literature-informed estimates, "
           "not field measurements). Weight scenarios are hypothetical changes, not measurements or predictions.")
def _nm(s): return s.replace("CO2", "CO₂")

def build_sweeps(R, w0):
    """Chart S1: CC of every alternative as one criterion's weight is swept from 0 to 0.80 (Set B)."""
    B, SP = R["B"], R["switch"]
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.6)); axes = axes.ravel()
    for j, c in enumerate(cfg.CRITERIA_IDS):
        ax = axes[j]; d = B[B.Changed_criterion == c]; b = w0[j]
        ax.axvspan(0, b * 0.5, color="#DDDDDD", alpha=0.6, lw=0); ax.axvspan(b * 1.5, 0.82, color="#DDDDDD", alpha=0.6, lw=0)
        for a in sn.ALTS:
            ax.plot(d.Target_weight, d[f"CC_{a}"], ALT_STYLE[a], color=ALT_COLOR[a], marker="o", ms=3.2, lw=1.8, label=a)
        ax.axvline(b, color="black", ls=":", lw=1.3)
        ax.text(b + 0.012, 1.015, f"baseline {b:.3f}", ha="left", va="bottom", fontsize=8)
        for r in SP[(SP.Criterion == c) & SP.First_top_change_weight.notna()].itertuples():
            ax.axvline(r.First_top_change_weight, color="#B00020", ls="--", lw=1.2)
            ax.text(r.First_top_change_weight - 0.01, 0.04, f"{r.New_top_alt} first\nfrom {r.First_top_change_weight:.3f}", ha="right", va="bottom", fontsize=8, color="#B00020")
        ax.set_xlim(0, 0.82); ax.set_ylim(0, 1.08)
        ax.set_xlabel(f"Weight of {c} {_nm(cfg.CRITERIA_NAMES[j])}"); ax.set_ylabel("TOPSIS closeness coefficient CC")
        ax.set_title(f"{c} {_nm(cfg.CRITERIA_NAMES[j])}", fontsize=11)
    ax = axes[5]; ax.axis("off")
    h, l = axes[0].get_legend_handles_labels()
    ax.legend(h, l, loc="upper left", frameon=False, fontsize=10, title="Alternative", title_fontsize=10)
    ax.text(0.0, 0.42, "How to read:\n• one criterion's weight is moved, the other four are\n  rescaled proportionally (weights always sum to 1)\n• dotted line = approved AHP weight\n• grey zones = EXPLORATORY (extreme) weights, outside\n  ±50% of the approved weight\n• red dashed line = weight where rank 1 changes", fontsize=9.5, va="top", transform=ax.transAxes)
    fig.suptitle("Sensitivity Set B: Weight Sweeps (CC of each alternative)", fontsize=14, fontweight="bold", y=0.995)
    fig.tight_layout(rect=(0, 0.06, 1, 0.97))
    fig.text(0.01, 0.012, f"Data: results/stage6_results_comparison/sensitivity/set_B_weight_sweep.csv, set_B_switch_points.csv\n{CAPTION}", fontsize=7.5, color="#555555", va="bottom")
    return fig

def _short(sid, desc):
    if sid == "BASE": return "Baseline (approved AHP weights)"
    if sid.startswith("A_"):
        _, c, ch = sid.split("_"); sign = "−" if ch.startswith("minus") else "+"
        return f"A: {c} {sign}{ch.replace('minus','').replace('plus','')}%"
    return {"C_equal": "C: Equal weights (0.20 each)", "C_focus_C1": "C: Cost-focused (C1 = 0.40)", "C_focus_C2": "C: Traffic-reduction-focused (C2 = 0.40)",
            "C_focus_C3": "C: Travel-time-focused (C3 = 0.40)", "C_focus_C4": "C: Safety-focused (C4 = 0.40)", "C_focus_C5": "C: CO₂-focused (C5 = 0.40)"}[sid]

def build_rank_map(R):
    """Chart S2: rank of every alternative in the baseline and in each Set A and Set C scenario."""
    D = pd.concat([R["baseline"], R["A"], R["C"]], ignore_index=True)
    M = D[[f"Rank_{a}" for a in sn.ALTS]].to_numpy(float)
    fig, ax = plt.subplots(figsize=(11.5, 11.2))
    ax.imshow(M, cmap="YlGn_r", vmin=1, vmax=5, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(5):
            ax.text(j, i, f"{int(M[i,j])}", ha="center", va="center", fontsize=9.5, color="white" if M[i, j] <= 2 else "black")
        ax.text(5.0, i, "  " + D.Ranking_order[i], va="center", ha="left", fontsize=8.5, color="#B00020" if D.Order_changed[i] else "#333333", fontweight="bold" if D.Order_changed[i] else "normal")
    ax.set_xticks(range(5)); ax.set_xticklabels([f"{a}\n{n}" for a, n in zip(sn.ALTS, ["Smart Traffic\nLights", "Alternative\nRoutes", "Road\nExpansion", "BRT Bus\nLanes (pkg)", "Smart Traffic\nMonitoring"])], fontsize=7.8)
    ax.set_yticks(range(M.shape[0])); ax.set_yticklabels([_short(s, d) for s, d in zip(D.Scenario_ID, D.Description)], fontsize=8.5)
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    for y in (0.5, 20.5): ax.axhline(y, color="white", lw=3)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.set_title("Sensitivity Sets A and C: Rank of Each Alternative (1 = best)", fontsize=13, fontweight="bold", pad=52)
    ax.text(5.0, -1.55, "  Resulting ranking order (red = differs from baseline)", fontsize=8.5, ha="left", color="#333333")
    fig.tight_layout(rect=(0, 0.05, 0.86, 1))
    fig.text(0.01, 0.012, f"Data: results/stage6_results_comparison/sensitivity/set_A_one_at_a_time.csv, set_C_named_perspectives.csv, sensitivity_baseline.csv\n{CAPTION}", fontsize=7.5, color="#555555", va="bottom")
    return fig, D

def save(figs):
    s6.CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    for fn, f in figs.items(): f.savefig(s6.CHARTS_DIR / fn, dpi=200, facecolor="white")
