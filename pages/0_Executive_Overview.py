
import streamlit as st
import pandas as pd
import plotly.express as px

from utils.database import query_data

# ==========================================
# HERO HEADER
# ==========================================

st.markdown(
    """
<div style="background: linear-gradient(120deg, #0F172A, #164E63); padding: 32px; border-radius: 14px; margin-bottom: 24px;">
<div style="color: #5EEAD4; font-size: 12px; font-weight: 700; letter-spacing: 2px;">EUROPEAN AUTOMOTIVE MARKET INTELLIGENCE</div>
<div style="color: white; font-size: 36px; font-weight: 750; margin-top: 12px;">Executive Overview</div>
<div style="color: #CBD5E1; font-size: 16px; margin-top: 8px;">Market performance, electric mobility and strategic insights.</div>
<div style="color: #94A3B8; font-size: 13px; margin-top: 16px;">Eurostat | 2013–2025 | Independent Analytics Project</div>
</div>
    """,
    unsafe_allow_html=True
)

# ==========================================
# LOAD DATA
# ==========================================

df = query_data("""
    SELECT *
    FROM sql_market_kpis
    ORDER BY country, year
""")

# ==========================================
# FILTERS
# ==========================================

st.sidebar.header("Overview Filters")

markets = sorted(df["country"].unique())

eu_name = df.loc[
    df["country_code"] == "EU27_2020",
    "country"
].iloc[0]

market = st.sidebar.selectbox(
    "Select Market",
    markets,
    index=markets.index(eu_name)
)

market_df = df[
    df["country"] == market
].sort_values("year")

year = st.sidebar.selectbox(
    "Reporting Year",
    sorted(
        market_df["year"].unique(),
        reverse=True
    )
)

selected = market_df[
    market_df["year"] == year
].iloc[0]

history = market_df[
    market_df["year"] <= year
].copy()

# ==========================================
# FORMATTING HELPERS
# ==========================================

def fmt_number(value):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.0f}"


def fmt_pct(value):

    if pd.isna(value):
        return "N/A"

    return f"{value:.2f}%"


def fmt_delta(value, suffix="%"):

    if pd.isna(value):
        return None

    return f"{value:+.2f}{suffix}"


# ==========================================
# RECOVERY INDEX
# ==========================================

baseline = market_df.loc[
    market_df["year"] == 2019,
    "total_registrations"
]

recovery = float("nan")

if (
    not baseline.empty
    and pd.notna(baseline.iloc[0])
    and baseline.iloc[0] > 0
    and pd.notna(selected["total_registrations"])
):

    recovery = (
        selected["total_registrations"]
        / baseline.iloc[0]
        * 100
    )

# ==========================================
# EXECUTIVE KPIS
# ==========================================

st.subheader(f"{market} — {year}")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Registrations",
    fmt_number(selected["total_registrations"]),
    fmt_delta(selected["total_yoy_growth_pct"])
)

c2.metric(
    "BEV Registrations",
    fmt_number(selected["bev_registrations"]),
    fmt_delta(selected["bev_yoy_growth_pct"])
)

c3.metric(
    "BEV Market Share",
    fmt_pct(selected["bev_market_share_pct"]),
    fmt_delta(
        selected["bev_share_change_pp"],
        " pp"
    )
)

c4.metric(
    "Market Recovery Index",
    "N/A" if pd.isna(recovery)
    else f"{recovery:.2f}",
    help="2019 registration volume = 100"
)

st.caption(
    "Growth indicators compare consecutive years. "
    "BEV share changes are expressed in percentage points."
)

# ==========================================
# DYNAMIC EXECUTIVE INSIGHTS
# ==========================================

st.divider()

st.subheader("Executive Market Insights")

left, right = st.columns(2)

with left:

    market_growth = selected["total_yoy_growth_pct"]
    bev_growth = selected["bev_yoy_growth_pct"]

    if pd.notna(market_growth) and pd.notna(bev_growth):

        difference = bev_growth - market_growth

        if difference > 0:

            st.success(
                f"**Electric mobility outperforms the market**\n\n"
                f"BEV registration growth exceeded overall "
                f"market growth by {difference:.2f} "
                f"percentage points."
            )

        else:

            st.info(
                f"**Electric mobility performance**\n\n"
                f"BEV registration growth was "
                f"{abs(difference):.2f} percentage points "
                f"below or equal to overall market growth."
            )

    else:

        st.info(
            "Annual growth comparison is unavailable "
            "for the selected market and year."
        )

with right:

    if pd.notna(recovery):

        difference = recovery - 100

        if recovery < 100:

            st.warning(
                f"**Market below 2019 levels**\n\n"
                f"Registration volume remains "
                f"{abs(difference):.2f}% below "
                f"the 2019 baseline."
            )

        else:

            st.success(
                f"**Market at or above 2019 levels**\n\n"
                f"Registration volume is "
                f"{difference:.2f}% above "
                f"the 2019 baseline."
            )

    else:

        st.info(
            "The 2019 recovery benchmark is unavailable."
        )

