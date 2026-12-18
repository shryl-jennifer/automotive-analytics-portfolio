
# European Automotive Market Intelligence

An interactive data analytics platform exploring European
passenger car registration trends, battery-electric vehicle
adoption, market recovery and cross-country performance.

## Project Overview

This independent portfolio project is inspired by professional
experience in the automotive industry and uses publicly
available Eurostat data to generate actionable market insights.

The application combines data engineering, SQL analytics,
statistical quality assessment and interactive business
intelligence dashboards.

No confidential company data is used.

## Business Objectives

- Analyze historical automotive market performance.
- Evaluate battery-electric vehicle adoption.
- Compare European automotive markets.
- Identify markets for further commercial research.
- Assess statistical data quality and analytical reliability.

## Dataset

| Attribute | Description |
|---|---|
| Source | Eurostat |
| Dataset | New passenger cars by type of motor energy |
| Dataset Code | road_eqr_carpda |
| Period | 2013–2025 |
| Source Observations | 6,735 |
| Reporting Countries | 42 |
| Country-Year Records | 558 |
| Frequency | Annual |

[Original Eurostat Dataset](https://ec.europa.eu/eurostat/databrowser/view/road_eqr_carpda/default/table?lang=en)

## Technology Stack

- Python
- Pandas
- DuckDB
- SQL
- Plotly
- Streamlit
- Pycountry
- Graphviz

## Data Architecture

```mermaid
flowchart TD
    A[Eurostat Raw CSV] --> B[Exploratory Data Analysis]
    B --> C[Data Cleaning and Preprocessing]
    C --> D[Processed Dataset]
    D --> E[Pandas KPI Calculations]
    D --> F[DuckDB Database]
    F --> G[SQL Analytics]
    E --> H[Independent KPI Validation]
    G --> H
    H --> I[Streamlit Dashboard]
    I --> J[Business Insights]
```

## Dashboard Features

### Executive Overview

- Executive KPI cards
- Dynamic market insights
- Historical registration trends
- Automotive and BEV growth comparisons
- European market rankings

### Market Performance

- Annual registration trends
- Year-over-year growth
- Market recovery against 2019
- Country rankings
- Statistical quality indicators

### EV Adoption

- BEV registration volumes
- Electric vehicle market penetration
- EV adoption and growth rankings
- Market opportunity screening
- Adjustable analytical thresholds

### Country Comparison

- Interactive European choropleth map
- Multi-country benchmarking
- Historical performance comparisons
- EU-27 benchmark
- Comparative country scorecards

### Methodology & Insights

- Data engineering pipeline
- KPI definitions
- SQL and Pandas validation
- Statistical quality assessment
- Business findings and limitations

## Key Findings

### Electric Mobility Growth

EU battery-electric vehicle registrations increased
by 30.39% in 2025, compared with 2.22% growth in
overall passenger car registrations.

### Market Recovery

EU passenger car registrations reached approximately
11 million in 2025, remaining 16.90% below 2019 levels.

### Germany's BEV Market

Germany recorded 545,142 battery-electric vehicle
registrations in 2025, representing approximately
43.23% annual growth.

### Market Opportunity Screening

Italy, Spain and Poland were identified as large
EU automotive markets with BEV adoption below
the EU benchmark.

These markets warrant further research rather than
being interpreted as confirmed commercial opportunities.

## Analytical Validation

Independent SQL and Pandas calculations were compared
across 558 country-year records.

The initial validation identified zero discrepancies
in registration volumes, BEV market share and annual
growth calculations.

SQL techniques include:

- Common Table Expressions
- Conditional aggregation
- Window functions
- LAG and RANK
- Joins
- NULL-safe comparisons
- Data quality analysis

## Project Structure

```text
automotive-analytics-portfolio/
├── .streamlit/
│   └── config.toml
├── data/
│   ├── external/
│   └── processed/
├── pages/
│   ├── 0_Executive_Overview.py
│   ├── 1_Market_Performance.py
│   ├── 2_EV_Adoption.py
│   ├── 3_Country_Comparison.py
│   └── 4_Methodology_and_Insights.py
├── scripts/
│   ├── explore_data.py
│   ├── preprocess_data.py
│   ├── analyze_data.py
│   ├── build_database.py
│   └── sql_analysis.py
├── sql/
│   └── market_analysis.sql
├── utils/
│   ├── data_loader.py
│   ├── database.py
│   └── styles.py
├── app.py
├── requirements.txt
└── README.md
```

## Local Installation

Create a Python environment:

```bash
conda create -n automotive-analytics python=3.12
conda activate automotive-analytics
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Place the original Eurostat CSV in:

```text
data/external/eurostat_car_registrations.csv
```

Prepare the datasets and database:

```bash
python scripts/preprocess_data.py
python scripts/analyze_data.py
python scripts/build_database.py
python scripts/sql_analysis.py
```

Launch the dashboard:

```bash
python -m streamlit run app.py
```

## Limitations

- Registrations are not equivalent to sales revenue.
- Reporting coverage varies across countries and years.
- Missing observations are not interpreted as zero.
- Statistical flags may affect comparability.
- Fuel categories may overlap.
- Descriptive analysis does not establish causality.
- Market opportunity screening is not a demand forecast.

## Future Improvements

- Automated Eurostat data ingestion
- Charging infrastructure analysis
- Macroeconomic indicator integration
- Vehicle affordability analysis
- Demand forecasting

## Author

Benjiamen Sakela Shryl Shalom Jennifer

M.Sc. Computer Science
University of Stuttgart

Independent Data Analytics Portfolio Project
