"""TrafficWise Streamlit interface.

All displayed results are produced by dynamic_backend.run_dss from the current
editable matrices. This app intentionally does not read saved result CSVs.
Run from this directory: streamlit run app.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

import config as cfg
from data_loader import load_decision_matrix, load_judgments
from dynamic_backend import run_dss

st.set_page_config(
    page_title="TrafficWise | Decision Support System",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      :root { --navy:#10243e; --blue:#2463a6; --teal:#11998e; }
      .block-container {padding-top:1.5rem; padding-bottom:2rem; max-width:1500px;}
      [data-testid="stSidebar"] {background:#10243e;}
      [data-testid="stSidebar"] * {color:#f4f7fb;}
      .hero {background:linear-gradient(110deg,#10243e,#1d5682);
             padding:1.35rem 1.5rem;border-radius:14px;color:white;margin-bottom:1rem;}
      .hero h1 {color:white;margin:0;font-size:2rem;}
      .hero p {color:#e4edf6;margin:.35rem 0 0 0;}
      .notice {background:#fff4d6;border-left:5px solid #d99a21;
               padding:.8rem 1rem;border-radius:8px;color:#493a1c;}
      .small-muted {color:#66788a;font-size:.88rem;}
      div[data-testid="stMetric"] {background:#f5f8fc;border:1px solid #e1e8f0;
        padding:14px 16px;border-radius:12px;}
      .stButton>button[kind="primary"] {background:#176b87;border-color:#176b87;}
    </style>
    """,
    unsafe_allow_html=True,
)


def _initial_state():
    if "decision_matrix" not in st.session_state:
        matrix, names, _ = load_decision_matrix()
        judgments, _ = load_judgments()
        judgment_df = pd.read_csv(cfg.JUDGMENTS_CSV)
        st.session_state.decision_matrix = matrix.copy()
        st.session_state.alternative_names = dict(zip(matrix.index, names))
        st.session_state.judgments = judgment_df.copy()
        st.session_state.pairwise_matrix = pd.DataFrame(
            judgments, index=cfg.CRITERIA_IDS, columns=cfg.CRITERIA_IDS
        )
        baseline = run_dss(matrix, st.session_state.pairwise_matrix, run_sensitivity=True)
        st.session_state.result = baseline
        st.session_state.last_calculated_matrix = matrix.copy()
        st.session_state.last_calculated_judgments = judgment_df.copy()


def _build_pairwise(judgments: pd.DataFrame) -> pd.DataFrame:
    ids = cfg.CRITERIA_IDS
    A = np.eye(len(ids), dtype=float)
    for row in judgments.itertuples(index=False):
        i, j = ids.index(str(row.row)), ids.index(str(row.col))
        value = float(row.value)
        A[i, j] = value
        A[j, i] = 1.0 / value
    return pd.DataFrame(A, index=ids, columns=ids)


def _inputs_changed() -> bool:
    if "last_calculated_matrix" not in st.session_state:
        return True
    return (
        not st.session_state.decision_matrix.equals(st.session_state.last_calculated_matrix)
        or not st.session_state.judgments.equals(st.session_state.last_calculated_judgments)
    )


def _calculate():
    pairwise = _build_pairwise(st.session_state.judgments)
    result = run_dss(
        st.session_state.decision_matrix,
        pairwise,
        alternative_names=st.session_state.alternative_names,
        run_sensitivity=True,
    )
    st.session_state.pairwise_matrix = pairwise
    st.session_state.result = result
    st.session_state.last_calculated_matrix = st.session_state.decision_matrix.copy()
    st.session_state.last_calculated_judgments = st.session_state.judgments.copy()


def _show_notice():
    st.markdown(
        '<div class="notice"><b>Dataset scope:</b> This is a hypothetical Greater Cairo corridor '
        'scenario using literature-informed estimates and assumptions, not real Alexandria '
        'field measurements. Recommendations are conditional on the supplied inputs.</div>',
        unsafe_allow_html=True,
    )


def _header(title: str, subtitle: str):
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def _require_result():
    if _inputs_changed():
        st.warning("Your inputs have changed. Select **Calculate current inputs** to refresh all results.")
    return st.session_state.result


_initial_state()

with st.sidebar:
    st.markdown("# 🚦 TrafficWise")
    st.caption("Traffic Management Decision Support System")
    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Problem & Alternatives",
            "Data & Inputs",
            "AHP Analysis",
            "TOPSIS Results",
            "Sensitivity",
            "About",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("DSS Project 2026–2027")
    st.caption("AHP → TOPSIS → Recommendation")

