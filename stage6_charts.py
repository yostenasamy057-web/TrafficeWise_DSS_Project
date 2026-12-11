"""Task 6.5 - charts. Every chart is drawn ONLY from approved result CSVs (Stage 5 and Tasks 6.1-6.3).
Nothing is recalculated here and no number is typed in. Each build_* function returns (figure, plotted_data)
where plotted_data is a long table (Chart, Item, Series, Value, Source_file) of exactly what was drawn."""
import textwrap
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")                       # draw to files only (no window needed)
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import config as cfg
import stage6_config as s6

# ---- shared style (colour-blind-friendly palette) ----
CRIT_COLORS = {"C1": "#0072B2", "C2": "#009E73", "C3": "#E69F00", "C4": "#CC79A7", "C5": "#56B4E9"}
BEST, OTHER = "#2E7D32", "#7F8FA6"
S_PLUS_COLOR, S_MINUS_COLOR = "#D55E00", "#4D4D4D"
CAPTION = ("Hypothetical Alexandria Traffic Management Authority; the dataset is a Greater Cairo corridor scenario "
           "(literature-informed estimates and assumptions, not field measurements).")
plt.rcParams.update({"font.size": 10, "axes.titlesize": 13, "axes.titleweight": "bold", "axes.labelsize": 10.5,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 100})

def _nm(s): return s.replace("CO2", "CO₂")
def _wrap(s, n=16): return textwrap.fill(_nm(s), n)
def _caption(fig, source):
    fig.text(0.01, 0.012, f"Data: {source}\n{CAPTION}", fontsize=7.5, color="#555555", ha="left", va="bottom")
def _long(chart, items, series, values, source):
    return pd.DataFrame(dict(Chart=chart, Item=items, Series=series, Value=np.asarray(values, float), Source_file=source))

# ---- read approved results ----
def load_sources():
    R = cfg.RESULTS_DIR
    return dict(
        weights=pd.read_csv(R / "ahp_weights.csv", index_col=0),
        s5_rank=pd.read_csv(R / "topsis_ranking.csv", index_col=0),
        matrix=pd.read_csv(R / "topsis_decision_matrix.csv", index_col=0),
        final=pd.read_csv(s6.STAGE6_DIR / "final_ranking.csv"),
        contrib=pd.read_csv(s6.STAGE6_DIR / "distance_contributions.csv"),
        totals=pd.read_csv(s6.STAGE6_DIR / "distance_totals.csv"),
        ranks=pd.read_csv(s6.STAGE6_DIR / "performance_ranks_matrix.csv", index_col=0))

# ======================= Chart 1: criteria weights =======================
def build_weights(S):
    wt = S["weights"]; ids = list(wt.index)
    vals = wt["Weight"].to_numpy(float)
    fig, ax = plt.subplots(figsize=(10, 6.2))
    bars = ax.bar(range(5), vals, color=[CRIT_COLORS[c] for c in ids], width=0.62)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.006, f"{v:.4f}\n({v*100:.2f}%)", ha="center", va="bottom", fontsize=9.5)
    ax.set_xticks(range(5))
    ax.set_xticklabels([f"{c}\n{_wrap(wt.loc[c,'Criterion'],14)}\n({cfg.CRITERIA_TYPES[i]})" for i, c in enumerate(ids)])
    ax.set_xlabel("Decision criterion (type)"); ax.set_ylabel("AHP weight (the five weights sum to 1)"); ax.set_ylim(0, vals.max() * 1.22)
    ax.set_title("AHP Criteria Weights (Approved Stage 5 Result)")
    ax.text(0.99, 0.97, f"Consistency Ratio CR = {float(pd.read_csv(cfg.RESULTS_DIR / 'ahp_consistency.csv').loc[0,'CR']):.4f} (< 0.10, acceptable)",
            transform=ax.transAxes, ha="right", va="top", fontsize=9, color="#333333")
    fig.tight_layout(rect=(0, 0.07, 1, 1)); _caption(fig, "results/ahp_weights.csv, ahp_consistency.csv")
    return fig, _long("1_criteria_weights", ids, "AHP weight", vals, "ahp_weights.csv")

