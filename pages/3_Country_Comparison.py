
import streamlit as st
import pandas as pd
import plotly.express as px
import pycountry

from utils.database import query_data


st.title("European Automotive Market Comparison")

st.caption(
    "Geographical market intelligence, country benchmarking "
    "and comparative performance analysis | Eurostat"
)

# ==========================================
# LOAD DATA
# ==========================================

df = query_data("""
    SELECT *
    FROM sql_market_kpis
    ORDER BY country, year
""")

countries = df[
    df["region_type"] != "EU-27 Aggregate"
].copy()

# ==========================================
# COUNTRY CODE MAPPING
# ==========================================

def get_iso3(code):

    special_codes = {
        "EL": "GRC",
        "UK": "GBR",
        "XK": "XKX"
    }

    if code in special_codes:
        return special_codes[code]

    country = pycountry.countries.get(
        alpha_2=code
    )

    return country.alpha_3 if country else None


countries["iso3"] = countries[
    "country_code"
].apply(get_iso3)

# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.header("Comparison Filters")

year = st.sidebar.selectbox(
    "Reporting Year",
    sorted(df["year"].unique(), reverse=True)
)

scope = st.sidebar.radio(
    "Geographical Scope",
    ["All Reporting Countries", "EU Member States"]
)

if scope == "EU Member States":

    countries = countries[
        countries["region_type"] == "EU Member State"
    ]

available_countries = sorted(
    countries["country"].unique()
)

default_countries = [
    "Germany",
    "France",
    "Italy",
    "Spain",
    "Netherlands"
]

default_countries = [
    country for country in default_countries
    if country in available_countries
]

selected_countries = st.sidebar.multiselect(
    "Countries to Compare",
    available_countries,
    default=default_countries
)

year_range = st.sidebar.slider(
    "Historical Year Range",
    min_value=int(df["year"].min()),
    max_value=int(df["year"].max()),
    value=(2013, 2025)
)

current = countries[
    countries["year"] == year
].copy()

# ==========================================
# EU BENCHMARK
# ==========================================

eu = df[
    (df["country_code"] == "EU27_2020")
    & (df["year"] == year)
]

eu_share = (
    eu.iloc[0]["bev_market_share_pct"]
    if not eu.empty
    else float("nan")
)

# ==========================================
# GEOGRAPHICAL VISUALIZATION
# ==========================================

st.subheader(f"European Market Landscape — {year}")

metric_options = {
    "BEV Market Share (%)": "bev_market_share_pct",
    "Total Registrations": "total_registrations",
    "BEV Registrations": "bev_registrations",
    "Automotive Annual Growth (%)": "total_yoy_growth_pct",
    "BEV Annual Growth (%)": "bev_yoy_growth_pct"
}

map_metric = st.selectbox(
    "Map Indicator",
    list(metric_options.keys())
)

metric_column = metric_options[map_metric]

map_data = current.dropna(
    subset=["iso3", metric_column]
)

is_growth = metric_column in [
    "total_yoy_growth_pct",
    "bev_yoy_growth_pct"
]

fig = px.choropleth(
    map_data,
    locations="iso3",
    locationmode="ISO-3",
    color=metric_column,
    hover_name="country",
    hover_data={
        "iso3": False,
        "total_registrations": ":,.0f",
        "bev_registrations": ":,.0f",
        "bev_market_share_pct": ":.2f"
    },
    scope="europe",
    color_continuous_scale=(
        "RdYlGn" if is_growth else "Teal"
    ),
    color_continuous_midpoint=(
        0 if is_growth else None
    ),
    labels={
        metric_column: map_metric,
        "total_registrations": "Total Registrations",
        "bev_registrations": "BEV Registrations",
        "bev_market_share_pct": "BEV Share (%)"
    }
)

fig.update_geos(
    showframe=False,
    showcoastlines=True,
    showcountries=True,
    projection_type="natural earth"
)

