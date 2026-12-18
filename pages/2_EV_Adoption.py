
import streamlit as st
import pandas as pd
import plotly.express as px

from utils.database import query_data

st.title("Electric Vehicle Adoption")

st.caption(
    "Electric mobility trends, market penetration "
    "and potential growth opportunities | Eurostat"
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
# SIDEBAR FILTERS
# ==========================================

st.sidebar.header("EV Analytics Filters")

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

year = st.sidebar.selectbox(
    "Reporting Year",
    sorted(df["year"].unique(), reverse=True)
)

scope = st.sidebar.radio(
    "Country Ranking Scope",
    ["All Reporting Countries", "EU Member States"]
)

minimum_bev = st.sidebar.number_input(
    "Minimum Previous-Year BEV Registrations",
    min_value=1,
    max_value=100000,
    value=1000,
    step=500
)

market_df = df[
    (df["country"] == market)
    & (df["year"] <= year)
].sort_values("year")

selected = market_df[
    market_df["year"] == year
]

# ==========================================
# FORMATTING HELPERS
# ==========================================

def fmt_number(value):
    return "N/A" if pd.isna(value) else f"{value:,.0f}"


def fmt_pct(value):
    return "N/A" if pd.isna(value) else f"{value:.2f}%"


def fmt_delta(value, suffix="%"):
    if pd.isna(value):
        return None

    return f"{value:+.2f}{suffix}"


# ==========================================
# KPI CARDS
# ==========================================

st.subheader(f"{market} — {year}")

if selected.empty:
    st.warning(
        "No observations available for this market and year."
    )

else:
    row = selected.iloc[0]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "BEV Registrations",
        fmt_number(row["bev_registrations"])
    )

    c2.metric(
        "BEV Market Share",
        fmt_pct(row["bev_market_share_pct"]),
        fmt_delta(row["bev_share_change_pp"], " pp")
    )

    c3.metric(
        "BEV Annual Growth",
        fmt_pct(row["bev_yoy_growth_pct"])
    )

    additional_bevs = (
        row["bev_registrations"]
        - row["previous_bev"]
    )

    if row["previous_year"] != year - 1:
        additional_bevs = float("nan")

    c4.metric(
        "Net Change in Annual BEV Registrations",
        fmt_number(additional_bevs)
    )

st.divider()

# ==========================================
# HISTORICAL EV TRENDS
# ==========================================

left, right = st.columns(2)

