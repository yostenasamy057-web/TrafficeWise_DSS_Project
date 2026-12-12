"""Task 6.6 - Sensitivity analysis of the criteria weights.
The decision matrix and the criterion types are NEVER changed. Only the weight vector is varied, and the Stage 5
function run_topsis() is re-run for every scenario. The approved AHP weights are the baseline and are kept separate.

Weight rule used everywhere (keeps weights >= 0 and summing to 1):
    to set criterion j to a new weight w_j', every other weight is rescaled proportionally
        w_k' = w_k * (1 - w_j') / (1 - w_j)        (k != j)
"""
import numpy as np, pandas as pd
import config as cfg
from topsis import run_topsis

IDS = cfg.CRITERIA_IDS
ALTS = ["A1", "A2", "A3", "A4", "A5"]
SET_A_CHANGES = [-0.50, -0.25, +0.25, +0.50]                 # relative change of one baseline weight
SET_B_GRID = np.round(np.arange(0.0, 0.80 + 1e-9, 0.05), 2)   # sweep grid (0 to 0.80, step 0.05)
SCAN_STEP = 0.001                                             # fine scan used to locate switch points
FOCUS_WEIGHT = 0.40                                           # Set C focused scenarios
EXPLORATORY_BAND = 0.50                                       # sweep values outside baseline*(1 +/- 0.5) are 'exploratory'

# ---------------------------------------------------------------- weight construction
def rescale(w, j, new_wj):
    """Set weight j to new_wj and scale the other weights proportionally so that the total stays 1."""
    w = np.asarray(w, float)
    out = w * (1.0 - new_wj) / (1.0 - w[j])
    out[j] = new_wj
    return out

def evaluate(X, w):
    """Run the Stage 5 TOPSIS function for one weight vector (decision matrix unchanged)."""
    t = run_topsis(X.to_numpy(), np.asarray(w, float), cfg.CRITERIA_TYPES)
    return t["CC"], t["rank"]

def _order(cc):
    return " > ".join(np.array(ALTS)[np.argsort(-cc, kind="stable")])

def _row(sid, set_name, desc, crit, target, w, cc, rank, base, cls):
    srt = np.sort(cc)[::-1]
    r = dict(Scenario_ID=sid, Set=set_name, Description=desc, Changed_criterion=crit, Target_weight=target, Scenario_class=cls)
    r.update({f"w_{c}": w[i] for i, c in enumerate(IDS)}); r["Weight_sum"] = float(np.sum(w))
    r.update({f"CC_{a}": cc[i] for i, a in enumerate(ALTS)}); r.update({f"Rank_{a}": int(rank[i]) for i, a in enumerate(ALTS)})
    top = ALTS[int(np.argmax(cc))]
    bo, so = base["order"].split(" > "), _order(cc).split(" > ")
    swaps = [f"{p}/{q}" for i, p in enumerate(bo) for q in bo[i + 1:] if so.index(p) > so.index(q)]
    r["Order_change_detail"] = "; ".join(swaps) if swaps else "none"
    r.update(Top_alt=top, Top_changed=bool(top != base["top"]), Ranking_order=_order(cc),
             Order_changed=bool(_order(cc) != base["order"]), Rank_positions_moved=int(np.abs(rank - base["rank"]).sum()),
             CC_margin_top_vs_second=float(srt[0] - srt[1]))
    return r

def baseline(X, w0):
    cc, rank = evaluate(X, w0)
    base = dict(top=ALTS[int(np.argmax(cc))], order=_order(cc), rank=rank)
    row = _row("BASE", "Baseline", "Approved Stage 5 AHP weights", "-", np.nan, w0, cc, rank, base, "baseline")
    return base, pd.DataFrame([row])

