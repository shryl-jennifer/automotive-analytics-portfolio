
import streamlit as st
import pandas as pd
import plotly.express as px

from utils.database import query_data

st.title("Methodology & Business Insights")

st.caption(
    "Data transparency, analytical methodology "
    "and strategic market findings"
)

# ==========================================
# LOAD DATA
# ==========================================

registrations = query_data("""
    SELECT *
    FROM registrations
""")

kpis = query_data("""
    SELECT *
    FROM sql_market_kpis
""")

# ==========================================
# PROJECT OVERVIEW
# ==========================================

st.header("1. Project Overview")

st.markdown("""
European Automotive Market Intelligence is an
independent data analytics project designed to
explore the evolution of the European passenger
car market and the transition towards electric mobility.

The project is inspired by professional experience
in the automotive industry and uses exclusively
publicly available Eurostat data.

### Business Objectives

- Understand historical automotive market performance.
- Evaluate battery-electric vehicle adoption.
- Compare European automotive markets.
- Identify markets for further commercial research.
- Assess data quality and analytical reliability.

No confidential company data is used in this project.
""")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Source Observations",
    f"{len(registrations):,}"
)

c2.metric(
    "Reporting Countries",
    registrations.loc[
        registrations["region_type"] != "EU-27 Aggregate",
        "country_code"
    ].nunique()
)

c3.metric(
    "Country-Year Records",
    f"{len(kpis):,}"
)

c4.metric(
    "Data Coverage",
    f"{registrations['year'].min()}–"
    f"{registrations['year'].max()}"
)

# ==========================================
# DATA SOURCE
# ==========================================

st.divider()

st.header("2. Data Source")

st.markdown("""
| Attribute | Description |
|---|---|
| Provider | Eurostat |
| Dataset | New passenger cars by type of motor energy |
| Dataset code | road_eqr_carpda |
| Frequency | Annual |
| Unit | Number of vehicles |
| Geographic coverage | EU and other reporting countries |
| Source format | SDMX CSV |
| Data type | Official statistical observations |

The analysis focuses on new passenger car
registrations rather than manufacturer sales,
revenue or profitability.
""")

st.link_button(
    "Explore Original Eurostat Dataset",
    "https://ec.europa.eu/eurostat/databrowser/"
    "view/road_eqr_carpda/default/table?lang=en"
)

# ==========================================
# DATA PIPELINE
# ==========================================

st.divider()

st.header("3. Data Engineering Pipeline")

st.graphviz_chart("""
digraph {
    rankdir=TB;

    node [
        shape=box,
        style="rounded,filled",
        fillcolor="#E0F2FE",
        color="#2563EB",
        fontcolor="#0F172A",
        fontname="Arial"
    ];

    edge [color="#64748B"];

    A [label="Eurostat\\nRaw SDMX CSV"];
    B [label="Exploratory Data Analysis\\nPython and Pandas"];
    C [label="Data Cleaning\\nSchema and Quality Checks"];
    D [label="Processed Registration Dataset"];
    E [label="Pandas KPI Calculations"];
    F [label="DuckDB Database"];
    G [label="Independent SQL KPI Calculations"];
    H [label="SQL vs Pandas Validation"];
    I [label="Streamlit Analytics Dashboard"];
    J [label="Business Insights and Benchmarking"];

    A -> B -> C -> D;
    D -> E;
    D -> F;
    F -> G;
    E -> H;
    G -> H;
    H -> I -> J;
}
""")

st.markdown("""
### Data Preparation

- Standardized column names and data types.
- Retained country and fuel category identifiers.
- Checked for duplicate observations.
- Preserved missing observations.
- Retained statistical quality flags.
- Distinguished individual countries from the
  EU-27 aggregate.
- Calculated annual market indicators.
- Independently validated SQL and Pandas results.
""")

# ==========================================
# TECHNOLOGY STACK
# ==========================================

st.divider()

st.header("4. Technology Stack")

st.markdown("""
| Technology | Purpose |
|---|---|
| Python | Data processing and application logic |
| Pandas | Data cleaning and analytical calculations |
| DuckDB | Analytical database |
| SQL | Aggregation, ranking, benchmarking and validation |
| Plotly | Interactive charts and geographical visualization |
| Streamlit | Interactive analytics application |
| Pycountry | Country code standardization |
| Git | Source code version control |
""")

# ==========================================
# KPI DEFINITIONS
# ==========================================

st.divider()

st.header("5. KPI Definitions")

with st.expander("Total Passenger Car Registrations"):

    st.write(
        "Official total registrations reported "
        "by Eurostat using fuel category TOTAL."
    )

with st.expander("Battery-Electric Vehicle Registrations"):

    st.write(
        "Registrations reported under the "
        "electricity motor energy category ELC."
    )

