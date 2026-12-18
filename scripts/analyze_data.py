
from pathlib import Path
import pandas as pd
import numpy as np

# ==========================================
# 1. LOAD CLEANED DATA
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "car_registrations_clean.csv"
)

df = pd.read_csv(DATA_PATH)

OUTPUT_DIR = BASE_DIR / "data" / "processed"


# ==========================================
# 2. CREATE COUNTRY-YEAR ANALYTICAL TABLE
# ==========================================

# Convert fuel categories into separate columns
market_data = df.pivot(
    index=[
        "country_code",
        "country",
        "region_type",
        "year"
    ],
    columns="fuel_code",
    values="registrations"
).reset_index()

market_data.columns.name = None

market_data = market_data.rename(
    columns={
        "TOTAL": "total_registrations",
        "ELC": "bev_registrations"
    }
)

# Calculate battery-electric market share
market_data["bev_market_share_pct"] = (
    market_data["bev_registrations"]
    / market_data["total_registrations"]
        .replace(0, np.nan)
    * 100
)

market_data = market_data.sort_values(
    ["country_code", "year"]
).reset_index(drop=True)


# ==========================================
# 3. YEAR-OVER-YEAR GROWTH
# ==========================================

groups = market_data.groupby("country_code")

previous_year = groups["year"].shift(1)

previous_total = groups[
    "total_registrations"
].shift(1)

previous_bev = groups[
    "bev_registrations"
].shift(1)

previous_share = groups[
    "bev_market_share_pct"
].shift(1)

# Only compare consecutive years
consecutive = (
    market_data["year"] - previous_year == 1
)

market_data["total_yoy_growth_pct"] = (
    (
        market_data["total_registrations"]
        - previous_total
    )
    / previous_total.replace(0, np.nan)
    * 100
).where(consecutive)

market_data["bev_yoy_growth_pct"] = (
    (
        market_data["bev_registrations"]
        - previous_bev
    )
    / previous_bev.replace(0, np.nan)
    * 100
).where(consecutive)

market_data["bev_share_change_pp"] = (
    market_data["bev_market_share_pct"]
    - previous_share
).where(consecutive)


# ==========================================
# 4. PRESERVE RELEVANT DATA FLAGS
# ==========================================

flags = df[
    df["fuel_code"].isin(["TOTAL", "ELC"])
].pivot(
    index=["country_code", "year"],
    columns="fuel_code",
    values="data_flag"
).reset_index()

flags = flags.rename(
    columns={
        "TOTAL": "total_data_flag",
        "ELC": "bev_data_flag"
    }
)

flags.columns.name = None

market_data = market_data.merge(
    flags,
    on=["country_code", "year"],
    how="left",
    validate="one_to_one"
)


# ==========================================
# 5. EUROPEAN UNION MARKET ANALYSIS
# ==========================================

eu = market_data[
    market_data["country_code"] == "EU27_2020"
].copy()

print("\n===== EU AUTOMOTIVE MARKET =====")

print(
    eu[
        [
            "year",
            "total_registrations",
            "bev_registrations",
            "bev_market_share_pct",
            "total_yoy_growth_pct",
            "bev_yoy_growth_pct"
        ]
    ].round(2).to_string(index=False)
)


# ==========================================
# 6. PRE-PANDEMIC MARKET RECOVERY
# ==========================================

print("\n===== MARKET RECOVERY =====")

baseline = eu.loc[
    eu["year"] == 2019,
    "total_registrations"
]

current = eu.loc[
    eu["year"] == 2025,
    "total_registrations"
]

if (
    not baseline.empty
    and not current.empty
    and pd.notna(baseline.iloc[0])
    and pd.notna(current.iloc[0])
    and baseline.iloc[0] > 0
):
    recovery = (
        current.iloc[0]
        / baseline.iloc[0]
        * 100
    )

    print(f"2019 registrations: {baseline.iloc[0]:,.0f}")
    print(f"2025 registrations: {current.iloc[0]:,.0f}")
    print(f"Recovery index: {recovery:.2f}%")
    print(f"Change vs 2019: {recovery - 100:.2f}%")