# ---------------------------------------------------------------- Set A: one-at-a-time
def set_a(X, w0, base):
    rows = []
    for j, c in enumerate(IDS):
        for d in SET_A_CHANGES:
            new = w0[j] * (1 + d); w = rescale(w0, j, new); cc, rk = evaluate(X, w)
            sid = f"A_{c}_{'minus' if d < 0 else 'plus'}{int(round(abs(d)*100))}"
            rows.append(_row(sid, "A", f"{c} weight {d*100:+.0f}% (others rescaled proportionally)", c, new, w, cc, rk, base, "within tested range"))
    return pd.DataFrame(rows)

# ---------------------------------------------------------------- Set B: weight sweeps
def set_b(X, w0, base):
    rows = []
    for j, c in enumerate(IDS):
        lo, hi = w0[j] * (1 - EXPLORATORY_BAND), w0[j] * (1 + EXPLORATORY_BAND)
        for t in SET_B_GRID:
            w = rescale(w0, j, float(t)); cc, rk = evaluate(X, w)
            cls = "within +/-50% of baseline weight" if lo <= t <= hi else "exploratory (extreme)"
            rows.append(_row(f"B_{c}_w{t:.2f}", "B", f"{c} weight set to {t:.2f} (others rescaled proportionally)", c, float(t), w, cc, rk, base, cls))
    return pd.DataFrame(rows)

# ---------------------------------------------------------------- Set C: named perspectives
def set_c(X, w0, base):
    rows = []
    w = np.full(5, 0.2); cc, rk = evaluate(X, w)
    rows.append(_row("C_equal", "C", "Equal weights: 0.20 for every criterion", "all", 0.2, w, cc, rk, base, "named perspective"))
    names = {"C1": "Cost-focused", "C2": "Traffic-reduction-focused", "C3": "Travel-time-focused", "C4": "Safety-focused", "C5": "CO2-reduction-focused"}
    for j, c in enumerate(IDS):
        w = rescale(w0, j, FOCUS_WEIGHT); cc, rk = evaluate(X, w)
        rows.append(_row(f"C_focus_{c}", "C", f"{names[c]}: {c} = 0.40, others rescaled proportionally", c, FOCUS_WEIGHT, w, cc, rk, base, "named perspective"))
    return pd.DataFrame(rows)

# ---------------------------------------------------------------- switch points (fine scan + bisection)
def _state(X, w0, j, t):
    cc, _ = evaluate(X, rescale(w0, j, t)); return ALTS[int(np.argmax(cc))], _order(cc), cc

def _bisect(f, a, b, n=80):
    """f(a) and f(b) have different truth values; return the boundary point (to ~1e-15)."""
    fa = f(a)
    for _ in range(n):
        m = (a + b) / 2
        if f(m) == fa: a = m
        else: b = m
    return (a + b) / 2

def _crossing(X, w0, j, a, b, x_alt, y_alt):
    """Weight in [a,b] where CC of the two alternatives are equal (root of CC_x - CC_y)."""
    g = lambda t: evaluate(X, rescale(w0, j, t))[0][ALTS.index(x_alt)] - evaluate(X, rescale(w0, j, t))[0][ALTS.index(y_alt)]
    ga = g(a)
    for _ in range(80):
        m = (a + b) / 2
        if np.sign(g(m)) == np.sign(ga): a = m
        else: b = m
    return (a + b) / 2