with st.expander("BEV Market Share", expanded=True):

    st.latex(
        r"\text{BEV Share} = "
        r"\frac{\text{BEV Registrations}}"
        r"{\text{Total Registrations}} \times 100"
    )

with st.expander("Year-over-Year Growth"):

    st.latex(
        r"\text{YoY Growth} = "
        r"\frac{V_t - V_{t-1}}{V_{t-1}}"
        r"\times 100"
    )

    st.write(
        "Calculated only when consecutive annual "
        "observations and a non-zero baseline exist."
    )

with st.expander("BEV Market Share Change"):

    st.latex(
        r"\Delta \text{Share}_{pp} = S_t - S_{t-1}"
    )

    st.write(
        "Expressed in percentage points, "
        "not relative percentage growth."
    )

with st.expander("Market Recovery Index"):

    st.latex(
        r"\text{Recovery Index} = "
        r"\frac{\text{Registrations}_t}"
        r"{\text{Registrations}_{2019}} \times 100"
    )

    st.write(
        "An index of 100 represents the "
        "2019 registration level."
    )

with st.expander("EV Market Opportunity Screening"):

    st.latex(
        r"\text{Adoption Gap}_{pp} = "
        r"S_{\text{EU}} - S_{\text{Country}}"
    )

    st.write(
        "Screens large EU automotive markets with "
        "BEV adoption below the EU benchmark. "
        "The default market-size threshold is "
        "250,000 annual registrations."
    )

# ==========================================
# SQL VALIDATION
# ==========================================

st.divider()

st.header("6. Analytical Validation")

validation = query_data("""
    SELECT
        COUNT(*) AS compared_rows,

        COUNT(*) FILTER (
            WHERE s.country_code IS NULL
            OR p.country_code IS NULL
        ) AS unmatched_rows,

        COUNT(*) FILTER (
            WHERE s.total_registrations
            IS DISTINCT FROM p.total_registrations
        ) AS total_mismatches,

        COUNT(*) FILTER (
            WHERE s.bev_registrations
            IS DISTINCT FROM p.bev_registrations
        ) AS bev_mismatches,

        COUNT(*) FILTER (
            WHERE
            (s.bev_market_share_pct IS NULL)
            != (p.bev_market_share_pct IS NULL)
            OR ABS(
                s.bev_market_share_pct
                - p.bev_market_share_pct
            ) > 0.00001
        ) AS share_mismatches,

        COUNT(*) FILTER (
            WHERE
            (s.total_yoy_growth_pct IS NULL)
            != (p.total_yoy_growth_pct IS NULL)
            OR ABS(
                s.total_yoy_growth_pct
                - p.total_yoy_growth_pct
            ) > 0.00001
        ) AS market_growth_mismatches,

        COUNT(*) FILTER (
            WHERE
            (s.bev_yoy_growth_pct IS NULL)
            != (p.bev_yoy_growth_pct IS NULL)
            OR ABS(
                s.bev_yoy_growth_pct
                - p.bev_yoy_growth_pct
            ) > 0.00001
        ) AS bev_growth_mismatches,

        COUNT(*) FILTER (
            WHERE
            (s.bev_share_change_pp IS NULL)
            != (p.bev_share_change_pp IS NULL)
            OR ABS(
                s.bev_share_change_pp
                - p.bev_share_change_pp
            ) > 0.00001
        ) AS share_change_mismatches

    FROM sql_market_kpis s

    FULL OUTER JOIN market_kpis p

        ON s.country_code = p.country_code
        AND s.year = p.year
""")

compared_rows = int(
    validation.iloc[0]["compared_rows"]
)

mismatches = int(
    validation.drop(
        columns=["compared_rows"]
    ).sum().sum()
)

c1, c2, c3 = st.columns(3)

c1.metric("Compared Records", compared_rows)

c2.metric("Validation Discrepancies", mismatches)

c3.metric(
    "Validation Status",
    "PASS" if mismatches == 0 else "REVIEW"
)

if mismatches == 0:

    st.success(
        "Independent SQL and Pandas KPI "
        "calculations are consistent."
    )

else:

    st.warning(
        "Discrepancies require further investigation."
    )

with st.expander("View Detailed Validation Results"):

    st.dataframe(
        validation,
        hide_index=True,
        use_container_width=True
    )

st.caption(
    "Validation establishes consistency between "
    "the two analytical implementations. "
    "It does not independently verify the accuracy "
    "of the original statistical observations."
)

# ==========================================
# DATA QUALITY
# ==========================================

st.divider()

st.header("7. Data Quality Assessment")

quality = query_data("""
    SELECT
        data_flag_description AS status,
        COUNT(*) AS observations
    FROM registrations
    GROUP BY data_flag_description
    ORDER BY observations DESC
""")

