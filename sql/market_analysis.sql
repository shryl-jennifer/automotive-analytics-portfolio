
-- European Automotive Market Intelligence
-- Source: Eurostat (road_eqr_carpda)
-- Coverage: 2013-2025

CREATE OR REPLACE VIEW sql_market_kpis AS

WITH annual_market AS (

    SELECT
        country_code,
        country,
        region_type,
        year,

        MAX(
            CASE WHEN fuel_code = 'TOTAL'
            THEN registrations END
        ) AS total_registrations,

        MAX(
            CASE WHEN fuel_code = 'ELC'
            THEN registrations END
        ) AS bev_registrations,

        MAX(
            CASE WHEN fuel_code = 'TOTAL'
            THEN data_flag END
        ) AS total_data_flag,

        MAX(
            CASE WHEN fuel_code = 'ELC'
            THEN data_flag END
        ) AS bev_data_flag

    FROM registrations

    GROUP BY
        country_code,
        country,
        region_type,
        year
),

market_share AS (

    SELECT
        *,
        ROUND(
            100.0 * bev_registrations
            / NULLIF(total_registrations, 0),
            6
        ) AS bev_market_share_pct

    FROM annual_market
),

historical_comparison AS (

    SELECT
        *,

        LAG(year) OVER w AS previous_year,

        LAG(total_registrations)
            OVER w AS previous_total,

        LAG(bev_registrations)
            OVER w AS previous_bev,

        LAG(bev_market_share_pct)
            OVER w AS previous_share,

        LAG(total_data_flag)
            OVER w AS previous_total_flag,

        LAG(bev_data_flag)
            OVER w AS previous_bev_flag

    FROM market_share

    WINDOW w AS (
        PARTITION BY country_code
        ORDER BY year
    )
)

SELECT
    *,

    CASE
        WHEN year - previous_year = 1
        THEN 100.0 *
            (total_registrations - previous_total)
            / NULLIF(previous_total, 0)
    END AS total_yoy_growth_pct,

    CASE
        WHEN year - previous_year = 1
        THEN 100.0 *
            (bev_registrations - previous_bev)
            / NULLIF(previous_bev, 0)
    END AS bev_yoy_growth_pct,

    CASE
        WHEN year - previous_year = 1
        THEN bev_market_share_pct - previous_share
    END AS bev_share_change_pp

FROM historical_comparison;
