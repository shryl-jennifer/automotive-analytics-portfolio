
from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = (
    BASE_DIR / "data" / "processed"
    / "automotive.duckdb"
)

SQL_PATH = BASE_DIR / "sql" / "market_analysis.sql"

con = duckdb.connect(str(DB_PATH))

# Create analytical SQL view
con.execute(SQL_PATH.read_text())


def run_query(title, query):
    print(f"\n===== {title} =====")
    result = con.execute(query).df()
    print(result.to_string(index=False))
    return result


# ==========================================
# Q1. EU AUTOMOTIVE MARKET PERFORMANCE
# ==========================================

run_query(
    "EU AUTOMOTIVE MARKET PERFORMANCE",
    """
    SELECT
        year,
        total_registrations,
        bev_registrations,
        ROUND(bev_market_share_pct, 2)
            AS bev_share_pct,
        ROUND(total_yoy_growth_pct, 2)
            AS market_growth_pct,
        ROUND(bev_yoy_growth_pct, 2)
            AS bev_growth_pct

    FROM sql_market_kpis

    WHERE country_code = 'EU27_2020'

    ORDER BY year
    """
)


# ==========================================
# Q2. LARGEST AUTOMOTIVE MARKETS
# ==========================================

run_query(
    "TOP 10 AUTOMOTIVE MARKETS - 2025",
    """
    SELECT
        RANK() OVER (
            ORDER BY total_registrations DESC
        ) AS market_rank,

        country,
        total_registrations,
        bev_registrations,
        ROUND(bev_market_share_pct, 2)
            AS bev_share_pct

    FROM sql_market_kpis

    WHERE year = 2025
        AND region_type != 'EU-27 Aggregate'
        AND total_registrations IS NOT NULL

    ORDER BY market_rank

    LIMIT 10
    """
)


# ==========================================
# Q3. EV ADOPTION LEADERS
# ==========================================

run_query(
    "EV ADOPTION LEADERS - 2025",
    """
    SELECT
        country,
        total_registrations,
        bev_registrations,
        ROUND(bev_market_share_pct, 2)
            AS bev_share_pct

    FROM sql_market_kpis

    WHERE year = 2025
        AND region_type != 'EU-27 Aggregate'
        AND bev_market_share_pct IS NOT NULL

    ORDER BY bev_market_share_pct DESC

    LIMIT 10
    """
)


# ==========================================
# Q4. FASTEST-GROWING EV MARKETS
# ==========================================

run_query(
    "FASTEST-GROWING BEV MARKETS",
    """
    SELECT
        country,
        previous_bev,
        bev_registrations,

        bev_registrations - previous_bev
            AS additional_bevs,

        ROUND(bev_yoy_growth_pct, 2)
            AS growth_pct,

        bev_data_flag,
        previous_bev_flag

    FROM sql_market_kpis

    WHERE year = 2025
        AND region_type != 'EU-27 Aggregate'
        AND previous_bev >= 1000
        AND bev_yoy_growth_pct IS NOT NULL

    ORDER BY bev_yoy_growth_pct DESC

    LIMIT 10
    """
)


# ==========================================
# Q5. MARKET RECOVERY SINCE 2019
# ==========================================

run_query(
    "MARKET RECOVERY SINCE 2019",
    """
    SELECT
        current.country,

        baseline.total_registrations
            AS registrations_2019,

        current.total_registrations
            AS registrations_2025,

        ROUND(
            100.0 * current.total_registrations
            / NULLIF(baseline.total_registrations, 0),
            2
        ) AS recovery_index

    FROM sql_market_kpis AS current

    JOIN sql_market_kpis AS baseline
        ON current.country_code =
            baseline.country_code

    WHERE current.year = 2025
        AND baseline.year = 2019
        AND baseline.total_registrations > 0
        AND current.total_registrations IS NOT NULL

    ORDER BY recovery_index DESC
    """
)


# ==========================================
# Q6. POTENTIAL EV GROWTH MARKETS
# ==========================================

run_query(
    "LARGE MARKETS WITH BELOW-EU BEV SHARE",
    """
    WITH eu_benchmark AS (

        SELECT bev_market_share_pct
            AS eu_bev_share

        FROM sql_market_kpis

        WHERE country_code = 'EU27_2020'
            AND year = 2025
    )

    SELECT
        m.country,
        m.total_registrations,
        m.bev_registrations,

        ROUND(m.bev_market_share_pct, 2)
            AS bev_share_pct,

        ROUND(e.eu_bev_share, 2)
            AS eu_benchmark_pct,

        ROUND(
            e.eu_bev_share
            - m.bev_market_share_pct,
            2
        ) AS adoption_gap_pp

    FROM sql_market_kpis m

    CROSS JOIN eu_benchmark e

    WHERE m.year = 2025
        AND m.region_type = 'EU Member State'
        AND m.total_registrations >= 250000
        AND m.bev_market_share_pct
            < e.eu_bev_share

    ORDER BY m.total_registrations DESC
    """
)


# ==========================================
# Q7. DATA QUALITY ANALYSIS
# ==========================================

run_query(
    "DATA QUALITY BY OBSERVATION STATUS",
    """
    SELECT
        data_flag_description,
        COUNT(*) AS observations,

        ROUND(
            COUNT(*) * 100.0
            / SUM(COUNT(*)) OVER (),
            2
        ) AS percentage

    FROM registrations

    GROUP BY data_flag_description

    ORDER BY observations DESC
    """
)


# ==========================================
# Q8. VALIDATE SQL AGAINST PANDAS
# ==========================================

validation = run_query(
    "SQL VS PANDAS KPI VALIDATION",
    """
    SELECT

        COUNT(*) AS compared_rows,

        COUNT(*) FILTER (
            WHERE s.country_code IS NULL
                OR p.country_code IS NULL
        ) AS unmatched_rows,

        COUNT(*) FILTER (
            WHERE s.total_registrations
                IS DISTINCT FROM
                p.total_registrations
        ) AS total_mismatches,

        COUNT(*) FILTER (
            WHERE s.bev_registrations
                IS DISTINCT FROM
                p.bev_registrations
        ) AS bev_mismatches,

        COUNT(*) FILTER (
            WHERE
                (s.bev_market_share_pct IS NULL)
                !=
                (p.bev_market_share_pct IS NULL)
            OR ABS(
                s.bev_market_share_pct
                - p.bev_market_share_pct
            ) > 0.00001
        ) AS share_mismatches,

        COUNT(*) FILTER (
            WHERE
                (s.total_yoy_growth_pct IS NULL)
                !=
                (p.total_yoy_growth_pct IS NULL)
            OR ABS(
                s.total_yoy_growth_pct
                - p.total_yoy_growth_pct
            ) > 0.00001
        ) AS total_growth_mismatches,

        COUNT(*) FILTER (
            WHERE
                (s.bev_yoy_growth_pct IS NULL)
                !=
                (p.bev_yoy_growth_pct IS NULL)
            OR ABS(
                s.bev_yoy_growth_pct
                - p.bev_yoy_growth_pct
            ) > 0.00001
        ) AS bev_growth_mismatches

    FROM sql_market_kpis s

    FULL OUTER JOIN market_kpis p

        ON s.country_code = p.country_code
        AND s.year = p.year
    """
)

mismatches = validation.drop(
    columns=["compared_rows"]
).sum().sum()

if mismatches == 0:
    print("\nPASS: SQL and Pandas KPIs match.")
else:
    print("\nWARNING: KPI discrepancies detected.")

con.close()

print("\nSQL analysis completed successfully!")