# ==========================================
# 7. COUNTRY RANKINGS
# ==========================================

latest_year = 2025

countries = market_data[
    (
        market_data["region_type"]
        != "EU-27 Aggregate"
    )
    & (market_data["year"] == latest_year)
].copy()

print("\n===== TOP 10 AUTOMOTIVE MARKETS =====")

print(
    countries.nlargest(
        10,
        "total_registrations"
    )[
        ["country", "total_registrations"]
    ].to_string(index=False)
)

print("\n===== TOP 10 BEV MARKETS BY VOLUME =====")

print(
    countries.nlargest(
        10,
        "bev_registrations"
    )[
        ["country", "bev_registrations"]
    ].to_string(index=False)
)

print("\n===== TOP 10 BEV ADOPTION MARKETS =====")

print(
    countries.nlargest(
        10,
        "bev_market_share_pct"
    )[
        [
            "country",
            "total_registrations",
            "bev_registrations",
            "bev_market_share_pct"
        ]
    ].round(2).to_string(index=False)
)


# ==========================================
# 8. FASTEST-GROWING BEV MARKETS
# ==========================================

# Exclude tiny previous-year markets to
# reduce misleading percentage growth rates

previous_bev_lookup = market_data.loc[
    market_data["year"] == latest_year - 1,
    ["country_code", "bev_registrations"]
].rename(
    columns={
        "bev_registrations": "previous_bev"
    }
)

growth_markets = countries.merge(
    previous_bev_lookup,
    on="country_code",
    how="left"
)

growth_markets = growth_markets[
    growth_markets["previous_bev"] >= 1000
]

print("\n===== FASTEST-GROWING BEV MARKETS =====")

print(
    growth_markets.nlargest(
        10,
        "bev_yoy_growth_pct"
    )[
        [
            "country",
            "previous_bev",
            "bev_registrations",
            "bev_yoy_growth_pct"
        ]
    ].round(2).to_string(index=False)
)


# ==========================================
# 9. GERMANY MARKET ANALYSIS
# ==========================================

germany = market_data[
    market_data["country_code"] == "DE"
]

print("\n===== GERMANY MARKET PERFORMANCE =====")

print(
    germany[
        [
            "year",
            "total_registrations",
            "bev_registrations",
            "bev_market_share_pct",
            "total_yoy_growth_pct",
            "bev_yoy_growth_pct"
        ]
    ].round(2).to_string(index=False)
)


# ==========================================
# 10. DATA COVERAGE AND QUALITY
# ==========================================

print("\n===== DATA AVAILABILITY =====")

coverage = market_data.groupby("year").agg(
    reporting_entities=("country_code", "nunique"),
    total_available=("total_registrations", "count"),
    bev_available=("bev_registrations", "count")
)

print(coverage)

print("\n===== INVALID BEV MARKET SHARES =====")

invalid = market_data[
    ~market_data["bev_market_share_pct"].between(0, 100)
    & market_data["bev_market_share_pct"].notna()
]

print(invalid[
    [
        "country",
        "year",
        "total_registrations",
        "bev_registrations",
        "bev_market_share_pct"
    ]
].to_string(index=False))

print("\n===== 2025 DATA FLAGS =====")

print(
    df[
        (df["year"] == 2025)
        & df["fuel_code"].isin(["TOTAL", "ELC"])
    ]["data_flag_description"].value_counts()
)


# ==========================================
# 11. SAVE ANALYTICAL DATASET
# ==========================================

output_path = OUTPUT_DIR / "market_kpis.csv"

market_data.to_csv(
    output_path,
    index=False
)

print(f"\nAnalytical dataset saved to: {output_path}")

print("\nAnalysis completed successfully!")