# ======================= Chart 2: closeness coefficients (by alternative ID) =======================
def build_cc(S):
    rk = S["s5_rank"]; ids = list(rk.index); vals = rk["CC"].to_numpy(float)
    best = int(np.argmax(vals))
    fig, ax = plt.subplots(figsize=(10, 6.2))
    bars = ax.bar(range(5), vals, color=[BEST if i == best else OTHER for i in range(5)], width=0.62)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.012, f"{v:.4f}", ha="center", va="bottom", fontsize=10)
    ax.set_xticks(range(5)); ax.set_xticklabels([f"{a}\n{_wrap(rk.loc[a,'Alternative'],17)}" for a in ids])
    ax.set_xlabel("Alternative"); ax.set_ylabel("TOPSIS closeness coefficient CC (0 = worst, 1 = best)"); ax.set_ylim(0, 1.08)
    ax.set_title("TOPSIS Closeness Coefficient of Each Alternative")
    ax.legend(handles=[Patch(color=BEST, label="Highest CC (Rank 1)"), Patch(color=OTHER, label="Other alternatives")], loc="upper right", frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1)); _caption(fig, "results/topsis_ranking.csv (Stage 5)")
    return fig, _long("2_closeness_coefficients", ids, "CC", vals, "topsis_ranking.csv")

# ======================= Chart 3: final ranking =======================
def build_ranking(S):
    f = S["final"].sort_values("Rank")
    labels = [f"{int(r.Rank)}.  {r.Alt_ID} – {_nm(r.Alternative)}" for r in f.itertuples()]
    vals = f["CC"].to_numpy(float)
    fig, ax = plt.subplots(figsize=(10, 5.8))
    y = np.arange(5)[::-1]                                   # rank 1 at the top
    bars = ax.barh(y, vals, color=[BEST if r == 1 else OTHER for r in f["Rank"]], height=0.62)
    for b, v in zip(bars, vals):
        ax.text(v + 0.01, b.get_y() + b.get_height() / 2, f"{v:.4f}", va="center", fontsize=10)
    ax.set_yticks(y); ax.set_yticklabels(labels); ax.set_xlim(0, 1.08)
    ax.set_xlabel("TOPSIS closeness coefficient CC (higher is better)"); ax.set_ylabel("Final rank and alternative")
    ax.set_title("Final Ranking of the Traffic Management Alternatives")
    fig.tight_layout(rect=(0, 0.08, 1, 1)); _caption(fig, "results/stage6_results_comparison/final_ranking.csv (Task 6.1)")
    return fig, _long("3_final_ranking", f["Alt_ID"], "CC (ordered by rank)", vals, "final_ranking.csv")

# ======================= Chart 4: S+ and S- =======================
def build_distances(S):
    f = S["final"].sort_values("Rank"); ids = list(f["Alt_ID"]); rk = S["s5_rank"].loc[ids]
    sp, sm = rk["S_plus"].to_numpy(float), rk["S_minus"].to_numpy(float)
    x = np.arange(5); w = 0.38
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    b1 = ax.bar(x - w / 2, sp, w, color=S_PLUS_COLOR, label="S⁺  distance to the positive ideal (smaller is better)")
    b2 = ax.bar(x + w / 2, sm, w, color=S_MINUS_COLOR, label="S⁻  distance to the negative ideal (larger is better)")
    for bars in (b1, b2):
        for b in bars: ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.006, f"{b.get_height():.4f}", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(x); ax.set_xticklabels([f"{i+1}. {a}\n{_wrap(rk.loc[a,'Alternative'],17)}" for i, a in enumerate(ids)])
    ax.set_xlabel("Alternative (ordered by final rank)"); ax.set_ylabel("Euclidean distance (weighted normalized units)"); ax.set_ylim(0, max(sp.max(), sm.max()) * 1.18)
    ax.set_title("Distance of Each Alternative to the Ideal Solutions (ordered by rank)")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0.07, 1, 1)); _caption(fig, "results/topsis_ranking.csv (Stage 5)")
    d = pd.concat([_long("4_distances", ids, "S_plus", sp, "topsis_ranking.csv"), _long("4_distances", ids, "S_minus", sm, "topsis_ranking.csv")], ignore_index=True)
    return fig, d