fig.update_layout(
    height=600,
    margin=dict(l=0, r=0, t=20, b=0)
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.caption(
    "Unshaded countries may have missing observations, "
    "be outside the selected scope, or lack map coverage. "
    "The map does not imply zero registrations."
)

# ==========================================
# REPORTING COVERAGE
# ==========================================

c1, c2, c3 = st.columns(3)

c1.metric(
    "Reporting Countries",
    current["country"].nunique()
)

c2.metric(
    "Countries with Available Indicator",
    current[metric_column].notna().sum()
)

c3.metric(
    "EU BEV Benchmark",
    "N/A" if pd.isna(eu_share)
    else f"{eu_share:.2f}%"
)

st.divider()

# ==========================================
# SELECTED COUNTRY COMPARISON
# ==========================================

if not selected_countries:

    st.info("Select at least one country to compare.")
    st.stop()

comparison = current[
    current["country"].isin(selected_countries)
].copy()

missing_countries = sorted(
    set(selected_countries)
    - set(comparison["country"])
)

if missing_countries:

    st.warning(
        "No observations for the selected year: "
        + ", ".join(missing_countries)
    )

st.subheader(f"Country Performance Comparison — {year}")

if not comparison.empty:

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            comparison.sort_values(
                "total_registrations",
                ascending=False
            ),
            x="country",
            y="total_registrations",
            color="country",
            title="Total Automotive Market Size",
            labels={
                "country": "",
                "total_registrations": "Registrations"
            }
        )

        fig.update_layout(
            height=420,
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        fig = px.bar(
            comparison.sort_values(
                "bev_market_share_pct",
                ascending=False
            ),
            x="country",
            y="bev_market_share_pct",
            color="country",
            title="BEV Market Penetration",
            labels={
                "country": "",
                "bev_market_share_pct": "BEV Share (%)"
            }
        )

        if pd.notna(eu_share):

            fig.add_hline(
                y=eu_share,
                line_dash="dash",
                annotation_text=f"EU: {eu_share:.2f}%"
            )

        fig.update_layout(
            height=420,
            showlegend=False,
            yaxis_ticksuffix="%"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# ==========================================
# HISTORICAL COUNTRY COMPARISON
# ==========================================

st.divider()

st.subheader("Historical Country Benchmarking")

historical = countries[
    countries["country"].isin(selected_countries)
    & countries["year"].between(*year_range)
].copy()

historical_metric = st.selectbox(
    "Historical Comparison Indicator",
    list(metric_options.keys()),
    index=0
)

historical_column = metric_options[
    historical_metric
]

include_eu = st.checkbox(
    "Include EU-27 benchmark",
    value=True
)

if include_eu:

    eu_history = df[
        (df["country_code"] == "EU27_2020")
        & df["year"].between(*year_range)
    ].copy()

    eu_history["country"] = "EU-27"

    historical = pd.concat(
        [historical, eu_history],
        ignore_index=True
    )

historical = historical.sort_values(
    ["country", "year"]
)

fig = px.line(
    historical,
    x="year",
    y=historical_column,
    color="country",
    markers=True,
    labels={
        "year": "Year",
        historical_column: historical_metric,
        "country": "Market"
    }
)

fig.update_traces(connectgaps=False)

for trace in fig.data:

    if trace.name == "EU-27":
        trace.line.dash = "dash"
        trace.line.width = 3

fig.update_layout(height=500)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.caption(
    "The EU-27 aggregate represents the combined EU market, "
    "not an arithmetic average of national market shares. "
    "Absolute registration volumes are not directly "
    "comparable with individual countries."
)

# ==========================================
# MARKET RECOVERY INDEX
# ==========================================

st.divider()

st.subheader("Market Recovery Against 2019")

baseline = countries[
    countries["year"] == 2019
][
    ["country_code", "total_registrations"]
].rename(
    columns={
        "total_registrations": "registrations_2019"
    }
)

recovery = comparison.merge(
    baseline,
    on="country_code",
    how="left"
)

recovery = recovery[
    recovery["registrations_2019"] > 0
].copy()

recovery["recovery_index"] = (
    recovery["total_registrations"]
    / recovery["registrations_2019"]
    * 100
)

recovery = recovery.dropna(
    subset=["recovery_index"]
)

recovery["recovery_status"] = recovery[
    "recovery_index"
].apply(
    lambda value:
    "Above 2019 level"
    if value >= 100
    else "Below 2019 level"
)

fig = px.bar(
    recovery.sort_values("recovery_index"),
    x="recovery_index",
    y="country",
    orientation="h",
    color="recovery_status",
    color_discrete_map={
        "Above 2019 level": "#10B981",
        "Below 2019 level": "#F59E0B"
    },
    labels={
        "recovery_index": "Recovery Index",
        "country": "",
        "recovery_status": "Market Status"
    }
)

fig.add_vline(
    x=100,
    line_dash="dash",
    annotation_text="2019 = 100"
)

fig.update_layout(height=400)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.caption(
    "An index above 100 indicates registration volumes "
    "above the 2019 baseline."
)

# ==========================================
# COMPARATIVE KPI TABLE
# ==========================================

st.divider()

st.subheader("Detailed Country Scorecard")

comparison["eu_share_gap_pp"] = (
    comparison["bev_market_share_pct"]
    - eu_share
)

scorecard = comparison[
    [
        "country",
        "total_registrations",
        "total_yoy_growth_pct",
        "bev_registrations",
        "bev_market_share_pct",
        "bev_yoy_growth_pct",
        "eu_share_gap_pp"
    ]
].copy()

scorecard = scorecard.merge(
    recovery[["country", "recovery_index"]],
    on="country",
    how="left"
)

scorecard = scorecard.sort_values(
    "total_registrations",
    ascending=False
)

scorecard = scorecard.rename(
    columns={
        "country": "Country",
        "total_registrations": "Total Registrations",
        "total_yoy_growth_pct": "Market Growth (%)",
        "bev_registrations": "BEV Registrations",
        "bev_market_share_pct": "BEV Share (%)",
        "bev_yoy_growth_pct": "BEV Growth (%)",
        "eu_share_gap_pp": "EU Share Gap (pp)",
        "recovery_index": "Recovery Index"
    }
)

st.dataframe(
    scorecard.round(2),
    hide_index=True,
    use_container_width=True
)

st.download_button(
    "Download Country Comparison",
    scorecard.to_csv(index=False),
    file_name=f"country_comparison_{year}.csv",
    mime="text/csv"
)

# ==========================================
# DATA QUALITY
# ==========================================

st.divider()

with st.expander("Data Quality and Statistical Flags"):

    st.dataframe(
        comparison[
            [
                "country",
                "total_data_flag",
                "bev_data_flag",
                "previous_total_flag",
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

    Growth comparisons involving breaks in time series
    should be interpreted with caution.
    """)

st.caption(
    "Source: Eurostat | road_eqr_carpda | "
    "DuckDB SQL | Plotly"
)
