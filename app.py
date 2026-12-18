
import streamlit as st

from utils.styles import (
    apply_styles,
    render_sidebar,
    render_footer
)

# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="European Automotive Market Intelligence",
    page_icon="🚘",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# SHARED STYLING
# ==========================================

apply_styles()

render_sidebar()

# ==========================================
# PAGE DEFINITIONS
# ==========================================

overview = st.Page(
    "pages/0_Executive_Overview.py",
    title="Executive Overview",
    icon=":material/dashboard:",
    default=True
)

market_performance = st.Page(
    "pages/1_Market_Performance.py",
    title="Market Performance",
    icon=":material/monitoring:"
)

ev_adoption = st.Page(
    "pages/2_EV_Adoption.py",
    title="EV Adoption",
    icon=":material/electric_car:"
)

country_comparison = st.Page(
    "pages/3_Country_Comparison.py",
    title="Country Comparison",
    icon=":material/public:"
)

methodology = st.Page(
    "pages/4_Methodology_and_Insights.py",
    title="Methodology & Insights",
    icon=":material/description:"
)

# ==========================================
# NAVIGATION
# ==========================================

navigation = st.navigation(
    [
        overview,
        market_performance,
        ev_adoption,
        country_comparison,
        methodology
    ],
    position="hidden"
)

# ==========================================
# CUSTOM SIDEBAR
# ==========================================

with st.sidebar:

    st.caption("MARKET INTELLIGENCE")

    st.page_link(overview)
    st.page_link(market_performance)
    st.page_link(ev_adoption)
    st.page_link(country_comparison)
    st.page_link(methodology)

    st.divider()

# ==========================================
# RUN SELECTED PAGE
# ==========================================

navigation.run()

# ==========================================
# SHARED FOOTER
# ==========================================

render_footer()
