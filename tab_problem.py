"""Section A - Problem Definition (primary reference: the final Problem Definition PDF)."""
import streamlit as st

import dss_content as C
import dss_core as core
import dss_ui as ui


def render():
    base = core.baseline_performance()
    st.subheader("A. Problem Definition")
    c1, c2 = st.columns(2)
    c1.markdown(f"**Project**  \n{C.PROJECT}")
    c2.markdown(f"**Organization / Entity**  \n{C.ORGANIZATION}")
    c3, c4 = st.columns(2)
    c3.markdown(f"**System \u00b7 Decision methods**  \n{C.SYSTEM_NAME} \u00b7 {C.METHODS}")
    c4.markdown(f"**Team members**  \n{C.TEAM}")

    st.markdown("#### 1. Organizational context & background")
    for p in C.BACKGROUND:
        st.write(p)

    st.markdown("#### 2. Main problem statement")
    st.info("**Core decision problem:** " + C.PROBLEM)
    st.write(C.PROBLEM_DETAIL)

    st.markdown("#### 3. Project objectives")
    for title, text in C.OBJECTIVES:
        st.markdown(f"- **{title}:** {text}")

    st.markdown("#### 4. Decision alternatives (A\u2013E)")
    st.caption(C.NAMING_NOTE)
    for l in core.LETTERS:
        a = C.ALTERNATIVES[l]
        row = base.loc[l]
        snap = " \u00b7 ".join(f"{core.CRIT_SHORT[j]}: {core.format_value(j, row.iloc[j])}" for j in range(5))
        with st.container(border=True):
            st.markdown(f'<span class="card-t">Alternative {l} \u2013 {core.ALT_NAMES[l]}</span>', unsafe_allow_html=True)
            st.markdown(f"**Operational description:** {a['description']}")
            g, r = st.columns(2)
            g.markdown(f"**Advantages:** {a['advantages']}")
            r.markdown(f"**Limitations:** {a['limitations']}")
            st.caption(f"Baseline data \u2013 {snap}")
            if a["dataset_note"].startswith("DIFFERENCE"):
                note = a["dataset_note"].replace("DIFFERENCE: ", "", 1)
                st.warning("**Dataset vs Problem Definition.** " + note[0].upper() + note[1:])
            else:
                st.caption("Stage 3 dataset note: " + a["dataset_note"])

    st.markdown("#### 5. Evaluation criteria")
    rows = "".join(
        f"<tr><td><b>{c['id']}</b></td><td><b>{c['name']}</b></td><td>{ui.type_badge(c['type'])}</td>"
        f"<td>{C.CRITERIA_TEXT[c['id']]}</td><td>{C.CRITERIA_APP[c['id']]}</td></tr>" for c in core.CRITERIA)
    st.markdown("<table class='crit'><tr><th>ID</th><th>Criterion</th><th>Optimization goal</th>"
                "<th>Measurement &amp; decision relevance (Problem Definition)</th><th>Unit used in this application</th></tr>"
                + rows + "</table>", unsafe_allow_html=True)
    st.warning(C.WORDING_NOTE)

    st.markdown("#### 6. Evaluation methodology")
    for title, text in C.METHODOLOGY:
        st.markdown(f"- **{title}:** {text}")
    st.caption(C.DATA_NOTE)
