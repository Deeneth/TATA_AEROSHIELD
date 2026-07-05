import streamlit as st
import plotly.graph_objects as go


@st.cache_resource
def _get_base_gauge_chart(
    label: str,
    min_val: float,
    max_val: float,
    unit: str,
    threshold_value: float,
) -> go.Figure:
    """
    Creates and caches the base structure/layout of the Plotly gauge dial.
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=0.0,
        domain={"x": [0.05, 0.95], "y": [0.08, 0.75]},
        number={"font": {"size": 24, "color": "#ffffff", "family": "Courier New"}},
        gauge={
            "axis": {
                "range": [min_val, max_val],
                "tickcolor": "#555555",
                "tickwidth": 1,
            },
            "bar": {"color": "#00e1d9"},
            "bgcolor": "#222222",
            "borderwidth": 0,
            "steps": [{"range": [min_val, max_val], "color": "#111111"}],
            "threshold": {
                "line": {"color": "red", "width": 2},
                "thickness": 0.75,
                "value": threshold_value,
            },
        },
    ))

    fig.update_layout(
        title={
            "text": f"<b>{label}</b><br><span style='font-size:0.82em;color:#8b949e'>{unit}</span>",
            "y": 0.92,
            "x": 0.5,
            "xanchor": "center",
            "yanchor": "top",
            "font": {"size": 13, "color": "#ffffff"},
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#ffffff", "family": "Outfit, Inter, Arial, sans-serif"},
        height=200,
        margin=dict(l=25, r=25, t=65, b=15),
    )
    return fig


def create_gauge_chart(
    label: str,
    value: float,
    min_val: float,
    max_val: float,
    unit: str,
    color: str = "#00e1d9",
    critical_threshold: float = None,
    is_low_critical: bool = False,
) -> go.Figure:
    """
    Returns a Plotly gauge figure.
    Uses a cached base structure and updates only the current value and color.
    """
    threshold_value = critical_threshold if critical_threshold is not None else max_val
    base_fig = _get_base_gauge_chart(label, min_val, max_val, unit, threshold_value)
    
    fig = go.Figure(base_fig)
    
    bar_color = color
    if critical_threshold is not None:
        if is_low_critical:
            if value < critical_threshold:
                bar_color = "#ff3333"
            elif value < critical_threshold * 1.2:
                bar_color = "#ffaa00"
        else:
            if value > critical_threshold:
                bar_color = "#ff3333"
            elif value > critical_threshold * 0.85:
                bar_color = "#ffaa00"

    fig.data[0].value = value
    fig.data[0].gauge.bar.color = bar_color
    return fig

