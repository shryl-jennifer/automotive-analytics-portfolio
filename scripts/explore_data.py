
from pathlib import Path
import pandas as pd

# Dataset path
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR
    / "data"
    / "external"
    / "eurostat_car_registrations.csv"
)

# Load dataset
df = pd.read_csv(DATA_PATH)

# 1. Dataset dimensions
print("\n===== DATASET SHAPE =====")
print(f"Rows: {df.shape[0]}")
print(f"Columns: {df.shape[1]}")

# 2. Column names
print("\n===== COLUMN NAMES =====")
print(df.columns.tolist())

# 3. Preview records
print("\n===== FIRST 5 ROWS =====")
print(df.head().to_string())

# 4. Data types
print("\n===== DATA TYPES =====")
print(df.dtypes)

# 5. Missing values
print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

# 6. Duplicate records
print("\n===== DUPLICATES =====")
print(df.duplicated().sum())

# 7. Unique values
print("\n===== UNIQUE VALUES =====")

for column in df.columns:
    print(f"\nColumn: {column}")
    print(f"Unique count: {df[column].nunique()}")
    print(df[column].unique()[:15])
