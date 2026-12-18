
from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = DATA_DIR / "automotive.duckdb"

con = duckdb.connect(str(DB_PATH))

# Import cleaned registration data
con.execute("""
    CREATE OR REPLACE TABLE registrations AS
    SELECT *
    FROM read_csv_auto(?)
""", [str(DATA_DIR / "car_registrations_clean.csv")])

# Import calculated Pandas KPIs
con.execute("""
    CREATE OR REPLACE TABLE market_kpis AS
    SELECT *
    FROM read_csv_auto(?)
""", [str(DATA_DIR / "market_kpis.csv")])

print("\n===== DATABASE TABLES =====")
print(con.execute("SHOW TABLES").df())

print("\n===== REGISTRATION RECORDS =====")
print(con.execute("""
    SELECT COUNT(*) AS total_records
    FROM registrations
""").df())

print("\n===== MARKET KPI RECORDS =====")
print(con.execute("""
    SELECT COUNT(*) AS total_records
    FROM market_kpis
""").df())

print("\n===== DATABASE SCHEMA =====")
print(con.execute("DESCRIBE registrations").df())

con.close()

print(f"\nDatabase successfully created: {DB_PATH}")
