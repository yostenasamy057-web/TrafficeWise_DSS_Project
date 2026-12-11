"""TrafficWise DSS — redesigned dashboard UI. Core AHP/TOPSIS calculations are unchanged."""
import pandas as pd
import streamlit as st

import dss_content as C
import dss_core as core
import dss_state as state
import dss_ui as ui
import dss_charts as charts
import tab_input
import tab_problem
import tab_results
import tab_techniques

st.set_page_config(
    page_title="TrafficWise | Smart Traffic DSS",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)
ui.inject_css()
state.init_state()
inp = state.current_inputs()

# Sidebar navigation
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">🚦</div><div class="brand-name">TrafficWise</div>'
        '<div class="brand-sub">DECISION SUPPORT SYSTEM</div></div>',
        unsafe_allow_html=True,
    )
    page = st.radio(
        "NAVIGATION",
        ["Dashboard", "Problem & Alternatives", "Decision Matrix", "AHP & TOPSIS Analysis", "Results & Recommendation"],
        label_visibility="visible",
        key="main_navigation",
    )
    st.markdown('<div class="sidebar-foot">SMART DECISIONS.<br>SMARTER CITIES.</div>', unsafe_allow_html=True)
    st.divider()
    if inp["errors"]:
        st.error(f"{len(inp['errors'])} input issue(s) — calculations paused")
    else:
        st.success("Inputs validated")
        st.metric("Recommended option", inp["result"]["best"])
        st.metric("AHP consistency (CR)", f"{inp['result']['ahp']['CR']:.4f}")
    st.button("↺ Restore baseline", on_click=state.restore_baseline, key="restore_sidebar", use_container_width=True)

# Main header
st.markdown(
    f'<div class="top-header"><div><div class="eyebrow">TRAFFICWISE DSS · AHP + TOPSIS</div>'
    f'<h1>{C.PROJECT}</h1><p>Using multi-criteria decision analysis to select the best traffic congestion reduction strategy.</p></div>'
    '<div class="header-status"><span class="status-dot"></span> LIVE ANALYSIS</div></div>',
    unsafe_allow_html=True,
)


def metric_card(icon, value, label, accent="blue"):
    st.markdown(
        f'<div class="metric-card"><div class="metric-icon {accent}">{icon}</div>'
        f'<div><div class="metric-value">{value}</div><div class="metric-label">{label}</div></div></div>',
        unsafe_allow_html=True,
    )


def dashboard():
    if inp["errors"]:
        st.error("Resolve the invalid inputs before reviewing calculated results.")
        for error in inp["errors"]:
            st.write(f"• {error}")
        return
    res = inp["result"]
    ahp = res["ahp"]
    rec = core.build_recommendation(res, core.baseline_result())
    changed = core.changed_inputs(inp["A"], inp["X"])["modified"]

    cards = st.columns(4)
    with cards[0]: metric_card("🚗", "05", "ALTERNATIVES")
    with cards[1]: metric_card("⚖", "05", "EVALUATION CRITERIA", "violet")
    with cards[2]: metric_card("✓", "AHP + TOPSIS", "DECISION METHODS", "green")
    with cards[3]: metric_card("▥", "DYNAMIC", "ANALYSIS & RECOMMENDATION", "cyan")

    st.markdown('<div class="section-heading"><span>01</span> Decision inputs</div>', unsafe_allow_html=True)
    left, right = st.columns([1.12, 1])
    with left:
        st.markdown('<div class="panel-title">Decision Matrix Input</div>', unsafe_allow_html=True)
        perf = inp["perf_display"].copy()
        # perf_display already carries the formatted alternative labels ("A – name")
        # from dss_core.to_display(); its index is not the bare A-E key.
        perf.index = [str(label) for label in perf.index]
        st.dataframe(perf, use_container_width=True, height=252)
        st.caption("Performance values are shown in the application's display units. Edit them under Decision Matrix.")
    with right:
        st.markdown('<div class="panel-title">AHP Pairwise Comparison Matrix</div>', unsafe_allow_html=True)
        labels = [c["id"] for c in core.CRITERIA]
        matrix = pd.DataFrame(inp["A"], index=labels, columns=labels)
        st.dataframe(matrix.style.format("{:.2f}"), use_container_width=True, height=252)
        st.caption("Reciprocal judgments are generated from the current Saaty comparisons.")

    st.markdown('<div class="section-heading"><span>02</span> Analysis overview</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1.05, 1.35])
    with c1:
        st.markdown('<div class="panel-title">AHP Criteria Weights</div>', unsafe_allow_html=True)
        weights = pd.DataFrame({"Criterion": core.CRIT_SHORT, "Weight": ahp["weights"]})
        st.dataframe(weights.style.format({"Weight": "{:.3f}"}), use_container_width=True, hide_index=True, height=220)
        st.metric("Consistency Ratio (CR)", f"{ahp['CR']:.4f}", "Acceptable" if ahp["acceptable"] else "Needs review")
    with c2:
        st.markdown('<div class="panel-title">TOPSIS Ranking</div>', unsafe_allow_html=True)
        ranking = res["ranking"].copy()
        out = pd.DataFrame({"Alternative": [f"{i} · {core.ALT_NAMES[i]}" for i in ranking.index],
                            "Closeness": ranking["CC"].values, "Rank": ranking["Rank"].values})
        st.dataframe(out.style.format({"Closeness": "{:.3f}"}), use_container_width=True, hide_index=True, height=220)
    with c3:
        st.markdown('<div class="panel-title">Key Visualizations</div>', unsafe_allow_html=True)
        st.plotly_chart(charts.weights_donut(ahp["weights"]), use_container_width=True, key="dashboard_weights")
        st.plotly_chart(charts.cc_bar(res), use_container_width=True, key="dashboard_ranking")

    st.markdown('<div class="section-heading"><span>03</span> Final recommendation</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="recommendation"><div class="recommendation-icon">🏆</div><div>'
        f'<div class="recommendation-label">{ "UPDATED RECOMMENDATION" if changed else "BASELINE RECOMMENDATION" }</div>'
        f'<div class="recommendation-title">{rec["best"]} — {rec["name"]}</div>'
        f'<div class="recommendation-copy">{rec["summary"]}</div></div>'
        f'<div class="recommendation-score"><strong>{rec["cc"]:.3f}</strong><span>Closeness coefficient</span></div></div>',
        unsafe_allow_html=True,
    )
    if not ahp["acceptable"]:
        st.warning("The AHP consistency ratio is above the accepted threshold. Treat this recommendation as provisional.")
    st.caption("Project data are literature-informed estimates and team assumptions for a hypothetical corridor, not live traffic measurements.")


if page == "Dashboard":
    dashboard()
elif page == "Problem & Alternatives":
    tab_problem.render()
elif page == "Decision Matrix":
    tab_input.render()
elif page == "AHP & TOPSIS Analysis":
    tab_techniques.render(inp)
elif page == "Results & Recommendation":
    tab_results.render(inp)
