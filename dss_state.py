"""Session-state handling. Canonical inputs live in st.session_state; widgets are re-created
(with a new key version) when values are programmatically replaced (reset / apply ratings)."""
import numpy as np
import streamlit as st

import dss_core as core

DEFAULT_RATINGS = [6, 6, 3, 6, 2]   # snap to exactly the approved baseline pairwise matrix


def init_state():
    ss = st.session_state
    if "perf_ver" not in ss:
        ss.perf_ver = ss.pw_ver = ss.rate_ver = 0
        ss.perf_start = core.to_display(core.baseline_performance())
        ss.pw_start = core.upper_from_matrix(core.baseline_matrix())
        ss.perf_cur = ss.perf_start.copy()
        ss.pw_cur = dict(ss.pw_start)
        ss.notice = None


def restore_baseline():
    """Callback: put the original baseline performance values and pairwise judgments back."""
    ss = st.session_state
    ss.perf_start = core.to_display(core.baseline_performance())
    ss.pw_start = core.upper_from_matrix(core.baseline_matrix())
    ss.perf_cur = ss.perf_start.copy()
    ss.pw_cur = dict(ss.pw_start)
    ss.perf_ver += 1
    ss.pw_ver += 1
    ss.rate_ver += 1
    ss.notice = "Baseline values restored (performance matrix and pairwise comparisons)."


def apply_ratings():
    """Callback: turn the 1-9 importance ratings into Saaty pairwise judgments."""
    ss = st.session_state
    ratings = [ss[f"rate_{i}_v{ss.rate_ver}"] for i in range(5)]
    ss.pw_start = core.ratings_to_upper(ratings)
    ss.pw_cur = dict(ss.pw_start)
    ss.pw_ver += 1
    ss.notice = "Pairwise matrix generated from the importance ratings (snapped to the Saaty scale)."


def current_inputs():
    """Return dict(perf_display, upper, A, errors, X, result)."""
    ss = st.session_state
    D, upper = ss.perf_cur, ss.pw_cur
    A = core.matrix_from_upper(upper)
    errors = core.validate_performance(D) + core.validate_pairwise(A)
    X = res = None
    if not errors:
        X = core.to_native(D)
        res = core.run_pipeline(A, X)
    return dict(perf_display=D, upper=upper, A=A, errors=errors, X=X, result=res)
