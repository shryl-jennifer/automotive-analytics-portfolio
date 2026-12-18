
from pathlib import Path
import pandas as pd

# ==========================================
# 1. FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_PATH = (
    BASE_DIR
    / "data"
    / "external"
    / "eurostat_car_registrations.csv"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "car_registrations_clean.csv"


# ==========================================
# 2. LOAD RAW DATA
# ==========================================

df = pd.read_csv(INPUT_PATH)

print("Original dataset shape:", df.shape)

# Validate frequency and unit
assert df["freq"].eq("A").all(), \
    "Unexpected time frequency"

assert df["unit"].eq("NR").all(), \
    "Unexpected unit of measure"


# ==========================================
# 3. SELECT RELEVANT COLUMNS
# ==========================================

column_mapping = {
    "geo": "country_code",
    "Geopolitical entity (reporting)": "country",
    "TIME_PERIOD": "year",
    "mot_nrg": "fuel_code",
    "Motor energy": "fuel_type",
    "OBS_VALUE": "registrations",
    "OBS_FLAG": "data_flag",
    "Observation status (Flag) V2 structure":
        "data_flag_description"
}

df = df[list(column_mapping.keys())].rename(
    columns=column_mapping
)


# ==========================================
# 4. CLEAN TEXT VALUES
# ==========================================

text_columns = [
    "country_code",
    "country",
    "fuel_code",
    "fuel_type"
]

for column in text_columns:
    df[column] = df[column].str.strip()

df["country_code"] = df["country_code"].str.upper()
df["fuel_code"] = df["fuel_code"].str.upper()


# ==========================================
# 5. STANDARDIZE DATA TYPES
# ==========================================

df["year"] = pd.to_numeric(
    df["year"],
    errors="raise"
).astype(int)

df["registrations"] = pd.to_numeric(
    df["registrations"],
    errors="raise"
).astype(int)


# ==========================================
# 6. HANDLE STATISTICAL FLAGS
# ==========================================

df["data_flag"] = (
    df["data_flag"]
    .fillna("")
    .str.strip()
)

df["data_flag_description"] = (
    df["data_flag_description"]
    .fillna("No flag supplied")
    .str.strip()
)

df["is_flagged"] = df["data_flag"] != ""


# ==========================================
# 7. CLASSIFY GEOGRAPHICAL ENTITIES
# ==========================================

EU_COUNTRIES = [
    "AT", "BE", "BG", "HR", "CY", "CZ",
    "DK", "EE", "FI", "FR", "DE", "EL",
    "HU", "IE", "IT", "LV", "LT", "LU",
    "MT", "NL", "PL", "PT", "RO", "SK",
    "SI", "ES", "SE"
]

OTHER_COUNTRIES = [
    "AL", "BA", "CH", "IS", "LI", "ME",
    "MK", "NO", "RS", "TR", "UK", "XK",
    "MD", "UA", "GB", "GE", "AM", "AZ",
    "BY", "RU"
]


def classify_region(code):
    if code == "EU27_2020":
        return "EU-27 Aggregate"

    if code in EU_COUNTRIES:
        return "EU Member State"

    if code in OTHER_COUNTRIES:
        return "Non-EU Country"

    return "Other Reporting Entity"


df["region_type"] = df["country_code"].apply(
    classify_region
)


# ==========================================
# 8. DATA VALIDATION
# ==========================================

key_columns = [
    "country_code",
    "year",
    "fuel_code"
]

assert not df[key_columns].isna().any().any(), \
    "Missing values in analytical keys"

assert not df["registrations"].isna().any(), \
    "Missing registration values"

assert (df["registrations"] >= 0).all(), \
    "Negative registration values detected"

assert df["year"].between(2013, 2025).all(), \
    "Unexpected year detected"

assert not df.duplicated(
    subset=key_columns
).any(), "Duplicate analytical keys detected"


# ==========================================
# 9. SORT DATA
# ==========================================

df = df.sort_values(
    by=["country_code", "year", "fuel_code"]
).reset_index(drop=True)


# ==========================================
# 10. SAVE CLEANED DATASET
# ==========================================

df.to_csv(OUTPUT_PATH, index=False)


# ==========================================
# 11. DATA QUALITY REPORT
# ==========================================

print("\n===== CLEANING SUMMARY =====")

print("Cleaned dataset shape:", df.shape)

print(
    "Year range:",
    df["year"].min(),
    "-",
    df["year"].max()
)

print(
    "Geographical entities:",
    df["country_code"].nunique()
)

print(
    "Fuel categories:",
    df["fuel_code"].nunique()
)

print(
    "Flagged observations:",
    df["is_flagged"].sum()
)

print("\n===== REGION TYPES =====")
print(df["region_type"].value_counts())

print("\n===== GEOGRAPHICAL ENTITIES =====")
print(
    df[
        ["country_code", "country", "region_type"]
    ]
    .drop_duplicates()
    .to_string(index=False)
)

print("\n===== FUEL CATEGORIES =====")
print(
    df[["fuel_code", "fuel_type"]]
    .drop_duplicates()
    .to_string(index=False)
)

print("\n===== DATA FLAGS =====")
print(df["data_flag_description"].value_counts())

print("\n===== OBSERVATIONS BY YEAR =====")
print(df.groupby("year").size())

print("\n===== CLEANED DATA PREVIEW =====")
print(df.head(10).to_string(index=False))

print(f"\nCleaned dataset saved to: {OUTPUT_PATH}")