if page == "Overview":
    _header("TrafficWise", "Traffic Management Decision Support System")
    _show_notice()
    result = _require_result()
    rec = result["stage6"]["task_6_7"]["recommendation"]
    ranking = result["stage5"]["ranking"]
    weights = result["stage5"]["weights"]
    cr = result["stage5"]["ahp"]["CR"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Recommended alternative", rec["recommended_alternative"])
    c2.metric("AHP consistency ratio", f"{cr:.6f}", "Acceptable" if cr < cfg.CR_THRESHOLD else "Review judgments")
    c3.metric("Alternatives", len(ranking))
    c4.metric("Criteria", len(weights))

    left, right = st.columns([1.2, 1])
    with left:
        st.subheader("TOPSIS ranking")
        chart = ranking[["CC"]].sort_values("CC", ascending=True).rename(columns={"CC": "Closeness coefficient"})
        st.bar_chart(chart, horizontal=True, x_label="Closeness coefficient")
    with right:
        st.subheader("AHP criteria weights")
        st.bar_chart(weights.set_index("Criterion")["Weight"])

    st.subheader("Current recommendation")
    st.success(
        f'{rec["recommended_alternative"]} is ranked first with a closeness coefficient '
        f'of {rec["closeness_coefficient"]:.4f}.'
    )
    st.write(rec["scope_note"])
    if st.button("Calculate current inputs", type="primary"):
        try:
            _calculate()
            st.success("All calculations refreshed from the current inputs.")
            st.rerun()
        except Exception as exc:
            st.error(f"Calculation could not be completed: {exc}")

elif page == "Problem & Alternatives":
    _header("Problem & Alternatives", "Define the traffic-management decision being evaluated.")
    _show_notice()
    st.subheader("Business problem")
    st.write(
        "Compare five traffic-management alternatives for a hypothetical Greater Cairo "
        "corridor using implementation cost, traffic reduction, travel time, safety, "
        "and CO₂ emission reduction."
    )
    st.subheader("Alternatives")
    X = st.session_state.decision_matrix
    names = st.session_state.alternative_names
    st.dataframe(
        pd.DataFrame({
            "Alternative ID": X.index,
            "Alternative": [names[a] for a in X.index],
        }),
        use_container_width=True,
        hide_index=True,
    )
    st.subheader("Decision criteria")
    st.dataframe(
        pd.DataFrame({
            "ID": cfg.CRITERIA_IDS,
            "Criterion": cfg.CRITERIA_NAMES,
            "Direction": cfg.CRITERIA_TYPES,
            "Unit": cfg.CRITERIA_UNITS,
        }),
        use_container_width=True,
        hide_index=True,
    )

elif page == "Data & Inputs":
    _header("Data & Inputs", "Edit the decision matrix and the ten AHP pairwise judgments.")
    _show_notice()
    st.info("Edit the values below, then select Calculate current inputs. Alternative IDs and judgment pairs are fixed for this project version.")

    st.subheader("1. Alternative performance — Decision Matrix")
    matrix_edit = st.session_state.decision_matrix.reset_index(names="Alternative_ID")
    edited_matrix = st.data_editor(
        matrix_edit,
        use_container_width=True,
        hide_index=True,
        disabled=["Alternative_ID"],
        column_config={
            "Alternative_ID": st.column_config.TextColumn("Alternative", disabled=True),
            **{
                cid: st.column_config.NumberColumn(
                    f"{cid} · {cfg.CRITERIA_NAMES[i]}",
                    min_value=0.0,
                    step=0.001,
                    format="%.6f",
                )
                for i, cid in enumerate(cfg.CRITERIA_IDS)
            },
        },
        key="decision_matrix_editor",
    )
    st.session_state.decision_matrix = edited_matrix.set_index("Alternative_ID")[cfg.CRITERIA_IDS].astype(float)

    st.subheader("2. AHP pairwise judgments")
    st.caption("Enter a comparison between the row criterion and column criterion. Values must remain within the Saaty range 1/9 to 9. The reciprocal matrix is generated automatically.")
    edited_judgments = st.data_editor(
        st.session_state.judgments,
        use_container_width=True,
        hide_index=True,
        disabled=["row", "col", "note"],
        column_config={
            "row": st.column_config.TextColumn("Row criterion", disabled=True),
            "col": st.column_config.TextColumn("Column criterion", disabled=True),
            "value": st.column_config.NumberColumn("Judgment", min_value=1/9, max_value=9.0, step=0.001, format="%.4f"),
        },
        key="ahp_judgments_editor",
    )
    st.session_state.judgments = edited_judgments.copy()

    st.caption("AHP matrix: 5 × 5, diagonal = 1, reciprocal entries are generated from these ten judgments.")
    if st.button("Calculate current inputs", type="primary", use_container_width=True):
        try:
            _calculate()
            st.success("AHP, TOPSIS, analysis tables and sensitivity scenarios recalculated.")
            st.rerun()
        except Exception as exc:
            st.error(f"Input validation / calculation error: {exc}")

    if st.button("Restore approved baseline inputs"):
        matrix, names, _ = load_decision_matrix()
        judgments, _ = load_judgments()
        st.session_state.decision_matrix = matrix.copy()
        st.session_state.alternative_names = dict(zip(matrix.index, names))
        st.session_state.judgments = pd.read_csv(cfg.JUDGMENTS_CSV)
        st.session_state.pairwise_matrix = pd.DataFrame(judgments, index=cfg.CRITERIA_IDS, columns=cfg.CRITERIA_IDS)
        _calculate()
        st.rerun()

elif page == "AHP Analysis":
    _header("AHP Analysis", "How the decision criteria are weighted.")
    result = _require_result()
    ahp = result["stage5"]["ahp"]
    ids = cfg.CRITERIA_IDS
    st.metric("Consistency Ratio (CR)", f'{ahp["CR"]:.6f}', "Acceptable" if ahp["acceptable"] else "Inconsistent — review judgments")
    if not ahp["acceptable"]:
        st.warning("CR is at least 0.10. Review the pairwise judgments before relying on these weights.")
    st.subheader("Pairwise comparison matrix")
    st.dataframe(pd.DataFrame(ahp["A"], index=ids, columns=ids), use_container_width=True)
    st.subheader("Normalized pairwise matrix")
    st.dataframe(pd.DataFrame(ahp["Anorm"], index=ids, columns=ids), use_container_width=True)
    st.subheader("Priority weights")
    st.dataframe(result["stage5"]["weights"].reset_index(), use_container_width=True, hide_index=True)
    st.bar_chart(result["stage5"]["weights"].set_index("Criterion")["Weight"])
    with st.expander("Consistency calculation details"):
        st.write(f'λ max = {ahp["lambda_max"]:.8f}')
        st.write(f'CI = {ahp["CI"]:.8f}')
        st.write(f'RI = {ahp["RI"]:.2f}')
        st.write(f'CR = CI / RI = {ahp["CR"]:.8f}')
        st.dataframe(pd.DataFrame({
            "Criterion": cfg.CRITERIA_NAMES,
            "Weighted sum": ahp["wsv"],
            "Consistency vector": ahp["cv"],
            "Weight": ahp["weights"],
        }), use_container_width=True, hide_index=True)

elif page == "TOPSIS Results":
    _header("TOPSIS Results", "Compare alternatives against the positive and negative ideal solutions.")
    result = _require_result()
    topsis = result["stage5"]["topsis"]
    X = result["inputs"]["decision_matrix"]
    st.subheader("Final ranking")
    st.dataframe(result["stage5"]["ranking"].reset_index(names="Alternative ID"), use_container_width=True, hide_index=True)
    st.bar_chart(result["stage5"]["ranking"][["CC"]].sort_values("CC", ascending=True), horizontal=True)
    with st.expander("Normalized decision matrix"):
        st.dataframe(pd.DataFrame(topsis["R"], index=X.index, columns=cfg.CRITERIA_IDS), use_container_width=True)
    with st.expander("Weighted normalized decision matrix"):
        st.dataframe(pd.DataFrame(topsis["V"], index=X.index, columns=cfg.CRITERIA_IDS), use_container_width=True)
    with st.expander("Positive and negative ideal solutions"):
        st.dataframe(pd.DataFrame({"A+": topsis["A_plus"], "A-": topsis["A_minus"]}, index=cfg.CRITERIA_IDS), use_container_width=True)
    with st.expander("Distances and closeness coefficients"):
        st.dataframe(result["stage5"]["ranking"][["S_plus", "S_minus", "CC", "Rank"]], use_container_width=True)

elif page == "Sensitivity":
    _header("Sensitivity Analysis", "Explore how the ranking responds to alternative criteria weights.")
    result = _require_result()
    sensitivity = result["stage6"]["task_6_6"]
    st.caption("Sensitivity varies criteria weights while keeping the current decision matrix fixed. These are hypothetical scenarios, not forecasts.")
    st.subheader("Scenario summary")
    st.dataframe(sensitivity["summary"], use_container_width=True, hide_index=True)
    st.subheader("Rank-1 switch points")
    st.dataframe(sensitivity["switch"], use_container_width=True, hide_index=True)
    st.subheader("Named perspectives")
    st.dataframe(sensitivity["C"], use_container_width=True, hide_index=True)

elif page == "About":
    _header("About TrafficWise", "From business problems to intelligent decisions.")
    st.write("TrafficWise is an academic Decision Support System for comparing traffic-management alternatives.")
    st.markdown(
        """
        **Implemented methods**
        - **AHP:** derives criteria weights from pairwise judgments and checks consistency.
        - **TOPSIS:** ranks alternatives using weighted normalized performance and distances to ideal solutions.

        **Project scope**
        - Five alternatives and five criteria.
        - AHP feeds its weights into TOPSIS.
        - Users can edit the decision matrix and AHP judgments.
        - Calculations and sensitivity analysis are rerun from the current inputs.

        **Limitations**
        - The input values are estimates and assumptions, not field measurements.
        - TOPSIS rankings are relative to the alternatives included in the decision matrix.
        - Recommendations are conditional and should not be treated as implementation guarantees.
        """
    )