with left:

    st.subheader("BEV Registration Trends")

    fig = px.line(
        market_df,
        x="year",
        y="bev_registrations",
        markers=True,
        labels={
            "year": "Year",
            "bev_registrations": "BEV Registrations"
        },
        color_discrete_sequence=["#10B981"]
    )

    fig.update_traces(connectgaps=False)
    fig.update_layout(height=380)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader("BEV Market Penetration")

    fig = px.line(
        market_df,
        x="year",
        y="bev_market_share_pct",
        markers=True,
        labels={
            "year": "Year",
            "bev_market_share_pct": "BEV Market Share (%)"
        },
        color_discrete_sequence=["#0D9488"]
    )

    fig.update_traces(connectgaps=False)

    fig.update_layout(
        height=380,
        yaxis_ticksuffix="%"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================
# COUNTRY DATA
# ==========================================

countries = df[
    (df["year"] == year)
    & (df["region_type"] != "EU-27 Aggregate")
].copy()

if scope == "EU Member States":

    countries = countries[
        countries["region_type"] == "EU Member State"
    ]

# ==========================================
# EV ADOPTION LEADERS
# ==========================================

st.divider()

st.subheader(f"EV Market Leaders — {year}")

left, right = st.columns(2)

with left:

    adoption = countries.dropna(
        subset=["bev_market_share_pct"]
    ).nlargest(
        10,
        "bev_market_share_pct"
    ).sort_values(
        "bev_market_share_pct"
    )

    fig = px.bar(
        adoption,
        x="bev_market_share_pct",
        y="country",
        orientation="h",
        title="Top Markets by BEV Adoption",
        labels={
            "country": "",
            "bev_market_share_pct": "BEV Market Share (%)"
        },
        color_discrete_sequence=["#0D9488"]
    )

    fig.update_layout(
        height=450,
        xaxis_ticksuffix="%"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    volume = countries.dropna(
        subset=["bev_registrations"]
    ).nlargest(
        10,
        "bev_registrations"
    ).sort_values(
        "bev_registrations"
    )

    fig = px.bar(
        volume,
        x="bev_registrations",
        y="country",
        orientation="h",
        title="Top Markets by BEV Volume",
        labels={
            "country": "",
            "bev_registrations": "BEV Registrations"
        },
        color_discrete_sequence=["#2563EB"]
    )

    fig.update_layout(height=450)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================
# FASTEST-GROWING EV MARKETS
# ==========================================

st.divider()

st.subheader("Fastest-Growing BEV Markets")

growth = countries[
    (countries["previous_bev"] >= minimum_bev)
    & countries["bev_yoy_growth_pct"].notna()
].copy()

growth["additional_bevs"] = (
    growth["bev_registrations"]
    - growth["previous_bev"]
)

growth["quality_status"] = growth.apply(
    lambda row: (
        "Break in time series"
        if "b" in [
            str(row["bev_data_flag"]),
            str(row["previous_bev_flag"])
        ]
        else "Flagged observation"
        if pd.notna(row["bev_data_flag"])
        or pd.notna(row["previous_bev_flag"])
        else "No flag supplied"
    ),
    axis=1
)

exclude_breaks = st.checkbox(
    "Exclude comparisons with breaks in time series",
    value=True
)

if exclude_breaks:

    growth = growth[
        growth["quality_status"] != "Break in time series"
    ]

top_growth = growth.nlargest(
    10,
    "bev_yoy_growth_pct"
).sort_values(
    "bev_yoy_growth_pct"
)

fig = px.bar(
    top_growth,
    x="bev_yoy_growth_pct",
    y="country",
    orientation="h",
    color="quality_status",
    hover_data=[
        "previous_bev",
        "bev_registrations",
        "additional_bevs"
    ],
    color_discrete_map={
        "No flag supplied": "#10B981",
        "Flagged observation": "#F59E0B",
        "Break in time series": "#EF4444"
    },
    labels={
        "country": "",
        "bev_yoy_growth_pct": "BEV Annual Growth (%)",
        "quality_status": "Data Quality"
    }
)

fig.update_layout(
    height=450,
    xaxis_ticksuffix="%"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.caption(
    f"Growth rankings require at least "
    f"{minimum_bev:,} previous-year BEV registrations "
    "to reduce small-base distortions."
)

# ==========================================
# MARKET OPPORTUNITY ANALYSIS
# ==========================================

st.divider()

st.subheader("Market Size vs. EV Adoption")

st.write(
    "Identify large automotive markets with relatively "
    "low battery-electric vehicle adoption."
)

eu = df[
    (df["country_code"] == "EU27_2020")
    & (df["year"] == year)
]

eu_share = (
    eu.iloc[0]["bev_market_share_pct"]
    if not eu.empty
    else float("nan")
)

scatter_data = countries.dropna(
    subset=[
        "total_registrations",
        "bev_market_share_pct",
        "bev_registrations"
    ]
)

scatter_data = scatter_data[
    scatter_data["total_registrations"] > 0
]

fig = px.scatter(
    scatter_data,
    x="total_registrations",
    y="bev_market_share_pct",
    size="bev_registrations",
    color="region_type",
    hover_name="country",
    log_x=True,
    size_max=55,
    labels={
        "total_registrations": "Total Registrations (Log Scale)",
        "bev_market_share_pct": "BEV Market Share (%)",
        "region_type": "Region"
    }
)

if pd.notna(eu_share):

    fig.add_hline(
        y=eu_share,
        line_dash="dash",
        annotation_text=f"EU Benchmark: {eu_share:.2f}%"
    )

fig.update_layout(
    height=550,
    yaxis_ticksuffix="%"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ==========================================
# POTENTIAL GROWTH MARKETS
# ==========================================

st.subheader("Potential Markets for Further Research")

minimum_market_size = st.slider(
    "Minimum Annual Vehicle Registrations",
    min_value=50000,
    max_value=1000000,
    value=250000,
    step=50000
)

if pd.notna(eu_share):

    opportunities = countries[
        (countries["region_type"] == "EU Member State")
        & (
            countries["total_registrations"]
            >= minimum_market_size
        )
        & (
            countries["bev_market_share_pct"]
            < eu_share
        )
    ].copy()

    opportunities["adoption_gap_pp"] = (
        eu_share
        - opportunities["bev_market_share_pct"]
    )

    opportunities = opportunities.sort_values(
        "total_registrations",
        ascending=False
    )

    if opportunities.empty:

        st.info(
            "No markets meet the selected screening criteria."
        )

    else:

        st.dataframe(
            opportunities[
                [
                    "country",
                    "total_registrations",
                    "bev_registrations",
                    "bev_market_share_pct",
                    "adoption_gap_pp",
                    "bev_data_flag",
                    "total_data_flag"
                ]
            ].round(2),
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "Download Market Opportunity Data",
            opportunities.to_csv(index=False),
            file_name="ev_market_opportunities.csv",
            mime="text/csv"
        )

else:

    st.info(
        "The EU benchmark is unavailable for this year."
    )

st.info(
    "Low EV adoption does not automatically imply "
    "high commercial potential. Additional research "
    "into infrastructure, affordability, regulation "
    "and consumer demand is required."
)

# ==========================================
# DATA QUALITY AND TRANSPARENCY
# ==========================================

st.divider()

st.subheader("Data Quality & Transparency")

flagged = countries[
    countries["bev_data_flag"].notna()
    | countries["total_data_flag"].notna()
    | countries["previous_bev_flag"].notna()
]

with st.expander("View statistical quality flags"):

    st.dataframe(
        flagged[
            [
                "country",
                "year",
                "bev_data_flag",
                "total_data_flag",
                "previous_bev_flag"
            ]
        ],
        hide_index=True,
        use_container_width=True
    )

    st.markdown("""
    - **i:** Imputed observation
    - **e:** Estimated observation
    - **b:** Break in time series
    - **Empty:** No flag supplied
    """)

st.caption(
    "Source: Eurostat | road_eqr_carpda | "
    "Analytical calculations powered by DuckDB SQL"
)