def switch_points(X, w0, base):
    """For each criterion and each direction (decrease / increase from the baseline weight, scanning 0 to 0.80):
       - the first weight at which the TOP alternative changes (and who takes over)
       - the first weight at which the FULL ranking order changes (and which pair swaps)."""
    rows = []
    grid = np.round(np.arange(0.0, 0.80 + 1e-9, SCAN_STEP), 6)
    for j, c in enumerate(IDS):
        b = w0[j]
        for direction in ("decrease", "increase"):
            pts = grid[grid < b][::-1] if direction == "decrease" else grid[grid > b]
            prev = b; top_hit = order_hit = None
            for t in pts:
                top, order, cc = _state(X, w0, j, float(t))
                if order_hit is None and order != base["order"]:
                    order_hit = (prev, float(t), order)
                if top != base["top"]:
                    top_hit = (prev, float(t), top); break
                prev = float(t)
            r = dict(Criterion=c, Baseline_weight=b, Direction=direction, Scan_range="0.00-0.80, step 0.001")
            if top_hit:
                a_, b_, newtop = top_hit
                x = _crossing(X, w0, j, a_, b_, base["top"], newtop)
                r.update(First_top_change_weight=x, New_top_alt=newtop, Top_change_relative_to_baseline=x / b - 1,
                         Top_change_class="within +/-50% of baseline weight" if abs(x / b - 1) <= EXPLORATORY_BAND else "exploratory (extreme)")
            else:
                r.update(First_top_change_weight=np.nan, New_top_alt=f"none ({base['top']} stays first across the scanned range)", Top_change_relative_to_baseline=np.nan, Top_change_class="no change in range")
            if order_hit:
                a_, b_, neworder = order_hit
                f = lambda t: _state(X, w0, j, t)[1] == base["order"]
                x = _bisect(f, a_, b_)
                bo, no = base["order"].split(" > "), neworder.split(" > ")
                swapped = next(f"{p} and {q}" for ii, p in enumerate(bo) for q in bo[ii + 1:] if no.index(p) > no.index(q))
                r.update(First_order_change_weight=x, Order_change_relative_to_baseline=x / b - 1, Pair_swapped=swapped, New_order_after_change=neworder)
            else:
                r.update(First_order_change_weight=np.nan, Order_change_relative_to_baseline=np.nan, Pair_swapped="none", New_order_after_change="no change in range")
            rows.append(r)
    return pd.DataFrame(rows)

# ---------------------------------------------------------------- summary
def summarize(base_row, a, b, c, sp):
    rows = []
    def add(name, d, note=""):
        i = d["CC_margin_top_vs_second"].idxmin()
        rows.append(dict(Set=name, Scenarios=len(d), Top_alt_changed=int(d.Top_changed.sum()), Top_alt_unchanged=int((~d.Top_changed).sum()),
                         Share_top_unchanged=float((~d.Top_changed).mean()), Top_alternatives_seen=", ".join(sorted(d.Top_alt.unique())),
                         Full_order_changed=int(d.Order_changed.sum()), Max_rank_positions_moved=int(d.Rank_positions_moved.max()),
                         Smallest_top_margin=float(d.CC_margin_top_vs_second.min()), Scenario_of_smallest_margin=d.loc[i, "Scenario_ID"], Note=note))
    add("A (one-at-a-time, +/-25% and +/-50%)", a)
    sweep_in = b[b.Scenario_class != "exploratory (extreme)"]; sweep_ex = b[b.Scenario_class == "exploratory (extreme)"]
    add("B within +/-50% of baseline weight", sweep_in, "overlaps the range tested in Set A")
    add("B exploratory (extreme weights)", sweep_ex, "weights far outside the AHP-approved range; exploratory only")
    add("C (named perspectives)", c)
    allsc = pd.concat([a, b, c], ignore_index=True)
    add("All scenarios (A + B + C)", allsc)
    return pd.DataFrame(rows)

def run_all(X, w0):
    """Everything in one deterministic call (no randomness), so repeated runs give identical results."""
    w0 = np.asarray(w0, float)
    base, brow = baseline(X, w0)
    a, b, c = set_a(X, w0, base), set_b(X, w0, base), set_c(X, w0, base)
    for d in (a, b, c):
        d["Target_vs_baseline_weight_pct"] = [(t / w0[IDS.index(cr)] - 1) * 100 if cr in IDS else np.nan for t, cr in zip(d.Target_weight, d.Changed_criterion)]
    sp = switch_points(X, w0, base)
    return dict(base=base, baseline=brow, A=a, B=b, C=c, switch=sp, summary=summarize(brow, a, b, c, sp))
