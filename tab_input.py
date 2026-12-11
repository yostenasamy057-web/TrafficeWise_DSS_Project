"""Section B - Data Input: edit performance values, pairwise comparisons, criteria importance."""
import numpy as np
import pandas as pd
import streamlit as st

import dss_core as core
import dss_charts as charts
import dss_state as state
import dss_ui as ui
from ahp import run_ahp


def render():
    ss = st.session_state
    st.subheader("B. Data Input")
    st.write("Edit the values below. Every change is validated and feeds directly into AHP, TOPSIS and the results dashboard.")
    top = st.columns([3, 1])
    top[0].caption("Original baseline = Stage 3 dataset (performance values) and the approved AHP judgments.")
    top[1].button("\u21ba Restore baseline values", on_click=state.restore_baseline, key="restore_btn", width="stretch")
    if ss.get("notice"):
        st.success(ss.notice)
        ss.notice = None

    # ------------------------------------------------------------------ criteria legend
    st.markdown("#### 1. Criteria, units and type")
    rows = "".join(f"<tr><td><b>{c['id']}</b></td><td>{c['name']}</td><td>{c['unit']}</td><td>{ui.type_badge(c['type'])}</td></tr>"
                   for c in core.CRITERIA)
    st.markdown("<table class='crit'><tr><th>ID</th><th>Criterion</th><th>Unit</th><th>Type</th></tr>" + rows + "</table>",
                unsafe_allow_html=True)

    # ------------------------------------------------------------------ performance matrix
    st.markdown("#### 2. Performance of the five alternatives")
    st.caption("Double-click a cell to edit. \u2193 = Cost criterion (lower is better), \u2191 = Benefit criterion (higher is better). "
               "Cost is shown in million EGP and percentages as 0\u2013100; calculations use EGP and fractions. "
               "Press Enter to confirm a value, then click outside the table to apply it.")
    tmax = core.baseline_travel_time()
    cfgc = {
        core.EDITOR_COLS[0]: st.column_config.NumberColumn(min_value=0.0, format="%.4f", required=True,
                                                          help="Implementation Cost, million EGP (Cost: minimize). Must be > 0."),
        core.EDITOR_COLS[1]: st.column_config.NumberColumn(min_value=0.0, max_value=100.0, format="%.2f", required=True,
                                                          help="Traffic Reduction, % (Benefit: maximize). 0\u2013100."),
        core.EDITOR_COLS[2]: st.column_config.NumberColumn(min_value=0.0, max_value=float(tmax), format="%.2f", required=True,
                                                          help=f"Travel Time after implementation, minutes (Cost: minimize). >0 and \u2264 {tmax:g}."),
        core.EDITOR_COLS[3]: st.column_config.NumberColumn(min_value=1.0, max_value=10.0, format="%.2f", required=True,
                                                          help="Safety score 1\u201310 (Benefit: maximize)."),
        core.EDITOR_COLS[4]: st.column_config.NumberColumn(min_value=-20.0, max_value=100.0, format="%.2f", required=True,
                                                          help="CO\u2082 emission reduction, % (Benefit: maximize). -20 to 100."),
    }
    edited = st.data_editor(ss.perf_start, key=f"perf_editor_v{ss.perf_ver}", column_config=cfgc,
                            num_rows="fixed", width="stretch", hide_index=False)
    ss.perf_cur = edited
    perr = core.validate_performance(edited)
    if perr:
        st.error("**Invalid performance data \u2013 calculations are paused until this is fixed:**\n\n" + "\n".join(f"- {e}" for e in perr))
    with st.expander("Data provenance: which values are sourced and which are assumptions"):
        st.caption("Basis and source IDs come from the Stage 3 Dataset (Inputs sheet). S7 = team assumption / expert judgement.")
        st.dataframe(core.provenance(), width="stretch")
        st.dataframe(core.data_sources(), width="stretch", hide_index=True,
                     column_config={"URL": st.column_config.LinkColumn("URL")})

    # ------------------------------------------------------------------ criteria importance
    st.markdown("#### 3. Relative importance of the criteria (AHP)")
    with st.expander("Quick option: rate each criterion's importance from 1 to 9"):
        st.caption("Each pairwise judgment becomes rating(i) / rating(j), snapped to the nearest Saaty value. "
                   "Press the button to write the result into the pairwise matrix below. "
                   "The default ratings (6, 6, 3, 6, 2) reproduce the approved baseline judgments.")
        cols = st.columns(5)
        for i, c in enumerate(core.CRIT_SHORT):
            cols[i].slider(c, 1, 9, state.DEFAULT_RATINGS[i], key=f"rate_{i}_v{ss.rate_ver}")
        st.button("Generate pairwise matrix from ratings", on_click=state.apply_ratings, key="apply_ratings_btn")

    st.markdown("**Pairwise comparisons** \u2013 how much more important is the criterion on the left than the one on the right? "
                "(Saaty 1\u20139 scale; the lower triangle is filled automatically with reciprocals.)")
    upper = {}
    cols = st.columns(2)
    for n, (i, j) in enumerate(core.PAIRS):
        start = ss.pw_start[(i, j)]
        idx = int(np.argmin([abs(np.log(s) - np.log(start)) for s in core.SAATY_VALUES]))
        with cols[n % 2]:
            upper[(i, j)] = st.selectbox(f"{core.CRIT_SHORT[i]}  vs  {core.CRIT_SHORT[j]}", core.SAATY_VALUES, index=idx,
                                         format_func=core.saaty_label, key=f"pw_{i}_{j}_v{ss.pw_ver}")
    ss.pw_cur = upper
    A = core.matrix_from_upper(upper)
    aerr = core.validate_pairwise(A)
    if aerr:
        st.error("\n".join(aerr))
        return
    labels = [f"{c['id']} {s}" for c, s in zip(core.CRITERIA, core.CRIT_SHORT)]
    st.markdown("**Complete pairwise comparison matrix**")
    st.dataframe(pd.DataFrame(A, index=labels, columns=[c["id"] for c in core.CRITERIA]).style.format("{:.3f}"), width="stretch")

    a = run_ahp(A)
    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown("**Resulting criteria weights (live preview)**")
        st.plotly_chart(charts.weights_donut(a["weights"]), width="stretch", key="input_donut")
    with c2:
        st.metric("Consistency Ratio (CR)", f"{a['CR']:.4f}")
        st.markdown(ui.badge("Consistent (CR < 0.10)", "b-ok") if a["acceptable"]
                    else ui.badge("Inconsistent (CR \u2265 0.10) \u2013 revise judgments", "b-bad"), unsafe_allow_html=True)
        st.caption("Full AHP calculation is shown in section C.")