# ======================= Chart 5: contributions to S+^2 and S-^2 =======================
def build_contributions(S):
    c = S["contrib"]; order = list(S["final"].sort_values("Rank")["Alt_ID"]); ids = cfg.CRITERIA_IDS
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.4))
    rows = []
    for ax, col, ttl, ylab in [(axes[0], "Sq_to_A_plus", "Distance to the POSITIVE ideal: S⁺² by criterion", "Squared distance to A⁺ (smaller is better)"),
                               (axes[1], "Sq_to_A_minus", "Distance to the NEGATIVE ideal: S⁻² by criterion", "Squared distance to A⁻ (larger is better)")]:
        bottom = np.zeros(5)
        for cid in ids:
            v = np.array([c[(c.Alt_ID == a) & (c.Criterion_ID == cid)][col].iloc[0] for a in order], float)
            ax.bar(range(5), v, bottom=bottom, color=CRIT_COLORS[cid], width=0.64, label=f"{cid} {_nm(cfg.CRITERIA_NAMES[ids.index(cid)])}")
            bottom += v
            rows.append(_long(f"5_contributions_{col}", order, cid, v, "distance_contributions.csv"))
        for i, t in enumerate(bottom): ax.text(i, t * 1.01 + 1e-4, f"{t:.4f}", ha="center", va="bottom", fontsize=8.5)
        ax.set_xticks(range(5)); ax.set_xticklabels([f"{i+1}. {a}" for i, a in enumerate(order)])
        ax.set_xlabel("Alternative (ordered by final rank)"); ax.set_ylabel(ylab); ax.set_title(ttl, fontsize=11.5); ax.set_ylim(0, bottom.max() * 1.12)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=5, frameon=False, fontsize=9, bbox_to_anchor=(0.5, 0.945))
    fig.suptitle("Which Criteria Create the Distances? (contributions add up to S², because S = √ of the sum)", fontsize=13, fontweight="bold", y=0.995)
    fig.tight_layout(rect=(0, 0.08, 1, 0.925)); _caption(fig, "results/stage6_results_comparison/distance_contributions.csv (Task 6.3)")
    return fig, pd.concat(rows, ignore_index=True)

# ======================= Chart 6: rank heat-map on each criterion =======================
def build_rank_heatmap(S):
    from stage6_report import _fmt
    ranks = S["ranks"].loc[list(S["s5_rank"].index), cfg.CRITERIA_IDS]; X = S["matrix"]
    names = S["s5_rank"]["Alternative"]
    fig, ax = plt.subplots(figsize=(11.5, 6.2))
    im = ax.imshow(ranks.to_numpy(float), cmap="YlGn_r", vmin=1, vmax=5, aspect="auto")
    for i, a in enumerate(ranks.index):
        for j, c in enumerate(cfg.CRITERIA_IDS):
            ax.text(j, i, f"rank {int(ranks.loc[a,c])}\n{_fmt(c, X.loc[a,c])}", ha="center", va="center", fontsize=9.5, color=("white" if ranks.loc[a, c] <= 2 else "black"))
    ax.set_xticks(range(5))
    ax.set_xticklabels([f"{c} {_wrap(cfg.CRITERIA_NAMES[j],16)}\n{'lower is better' if cfg.CRITERIA_TYPES[j]=='Cost' else 'higher is better'}" for j, c in enumerate(cfg.CRITERIA_IDS)], fontsize=9)
    ax.set_yticks(range(5)); ax.set_yticklabels([f"{a}\n{_wrap(names[a],24)}" for a in ranks.index], fontsize=9)
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    for sp_ in ax.spines.values(): sp_.set_visible(False)
    cb = fig.colorbar(im, ax=ax, ticks=[1, 2, 3, 4, 5], pad=0.02); cb.set_label("Rank on that criterion (1 = best, direction respected)")
    ax.set_title("Performance of Each Alternative on Each Criterion (rank and actual value)", pad=46)
    fig.tight_layout(rect=(0, 0.07, 1, 1)); _caption(fig, "results/stage6_results_comparison/performance_ranks_matrix.csv (Task 6.2), topsis_decision_matrix.csv (Stage 5)")
    d = pd.DataFrame([dict(Chart="6_rank_heatmap", Item=a, Series=c, Value=float(ranks.loc[a, c]), Source_file="performance_ranks_matrix.csv") for a in ranks.index for c in cfg.CRITERIA_IDS])
    return fig, d

BUILDERS = [("chart1_criteria_weights.png", build_weights), ("chart2_closeness_coefficients.png", build_cc),
            ("chart3_final_ranking.png", build_ranking), ("chart4_distances_to_ideals.png", build_distances),
            ("chart5_distance_contributions.png", build_contributions), ("chart6_rank_heatmap.png", build_rank_heatmap)]

def build_all():
    """Draw every chart. Returns (S, {filename: figure}, combined plotted-data table)."""
    S = load_sources(); figs, data = {}, []
    for fn, b in BUILDERS:
        fig, d = b(S); figs[fn] = fig; data.append(d)
    return S, figs, pd.concat(data, ignore_index=True)

def save_all(figs):
    s6.CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    for fn, fig in figs.items(): fig.savefig(s6.CHARTS_DIR / fn, dpi=200, facecolor="white")
