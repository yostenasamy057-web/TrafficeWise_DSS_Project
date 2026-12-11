"""Plotly figures for the dashboard. All inputs are results of dss_core.run_pipeline."""
import textwrap

import numpy as np
import plotly.graph_objects as go

import config as cfg
import dss_core as core

ALT_COLORS = {"A": "#0072B2", "B": "#E69F00", "C": "#009E73", "D": "#AA3377", "E": "#555555"}
_LAYOUT = dict(template="plotly_white", margin=dict(l=10, r=10, t=50, b=10),
               font=dict(size=13), legend=dict(orientation="h", y=-0.25))


def _alt_label(l):
    return f"{l} \u2013 {core.ALT_NAMES[l]}"


def _wrapped(l):
    """Short multi-line axis label for vertical x axes (avoids overlapping text)."""
    return f"<b>{l}</b><br>" + "<br>".join(textwrap.wrap(core.ALT_NAMES[l], 14))


def cc_bar(res):
    r = res["ranking"].iloc[::-1]
    fig = go.Figure(go.Bar(
        x=r["CC"], y=[_alt_label(l) for l in r.index], orientation="h",
        marker_color=[ALT_COLORS[l] for l in r.index],
        text=[f"{v:.4f}" for v in r["CC"]], textposition="outside"))
    fig.update_layout(title="TOPSIS closeness coefficient (higher is better)", xaxis=dict(range=[0, 1.1], title="Ci"),
                      showlegend=False, height=340, **{k: v for k, v in _LAYOUT.items() if k != "legend"})
    return fig


def weights_bar(res):
    w = res["weights"].sort_values()
    names = [core.CRIT_SHORT[cfg.CRITERIA_IDS.index(c)] for c in w.index]
    fig = go.Figure(go.Bar(x=w.to_numpy() * 100, y=names, orientation="h", marker_color="#1F6FEB",
                           text=[f"{v:.1%}" for v in w], textposition="outside"))
    fig.update_layout(title="AHP criteria weights", xaxis=dict(title="Weight (%)", range=[0, max(w) * 100 * 1.25]),
                      showlegend=False, height=340, **{k: v for k, v in _LAYOUT.items() if k != "legend"})
    return fig


def distances(res):
    r = res["ranking"]
    lab = [_wrapped(l) for l in r.index]
    fig = go.Figure([go.Bar(name="S\u207a (distance to ideal, lower is better)", x=lab, y=r["S+"], marker_color="#D55E00"),
                     go.Bar(name="S\u207b (distance to worst, higher is better)", x=lab, y=r["S-"], marker_color="#009E73")])
    fig.update_layout(barmode="group", title="Separation measures", height=380, **_LAYOUT)
    return fig


def cc_compare(cur, base):
    labs = [_wrapped(l) for l in core.LETTERS]
    fig = go.Figure([go.Bar(name="Baseline", x=labs, y=base["cc"].to_numpy(), marker_color="#9AA5B1"),
                     go.Bar(name="Current inputs", x=labs, y=cur["cc"].to_numpy(), marker_color="#1F6FEB")])
    fig.update_layout(barmode="group", title="Closeness coefficient: baseline vs current", height=380,
                      yaxis=dict(range=[0, 1.05], title="Ci"), **_LAYOUT)
    return fig


def weights_compare(cur, base):
    fig = go.Figure([go.Bar(name="Baseline", x=core.CRIT_SHORT, y=base["weights"].to_numpy() * 100, marker_color="#9AA5B1"),
                     go.Bar(name="Current inputs", x=core.CRIT_SHORT, y=cur["weights"].to_numpy() * 100, marker_color="#1F6FEB")])
    fig.update_layout(barmode="group", title="AHP weights: baseline vs current (%)", height=380, **_LAYOUT)
    return fig


def heatmap(res):
    sc = core.performance_scores(res["X"])
    txt = [[core.format_value(j, res["X"].iloc[i, j]) for j in range(5)] for i in range(5)]
    fig = go.Figure(go.Heatmap(z=sc.to_numpy(), x=core.CRIT_SHORT, y=[_alt_label(l) for l in sc.index],
                               text=txt, texttemplate="%{text}", colorscale="RdYlGn", zmin=0, zmax=1,
                               colorbar=dict(title="0 = worst<br>1 = best")))
    fig.update_layout(title="Performance on each criterion (colour = relative position, direction-aware)",
                      height=380, yaxis=dict(autorange="reversed"), **{k: v for k, v in _LAYOUT.items() if k != "legend"})
    return fig


def weights_donut(w):
    fig = go.Figure(go.Pie(labels=core.CRIT_SHORT, values=np.asarray(w) * 100, hole=0.5, sort=False,
                           textinfo="label+percent"))
    fig.update_layout(height=320, showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
    return fig