quality["percentage"] = (
    quality["observations"]
    / quality["observations"].sum()
    * 100
)

left, right = st.columns(2)

with left:

    fig = px.pie(
        quality,
        names="status",
        values="observations",
        hole=0.55,
        color="status",
        color_discrete_map={
            "No flag supplied": "#10B981",
            "value imputed by Eurostat or other receiving agencies":
                "#F59E0B",
            "break in time series": "#EF4444",
            "estimated": "#2563EB"
        }
    )

    fig.update_layout(
        height=400,
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.dataframe(
        quality.round(2),
        hide_index=True,
        use_container_width=True
    )

    st.markdown("""
    **Statistical flags**

    - **i:** Imputed observation
    - **e:** Estimated observation
    - **b:** Break in time series
    - **Empty:** No flag supplied
    """)

# ==========================================
# BUSINESS INSIGHTS
# ==========================================

st.divider()

st.header("8. Key Business Insights")

st.caption(
    "Findings based on the 2025 reporting period."
)

st.subheader("01 | Electric Mobility Growth")

st.markdown("""
EU battery-electric vehicle registrations increased
by **30.39% in 2025**, compared with **2.22%**
growth in overall passenger car registrations.

BEV market share increased from **13.52% in 2024**
to **17.25% in 2025**.

**Business implication:** Electric mobility is
accounting for an increasing proportion of
new passenger car registrations.
""")

st.subheader("02 | Incomplete Automotive Market Recovery")

st.markdown("""
The EU recorded approximately **11 million**
new passenger car registrations in 2025,
compared with **13.24 million in 2019**.

The recovery index stands at **83.10**,
indicating registration volumes remain
**16.90% below 2019 levels**.

**Business implication:** Market planning should
account for both changing vehicle technology
preferences and lower overall market volumes.
""")

st.subheader("03 | Germany's Electric Vehicle Rebound")

st.markdown("""
Germany recorded **545,142 BEV registrations**
in 2025, representing annual growth of
approximately **43.23%**.

Its BEV market share reached **19.08%**,
above the EU benchmark of **17.25%**.

**Business implication:** Germany remains an
important market for monitoring electric mobility
adoption and automotive demand.
""")

st.subheader("04 | Market Opportunity Screening")

st.markdown("""
Italy, Spain and Poland combine relatively large
automotive markets with BEV adoption below
the EU benchmark.

| Country | BEV Share | Adoption Gap |
|---|---:|---:|
| Italy | 6.12% | 11.13 pp |
| Spain | 8.71% | 8.54 pp |
| Poland | 7.21% | 10.04 pp |

**Business implication:** These markets warrant
further research into consumer preferences,
charging infrastructure, affordability and
regulatory conditions.

Poland's BEV observations include imputed values,
which should be considered when interpreting
its growth and market share.
""")

st.subheader("05 | Uneven Regional EV Adoption")

st.markdown("""
Norway achieved a BEV market share of **95.08%**,
while Denmark reached **67.75%** and the
Netherlands reached **40.24%**.

These figures demonstrate substantial differences
in electric mobility adoption across Europe.

**Business implication:** Market strategies should
consider country-specific conditions rather than
treating Europe as a homogeneous market.
""")

# ==========================================
# LIMITATIONS
# ==========================================

st.divider()

st.header("9. Limitations & Future Improvements")

st.markdown("""
### Current Limitations

- Registration figures are not equivalent to sales
  revenue or manufacturer profitability.
- Missing observations are not treated as zero.
- Statistical flags may affect comparability.
- Reporting coverage differs across countries and years.
- The EU-27 aggregate is used directly rather than
  reconstructed from individual countries.
- Fuel categories may overlap and are not
  indiscriminately summed.
- The analysis is descriptive and does not
  establish causal relationships.
- Market opportunity screening is not a forecast
  of future commercial demand.

### Potential Future Improvements

- Integrate charging infrastructure statistics.
- Analyze vehicle affordability and energy prices.
- Incorporate macroeconomic indicators.
- Investigate regulatory and incentive changes.
- Develop and evaluate demand forecasting models.
- Automate periodic Eurostat data updates.
""")

# ==========================================
# AUTHOR
# ==========================================

st.divider()

st.header("10. About This Project")

st.markdown("""
**European Automotive Market Intelligence**

Independent Data Analytics Portfolio Project

**Developed by:** Benjiamen Sakela Shryl Shalom Jennifer

M.Sc. Computer Science — University of Stuttgart

This project combines software engineering,
data engineering, SQL analytics, interactive
visualization and automotive market research.
""")

st.caption(
    "Independent portfolio project. "
    "Not affiliated with Eurostat or any "
    "automotive manufacturer."
)
