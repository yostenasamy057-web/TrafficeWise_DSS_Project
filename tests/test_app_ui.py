"""UI tests with Streamlit's AppTest: drive the real app script and inspect the rendered elements."""
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import dss_core as core  # noqa: E402


def fresh():
    return AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=90).run()

def sb(at, i, j):
    return next(s for s in at.selectbox if s.key.startswith(f"pw_{i}_{j}_v"))

def reco_html(at):
    return " ".join(m.value for m in at.markdown if "reco" in m.value and "Recommended" in m.value)

def test_app_runs_without_errors_and_has_four_sections():
    at = fresh()
    assert not at.exception
    labels = [t.label for t in at.tabs]
    for lab in ["A. Problem Definition", "B. Data Input", "C. Apply Decision Techniques", "D. Results & Recommendation"]:
        assert lab in labels
    assert "Traffic Signal Retiming" in reco_html(at)

def test_baseline_ui_shows_baseline_ranking_and_verification():
    at = fresh()
    assert any("reproduce the stored Stage 5" in s.value for s in at.success)

def test_changing_pairwise_comparison_updates_results():
    at = fresh()
    for i in range(4):
        sb(at, i, 4).set_value(1 / 9)        # Environmental (CO2) dominates everything
    at.run()
    assert not at.exception
    assert "Dedicated Bus Lanes" in reco_html(at)                   # D wins when CO2 dominates
    assert any("moved the top rank" in w.value for w in at.warning)
    assert any("Inputs modified" in m.value for m in at.markdown)

def test_inconsistent_matrix_shows_warning():
    at = fresh()
    sb(at, 0, 1).set_value(9.0); sb(at, 1, 2).set_value(9.0); sb(at, 0, 2).set_value(1 / 9)
    at.run()
    assert any("inconsistent" in e.value.lower() for e in at.error)

def test_restore_baseline_button():
    at = fresh()
    for i in range(4):
        sb(at, i, 4).set_value(1 / 9)
    at.run()
    assert "Dedicated Bus Lanes" in reco_html(at)
    next(b for b in at.button if b.key == "restore_btn").click().run()
    assert not at.exception
    assert "Traffic Signal Retiming" in reco_html(at)
    assert any("Baseline values restored" in s.value for s in at.success)
    assert sb(at, 0, 1).value == pytest.approx(core.baseline_matrix()[0, 1])

def test_quick_ratings_generate_matrix():
    at = fresh()
    for sl in at.slider:
        if sl.key.startswith("rate_0_"): sl.set_value(1)      # cost rated least important
    at.run()
    next(b for b in at.button if b.key == "apply_ratings_btn").click().run()
    assert not at.exception
    assert sb(at, 0, 1).value < 1          # cost now judged less important than traffic reduction
    assert any("generated from the importance ratings" in s.value for s in at.success)

def test_default_ratings_reproduce_baseline_in_ui():
    at = fresh()
    next(b for b in at.button if b.key == "apply_ratings_btn").click().run()
    assert "Traffic Signal Retiming" in reco_html(at)
    assert not any("Inputs modified" in m.value for m in at.markdown)


# ---------------------------------------------------------------- Section A follows the final Problem Definition PDF
def _all_text(at):
    parts = [m.value for m in at.markdown] + [i.value for i in at.info] + [w.value for w in at.warning] + [c.value for c in at.caption]
    return " ".join(parts)

def test_section_a_matches_problem_definition_pdf():
    txt = _all_text(fresh())
    for phrase in ["Urban Traffic & Transportation Authority (Cairo / Alexandria Metropolitan District)",
                   "Alaa Ahmed, Yostina Samy, Haneen Khaled, Mariam Hany, Julia Malak, Marian Samy",
                   "How can the Urban Traffic & Transportation Authority objectively evaluate",
                   "Standardize Strategy Evaluation", "Quantify Stakeholder Priorities",
                   "Rank & Recommend Optimal Solutions", "Deliver an Interactive DSS Application",
                   "Optimizing signal phase splits, cycle lengths, and corridor green-wave offsets",
                   "Developing new secondary bypass roads", "Widening existing congested arterial roadways",
                   "Allocating exclusive lanes for public transit buses", "Deploying IoT road sensors",
                   "Yields limited capacity gains under extreme saturation", "Reduces roadway lanes available to private cars",
                   "No direct physical capacity expansion or automated signal control",
                   "Standardized Safety Score (1\u201310 scale)", "Euclidean distance"]:
        assert phrase in txt, phrase

def test_section_a_lists_five_alternatives_five_criteria_and_flags_differences():
    at = fresh(); txt = _all_text(at)
    for l, n in core.ALT_NAMES.items():
        assert f"Alternative {l} \u2013 {n}" in txt
    for c in core.CRITERIA:
        assert c["name"] in txt
    assert txt.count("Benefit") >= 3 and txt.count("Cost") >= 2
    assert any("Dataset vs Problem Definition" in w.value for w in at.warning)      # alternative B difference
    assert any("net environmental score" in w.value for w in at.warning)            # criterion 5 wording difference