# ==========================================
# HISTORICAL TRENDS
# ==========================================

st.divider()

st.subheader("Historical Market Performance")

left, right = st.columns(2)

with left:

    fig = px.line(
        history,
        x="year",
        y="total_registrations",
        markers=True,
        title="Passenger Car Registrations",
        color_discrete_sequence=["#2563EB"],
        labels={
            "year": "Year",
            "total_registrations": "Registrations"
        }
    )

    fig.update_traces(
        line_width=3,
        connectgaps=False
    )

    fig.update_layout(height=400)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    fig = px.line(
        history,
        x="year",
        y="bev_market_share_pct",
        markers=True,
        title="Electric Vehicle Market Penetration",
        color_discrete_sequence=["#0D9488"],
        labels={
            "year": "Year",
            "bev_market_share_pct": "BEV Share (%)"
        }
    )

    fig.update_traces(
        line_width=3,
        connectgaps=False
    )

    fig.update_layout(
        height=400,
        yaxis_ticksuffix="%"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================
# MARKET VS BEV GROWTH
# ==========================================

st.subheader("Automotive vs. Electric Vehicle Growth")

growth = history[
    [
        "year",
        "total_yoy_growth_pct",
        "bev_yoy_growth_pct"
    ]
].rename(
    columns={
        "total_yoy_growth_pct": "Overall Market",
        "bev_yoy_growth_pct": "Battery Electric"
    }
)

growth = growth.melt(
    id_vars="year",
    var_name="Segment",
    value_name="Growth"
).dropna(subset=["Growth"])

fig = px.bar(
    growth,
    x="year",
    y="Growth",
    color="Segment",
    barmode="group",
    color_discrete_map={
        "Overall Market": "#2563EB",
        "Battery Electric": "#0D9488"
    },
    labels={
        "year": "Year",
        "Growth": "Annual Growth (%)"
    }
)

fig.update_layout(
    height=420,
    yaxis_ticksuffix="%",
    legend_title_text=""
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ==========================================
# EUROPEAN MARKET LEADERS
# ==========================================

st.divider()

st.subheader(f"European Market Leaders — {year}")

countries = df[
    (df["year"] == year)
    & (df["region_type"] != "EU-27 Aggregate")
]

left, right = st.columns(2)

with left:

    top_market = countries.dropna(
        subset=["total_registrations"]
    ).nlargest(
        10,
        "total_registrations"
    ).sort_values(
        "total_registrations"
    )

    fig = px.bar(
        top_market,
        x="total_registrations",
        y="country",
        orientation="h",
        title="Largest Automotive Markets",
        color_discrete_sequence=["#2563EB"],
        labels={
            "country": "",
            "total_registrations": "Registrations"
        }
    )

    fig.update_layout(height=420)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    top_ev = countries.dropna(
        subset=["bev_market_share_pct"]
    ).nlargest(
        10,
        "bev_market_share_pct"
    ).sort_values(
        "bev_market_share_pct"
    )

    fig = px.bar(
        top_ev,
        x="bev_market_share_pct",
        y="country",
        orientation="h",
        title="Leading BEV Adoption Markets",
        color_discrete_sequence=["#0D9488"],
        labels={
            "country": "",
            "bev_market_share_pct": "BEV Share (%)"
        }
    )

    fig.update_layout(
        height=420,
        xaxis_ticksuffix="%"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.caption(
    "Rankings include available reporting countries "
    "and exclude the EU-27 aggregate."
)

# ==========================================
# DATA QUALITY
# ==========================================

st.divider()

st.subheader("Data Transparency")

flags = {
    "Total registrations": selected["total_data_flag"],
    "BEV registrations": selected["bev_data_flag"],
    "Previous-year total": selected["previous_total_flag"],
    "Previous-year BEV": selected["previous_bev_flag"]
}

flagged = {
    name: value
    for name, value in flags.items()
    if pd.notna(value) and str(value).strip()
}

if flagged:

    st.warning(
        "Statistical flags are present in the selected "
        "observations or their preceding observations."
    )

    st.dataframe(
        pd.DataFrame(
            flagged.items(),
            columns=["Indicator", "Flag"]
        ),
        hide_index=True,
        use_container_width=True
    )

else:

    st.caption(
        "No statistical flags supplied for the selected "
        "observations or their preceding observations."
    )

# ==========================================
# DATA EXPORT
# ==========================================

with st.expander("View and Download Underlying Data"):

    export = history[
        [
            "country",
            "year",
            "total_registrations",
            "bev_registrations",
            "bev_market_share_pct",
            "total_yoy_growth_pct",
            "bev_yoy_growth_pct",
            "total_data_flag",
            "bev_data_flag"
        ]
    ]

    st.dataframe(
        export.round(2),
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        "Download Market Data",
        export.to_csv(index=False),
        file_name="executive_overview.csv",
        mime="text/csv"
    )

st.caption(
    "Source: Eurostat | road_eqr_carpda | "
    "Passenger car registrations, not manufacturer sales."
)
