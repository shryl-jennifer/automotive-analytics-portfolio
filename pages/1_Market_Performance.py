
import streamlit as st
import pandas as pd
import plotly.express as px

from utils.database import query_data


st.title("Automotive Market Performance")

st.caption(
    "Historical market trends, annual growth "
    "and recovery analysis | Eurostat"
)

df = query_data("""
    SELECT *
    FROM sql_market_kpis
    ORDER BY country, year
""")

# Sidebar filters

st.sidebar.header("Market Filters")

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

year_range = st.sidebar.slider(
    "Year Range",
    min_value=2013,
    max_value=2025,
    value=(2013, 2025)
)

filtered = df[
    (df["country"] == market)
    & df["year"].between(*year_range)
].copy()

filtered = filtered.sort_values("year")

valid = filtered.dropna(
    subset=["total_registrations"]
)

if valid.empty:
    st.warning("No registrations available.")
    st.stop()

latest = valid.iloc[-1]


def fmt_pct(value):
    if pd.isna(value):
        return "N/A"
    return f"{value:.2f}%"


# KPI calculations

baseline = df.loc[
    (df["country"] == market)
    & (df["year"] == 2019),
    "total_registrations"
]

recovery = None

if (
    not baseline.empty
    and pd.notna(baseline.iloc[0])
    and baseline.iloc[0] > 0
):
    recovery = (
        latest["total_registrations"]
        / baseline.iloc[0] * 100
    )

peak = valid.loc[
    valid["total_registrations"].idxmax()
]

st.subheader(
    f"{market} — {int(latest['year'])}"
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Registrations",
    f"{latest['total_registrations']:,.0f}"
)

c2.metric(
    "Annual Growth",
    fmt_pct(latest["total_yoy_growth_pct"])
)

c3.metric(
    "2019 Recovery Index",
    fmt_pct(recovery)
)

c4.metric(
    "Peak Year in Selection",
    str(int(peak["year"]))
)

st.divider()

# Historical market performance

st.subheader("Historical Registration Trends")

fig = px.line(
    filtered,
    x="year",
    y="total_registrations",
    markers=True,
    labels={
        "year": "Year",
        "total_registrations": "Registrations"
    },
    color_discrete_sequence=["#2563EB"]
)

fig.update_traces(connectgaps=False)

if not baseline.empty and pd.notna(baseline.iloc[0]):
    fig.add_hline(
        y=baseline.iloc[0],
        line_dash="dash",
        annotation_text="2019 baseline"
    )

fig.update_layout(height=420)

st.plotly_chart(
    fig,
    use_container_width=True
)

# Annual growth

st.subheader("Year-over-Year Market Growth")

growth = filtered.dropna(
    subset=["total_yoy_growth_pct"]
).copy()

growth["direction"] = growth[
    "total_yoy_growth_pct"
].apply(
    lambda x: "Growth" if x >= 0 else "Decline"
)

fig = px.bar(
    growth,
    x="year",
    y="total_yoy_growth_pct",
    color="direction",
    color_discrete_map={
        "Growth": "#10B981",
        "Decline": "#EF4444"
    },
    labels={
        "year": "Year",
        "total_yoy_growth_pct": "Annual Growth (%)"
    }
)

fig.update_layout(
    height=380,
    yaxis_ticksuffix="%",
    showlegend=False
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# Country rankings

st.divider()

st.subheader("European Market Rankings")

ranking_year = st.selectbox(
    "Ranking Year",
    sorted(df["year"].unique(), reverse=True)
)

ranking = df[
    (df["year"] == ranking_year)
    & (df["region_type"] != "EU-27 Aggregate")
].dropna(
    subset=["total_registrations"]
)

ranking = ranking.nlargest(
    15,
    "total_registrations"
).sort_values(
    "total_registrations"
)

fig = px.bar(
    ranking,
    x="total_registrations",
    y="country",
    orientation="h",
    labels={
        "country": "",
        "total_registrations": "Registrations"
    },
    color_discrete_sequence=["#2563EB"]
)

fig.update_layout(height=550)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.caption(
    "Rankings include only countries with "
    "available registration data."
)

# Data quality

st.divider()

st.subheader("Data Quality")

flagged = filtered[
    filtered["total_data_flag"].notna()
    | filtered["previous_total_flag"].notna()
]

if not flagged.empty:

    st.warning(
        "Some observations or annual comparisons "
        "contain statistical quality flags."
    )

    st.dataframe(
        flagged[
            [
                "year",
                "total_registrations",
                "total_data_flag",
                "previous_total_flag"
            ]
        ],
        hide_index=True,
        use_container_width=True
    )

else:
    st.caption(
        "No statistical flags supplied "
        "for the displayed total registrations "
        "or their preceding observations."
    )

# Downloadable data

with st.expander("View underlying data"):

    st.dataframe(
        filtered[
            [
                "year",
                "total_registrations",
                "total_yoy_growth_pct",
                "total_data_flag"
            ]
        ],
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        "Download Market Data",
        filtered.to_csv(index=False),
        file_name="market_performance.csv",
        mime="text/csv"
    )

st.caption(
    "Source: Eurostat | road_eqr_carpda | "
    "Calculated using DuckDB SQL"
)
