
import streamlit as st
import plotly.io as pio


COLORS = {
    "navy": "#0F172A",
    "blue": "#2563EB",
    "teal": "#0D9488",
    "green": "#10B981",
    "red": "#EF4444",
    "amber": "#F59E0B",
    "muted": "#64748B",
    "background": "#F8FAFC",
    "border": "#E2E8F0"
}


def apply_styles():

    st.markdown("""
    <style>

    /* Main application container */

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
        padding-left: 2.5rem;
        padding-right: 2.5rem;
    }

    /* Typography */

    h1 {
        color: #0F172A;
        font-weight: 750;
        letter-spacing: -1.2px;
    }

    h2 {
        color: #0F172A;
        font-weight: 650;
        letter-spacing: -0.5px;
    }

    h3 {
        color: #1E293B;
        font-weight: 600;
    }

    /* KPI cards */

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 18px;
        min-height: 120px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }

    [data-testid="stMetricLabel"] {
        color: #64748B;
    }

    [data-testid="stMetricValue"] {
        color: #0F172A;
        font-weight: 700;
        font-size: 30px;
    }

    /* Sidebar */

    [data-testid="stSidebar"] {
        background-color: #F1F5F9;
        border-right: 1px solid #E2E8F0;
    }

    [data-testid="stSidebarNav"] {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }

    [data-testid="stSidebarNav"] a {
        border-radius: 8px;
        margin-bottom: 4px;
    }

    [data-testid="stSidebarNav"] a:hover {
        background-color: #E2E8F0;
    }

    /* Interactive charts */

    [data-testid="stPlotlyChart"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 10px;
    }

    /* Data tables */

    [data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
    }

    /* Buttons */

    .stButton > button,
    .stDownloadButton > button {
        border-radius: 8px;
        font-weight: 500;
    }

    /* Expandable sections */

    [data-testid="stExpander"] {
        border-radius: 10px;
        background-color: #FFFFFF;
    }

    /* Dividers */

    hr {
        border-color: #E2E8F0;
        margin-top: 2rem;
        margin-bottom: 2rem;
    }

    /* Footer */

    .dashboard-footer {
        color: #64748B;
        font-size: 12px;
        text-align: center;
        padding: 20px 0;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        [data-testid="stMetricValue"] {
            font-size: 24px;
        }
    }

    </style>
    """, unsafe_allow_html=True)

    pio.templates.default = "plotly_white"



def render_sidebar():

    with st.sidebar:

        st.markdown(
            """
<div style="padding: 15px 0 20px 0; border-bottom: 1px solid #CBD5E1; margin-bottom: 20px;">
    <div style="font-size: 10px; font-weight: 700; letter-spacing: 2px; color: #0D9488;">
        AUTOMOTIVE ANALYTICS
    </div>
    <div style="font-size: 23px; font-weight: 750; color: #0F172A; line-height: 1.2; margin-top: 8px;">
        European Market Intelligence
    </div>
    <div style="font-size: 12px; color: #64748B; margin-top: 8px;">
        Eurostat | 2013–2025
    </div>
</div>
            """,
            unsafe_allow_html=True
        )


def render_footer():

    st.markdown("""
    <div class="dashboard-footer">
        European Automotive Market Intelligence
        &nbsp;·&nbsp;
        Independent Data Analytics Project
        <br>
        Data Source: Eurostat
        &nbsp;·&nbsp;
        Python, DuckDB, Plotly and Streamlit
    </div>
    """, unsafe_allow_html=True)
