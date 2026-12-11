"""Section D - Results & Recommendation dashboard."""
import pandas as pd
import streamlit as st

import dss_charts as charts
import dss_core as core
import dss_ui as ui


def _fmt_change(v):
    return "\u2014" if v == 0 else (f"\u25b2 {v}" if v > 0 else f"\u25bc {-v}")


def render(inp):
    st.subheader("D. Results & Recommendation")
    if inp["errors"]:
        st.error("No results can be shown because the inputs are invalid. Fix the messages in section B or restore the baseline.")
        return
    res, base = inp["result"], core.baseline_result()
    ch = core.changed_inputs(inp["A"], inp["X"])
    rec = core.build_recommendation(res, base)
    cmpd = core.compare_to_baseline(res, base)
    ahp = res["ahp"]

    flag = ui.badge("Inputs modified vs baseline", "b-info") if ch["modified"] else ui.badge("Baseline inputs", "b-ok")
    cons = ui.badge(f"AHP consistent (CR {ahp['CR']:.4f})", "b-ok") if ahp["acceptable"] else ui.badge(f"AHP inconsistent (CR {ahp['CR']:.4f})", "b-bad")
    st.markdown(f"{flag} &nbsp; {cons}", unsafe_allow_html=True)

    st.markdown(f'<div class="reco"><div class="lbl">Recommended alternative</div>'
                f'<div class="big">\U0001F3C6 {rec["best"]} \u2013 {rec["name"]}</div>{rec["summary"]}</div>', unsafe_allow_html=True)
    k = st.columns(4)
    k[0].metric("Closeness coefficient", f"{rec['cc']:.4f}")
    k[1].metric("Margin over runner-up", f"{rec['margin']:.4f}", help=f"Runner-up: {rec['runner']} \u2013 {core.ALT_NAMES[rec['runner']]}")
    k[2].metric("S\u207a / S\u207b", f"{rec['s_plus']:.3f} / {rec['s_minus']:.3f}")
    k[3].metric("AHP CR", f"{ahp['CR']:.4f}")
    if not ahp["acceptable"]:
        st.error("The AHP matrix is inconsistent (CR \u2265 0.10): treat this recommendation as provisional.")

    st.markdown("#### Final ranking")
    r = res["ranking"]
    tab = pd.DataFrame({"Rank": r["Rank"].to_numpy(), "Alternative": [f"{l} \u2013 {n}" for l, n in zip(r.index, r["Alternative"])],
                        "S\u207a": r["S+"].to_numpy(), "S\u207b": r["S-"].to_numpy(), "Ci": r["CC"].to_numpy(),
                        "Baseline rank": [int(base["rank"][l]) for l in r.index],
                        "Change": [_fmt_change(int(cmpd["alts"].loc[l, "Rank change"])) for l in r.index]})
    tab.loc[0, "Alternative"] = "\U0001F3C6 " + tab.loc[0, "Alternative"]
    st.dataframe(tab.style.format({"S\u207a": "{:.4f}", "S\u207b": "{:.4f}", "Ci": "{:.4f}"}), width="stretch", hide_index=True)
    if res["ties"]:
        st.warning("Tied closeness coefficients share a rank.")

    st.markdown("#### Why this alternative ranks first")
    for b in rec["bullets"]:
        st.markdown(f"- {b}")
    for n in rec["notes"]:
        st.caption("\u26a0\ufe0f " + n)

    st.markdown("#### Charts")
    c1, c2 = st.columns(2)
    c1.plotly_chart(charts.cc_bar(res), width="stretch", key="ch_cc")
    c2.plotly_chart(charts.weights_bar(res), width="stretch", key="ch_w")
    c3, c4 = st.columns(2)
    c3.plotly_chart(charts.distances(res), width="stretch", key="ch_d")
    c4.plotly_chart(charts.heatmap(res), width="stretch", key="ch_h")

    st.markdown("#### AHP consistency")
    m = st.columns(4)
    m[0].metric("\u03bb max", f"{ahp['lambda_max']:.4f}")
    m[1].metric("CI", f"{ahp['CI']:.5f}")
    m[2].metric("RI", f"{ahp['RI']:.2f}")
    m[3].metric("CR", f"{ahp['CR']:.5f}", delta="consistent" if ahp["acceptable"] else "inconsistent",
                delta_color="normal" if ahp["acceptable"] else "inverse", delta_arrow="off")
    w = pd.DataFrame({"Criterion": core.CRIT_LABELS, "Weight": res["weights"].to_numpy()}, index=res["weights"].index)
    st.dataframe(w.style.format({"Weight": "{:.4f}"}), width="stretch")

    st.markdown("#### Baseline vs current inputs")
    if not ch["modified"]:
        st.info("Current inputs equal the baseline, so the results below are identical. Change data in section B to compare.")
        chk = core.reproduces_stage5(res)
        if chk["ok"]:
            st.success(f"Verified: these results reproduce the stored Stage 5 project results "
                       f"(max |\u0394weight| = {chk['max_weight_diff']:.1e}, max |\u0394Ci| = {chk['max_cc_diff']:.1e}, same ranking).")
    else:
        if rec["vs_baseline"]:
            st.warning(rec["vs_baseline"])
        else:
            st.info(f"Your changes did not change the ranking: {rec['best']} ({rec['name']}) is still first.")
        with st.expander("What was changed", expanded=True):
            for x in ch["cells"] + ch["pairs"]:
                st.markdown(f"- {x}")
        d1, d2 = st.columns(2)
        d1.plotly_chart(charts.cc_compare(res, base), width="stretch", key="ch_cmp_cc")
        d2.plotly_chart(charts.weights_compare(res, base), width="stretch", key="ch_cmp_w")
        a = cmpd["alts"].drop(columns=["Rank change"])
        st.dataframe(a.style.format({"Baseline CC": "{:.4f}", "Current CC": "{:.4f}", "\u0394 CC": "{:+.4f}"}), width="stretch", hide_index=True)
        wt = cmpd["weights"]
        st.dataframe(wt.style.format({"Baseline weight": "{:.4f}", "Current weight": "{:.4f}", "\u0394 weight": "{:+.4f}"}), width="stretch", hide_index=True)

    s = core.sensitivity_summary()
    if s is not None:
        with st.expander("Stage 6 sensitivity analysis of the baseline (pre-computed in the existing project)"):
            st.caption("Computed earlier by stage6_sensitivity.py for the BASELINE decision matrix only (weights varied). "
                       "It is not recalculated for your edits.")
            st.dataframe(s[["Set", "Scenarios", "Top_alt_changed", "Top_alt_unchanged", "Smallest_top_margin"]], width="stretch", hide_index=True)
