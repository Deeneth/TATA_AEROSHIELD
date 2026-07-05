import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


@st.cache_resource
def _get_base_trend_chart(title: str, y_label: str, color: str) -> go.Figure:
    """
    Creates and caches the base structure/layout of the Plotly trend chart.
    """
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=[],
            y=[],
            mode="lines+markers",
            line=dict(width=2, shape="linear", color=color),
            marker=dict(size=3, opacity=0.7),
            showlegend=False,
        )
    )
    fig.update_layout(
        title=title,
        paper_bgcolor="rgba(15,15,20,0.6)",
        plot_bgcolor="rgba(0,0,0,0)",
        title_font={"size": 15, "color": "#ffffff", "family": "Outfit, Inter, sans-serif"},
        font={"color": "#aaaaaa", "family": "Outfit, Inter, sans-serif"},
        xaxis=dict(
            title="Timestamp",
            showgrid=True,
            gridcolor="#333333",
            linecolor="#555555",
            tickangle=45,
        ),
        yaxis=dict(
            title=y_label,
            showgrid=True,
            gridcolor="#333333",
            linecolor="#555555",
        ),
        margin=dict(l=40, r=20, t=40, b=50),
        height=300,
    )
    return fig


def create_trend_chart(
    df: pd.DataFrame,
    y_col: str,
    title: str,
    y_label: str,
    color: str = "#00e1d9",
) -> go.Figure:
    """
    Returns a Plotly line chart for the given column.
    Uses a cached base structure and updates only the trace data.
    """
    base_fig = _get_base_trend_chart(title, y_label, color)
    fig = go.Figure(base_fig)

    if df.empty or y_col not in df.columns:
        fig.add_annotation(
            text="No telemetry data recorded yet.",
            showarrow=False,
            font=dict(size=16, color="gray"),
            xref="paper", yref="paper", x=0.5, y=0.5,
        )
        fig.update_layout(
            xaxis={"visible": False},
            yaxis={"visible": False},
        )
        return fig

    # Dynamically bind telemetry series to trace
    fig.data[0].x = df["timestamp"]
    fig.data[0].y = df[y_col]
    return fig

