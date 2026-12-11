"""Section C - Apply Decision Techniques: AHP then TOPSIS, step by step."""
import numpy as np
import pandas as pd
import streamlit as st

import config as cfg
import dss_core as core
import dss_ui as ui

IDS = cfg.CRITERIA_IDS
CL = [f"{c['id']} {s}" for c, s in zip(core.CRITERIA, core.CRIT_SHORT)]
AL = [f"{l} \u2013 {core.ALT_NAMES[l]}" for l in core.LETTERS]


def _show(df, fmt="{:.4f}"):
    st.dataframe(df.style.format(fmt), width="stretch")


def render(inp):
    st.subheader("C. Apply Decision Techniques")
    if inp["errors"]:
        st.error("Calculations are unavailable because the inputs are invalid. Fix the messages in section B.")
        return
    res = inp["result"]
    ahp, t = res["ahp"], res["topsis"]
    t1, t2 = st.tabs(["C.1  AHP \u2013 criteria weights", "C.2  TOPSIS \u2013 ranking"])

    with t1:
        st.markdown("**Goal:** turn the pairwise judgments into criteria weights and check that the judgments are consistent.")
        st.markdown("**Step 1 \u2013 Pairwise comparison matrix A and column sums**")
        A = pd.DataFrame(ahp["A"], index=CL, columns=IDS)
        A.loc["Column sum"] = ahp["col_sums"]
        _show(A, "{:.4f}")
        st.markdown("**Step 2 \u2013 Normalised matrix** (each entry divided by its column sum)")
        st.latex(r"\bar a_{ij}=\frac{a_{ij}}{\sum_i a_{ij}}")
        _show(pd.DataFrame(ahp["Anorm"], index=CL, columns=IDS))
        st.markdown("**Step 3 \u2013 Criteria weights** (row average of the normalised matrix)")
        st.latex(r"w_i=\frac{1}{n}\sum_j \bar a_{ij}")
        W = pd.DataFrame({"Criterion": core.CRIT_LABELS, "Weight": ahp["weights"], "Weight (%)": ahp["weights"] * 100,
                          "Eigenvector cross-check": ahp["weights_eig"]}, index=IDS)
        st.dataframe(W.style.format({"Weight": "{:.6f}", "Weight (%)": "{:.2f}", "Eigenvector cross-check": "{:.6f}"}), width="stretch")
        st.markdown("**Step 4 \u2013 Consistency check**")
        st.latex(r"\lambda_{max}=\frac1n\sum_i\frac{(Aw)_i}{w_i},\quad CI=\frac{\lambda_{max}-n}{n-1},\quad CR=\frac{CI}{RI}")
        V = pd.DataFrame({"Weighted sum vector (Aw)": ahp["wsv"], "Consistency vector (Aw / w)": ahp["cv"]}, index=CL)
        _show(V, "{:.6f}")
        m = st.columns(5)
        m[0].metric("\u03bb max", f"{ahp['lambda_max']:.4f}")
        m[1].metric("CI", f"{ahp['CI']:.5f}")
        m[2].metric("RI (n = 5)", f"{ahp['RI']:.2f}")
        m[3].metric("CR", f"{ahp['CR']:.5f}")
        m[4].metric("Threshold", "< 0.10")
        if ahp["acceptable"]:
            st.success(f"Consistent: CR = {ahp['CR']:.4f} < 0.10, so the pairwise judgments are acceptable and the weights are used by TOPSIS.")
        else:
            st.error(f"Inconsistent: CR = {ahp['CR']:.4f} \u2265 0.10. Revise the pairwise comparisons in section B. "
                     "The weights are still passed to TOPSIS so you can see the effect, but the results are flagged as unreliable.")

    with t2:
        st.markdown("**Goal:** rank the alternatives by their closeness to the ideal solution, using the AHP weights from C.1.")
        types = pd.DataFrame([core.TYPES, [f"{w:.4f}" for w in ahp["weights"]]], index=["Type", "AHP weight"], columns=IDS)
        st.dataframe(types, width="stretch")
        st.markdown("**Step 1 \u2013 Decision matrix X** (native units: EGP, fraction, minutes, score, fraction)")
        _show(pd.DataFrame(t["X"], index=AL, columns=IDS), "{:,.4f}")
        st.markdown("**Step 2 \u2013 Vector normalisation**")
        st.latex(r"r_{ij}=\frac{x_{ij}}{\sqrt{\sum_i x_{ij}^2}}")
        _show(pd.DataFrame(t["R"], index=AL, columns=IDS))
        st.markdown("**Step 3 \u2013 Weighted normalised matrix**")
        st.latex(r"v_{ij}=w_j\,r_{ij}")
        _show(pd.DataFrame(t["V"], index=AL, columns=IDS), "{:.5f}")
        st.markdown("**Step 4 \u2013 Ideal solutions** (Benefit: A\u207a = max, A\u207b = min; Cost: A\u207a = min, A\u207b = max)")
        _show(pd.DataFrame({"A\u207a (ideal)": t["A_plus"], "A\u207b (worst)": t["A_minus"]}, index=CL).T, "{:.5f}")
        st.markdown("**Step 5 \u2013 Separation distances**")
        st.latex(r"S_i^{+}=\sqrt{\sum_j (v_{ij}-A_j^{+})^2},\quad S_i^{-}=\sqrt{\sum_j (v_{ij}-A_j^{-})^2}")
        st.markdown("**Step 6 \u2013 Relative closeness coefficient**")
        st.latex(r"C_i=\frac{S_i^{-}}{S_i^{+}+S_i^{-}}")
        D = pd.DataFrame({"S\u207a": t["S_plus"], "S\u207b": t["S_minus"], "Ci": t["CC"], "Rank": res["rank"].to_numpy()}, index=AL)
        st.dataframe(D.style.format({"S\u207a": "{:.5f}", "S\u207b": "{:.5f}", "Ci": "{:.5f}", "Rank": "{:d}"}), width="stretch")
        st.markdown("**Step 7 \u2013 Ranking (best to worst)**")
        r = res["ranking"]
        out = pd.DataFrame({"Rank": r["Rank"].to_numpy(), "Alternative": [f"{l} \u2013 {n}" for l, n in zip(r.index, r["Alternative"])],
                            "Ci": r["CC"].to_numpy()})
        st.dataframe(out.style.format({"Ci": "{:.4f}"}), width="stretch", hide_index=True)
        st.success(f"Highest-ranked alternative: **{res['best']} \u2013 {core.ALT_NAMES[res['best']]}** (Ci = {r.iloc[0]['CC']:.4f}).")
