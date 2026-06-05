-- ============================================================
-- 03_analysis.sql
-- Core Analysis Queries — Bengaluru Urban Mobility Platform
-- ============================================================

-- ─────────────────────────────────────────────
-- QUERY 1: Corridor-level congestion trend YoY
-- ─────────────────────────────────────────────
SELECT
    corridor_name,
    year,
    ROUND(AVG(congestion_index), 3)         AS avg_congestion,
    ROUND(AVG(vehicle_count), 0)            AS avg_vehicles,
    metro_phase,
    -- YoY change using LAG window function
    ROUND(AVG(congestion_index) - LAG(AVG(congestion_index))
        OVER (PARTITION BY corridor_name ORDER BY year), 3) AS yoy_change
FROM traffic_volume
GROUP BY corridor_name, year, metro_phase
ORDER BY corridor_name, year;


-- ─────────────────────────────────────────────
-- QUERY 2: Before vs After Metro Phase 2
-- The core comparison — headline finding
-- ─────────────────────────────────────────────
WITH pre AS (
    SELECT
        corridor_name,
        zone,
        metro_line,
        AVG(congestion_index) AS pre_congestion,
        AVG(vehicle_count)    AS pre_vehicles,
        COUNT(*)              AS pre_records
    FROM traffic_volume
    WHERE metro_phase = 'Pre-Phase2'
    GROUP BY corridor_name, zone, metro_line
),
post AS (
    SELECT
        corridor_name,
        AVG(congestion_index) AS post_congestion,
        AVG(vehicle_count)    AS post_vehicles,
        COUNT(*)              AS post_records
    FROM traffic_volume
    WHERE metro_phase = 'Post-Phase2'
    GROUP BY corridor_name
)
SELECT
    p.corridor_name,
    p.zone,
    p.metro_line,
    ROUND(p.pre_congestion, 2)                          AS pre_congestion,
    ROUND(po.post_congestion, 2)                        AS post_congestion,
    ROUND(po.post_congestion - p.pre_congestion, 3)     AS congestion_delta,
    ROUND((po.post_congestion - p.pre_congestion)
          / p.pre_congestion * 100, 2)                  AS change_pct,
    CASE
        WHEN (po.post_congestion - p.pre_congestion) / p.pre_congestion * 100 < -15
             THEN 'Significant Improvement ✅'
        WHEN (po.post_congestion - p.pre_congestion) / p.pre_congestion * 100 < -5
             THEN 'Moderate Improvement 🟡'
        WHEN (po.post_congestion - p.pre_congestion) / p.pre_congestion * 100 < 5
             THEN 'Minimal Impact 🔴'
        ELSE 'Worsened ❌'
    END                                                 AS verdict
FROM pre p
LEFT JOIN post po ON p.corridor_name = po.corridor_name
ORDER BY change_pct ASC;


-- ─────────────────────────────────────────────
-- QUERY 3: Peak Hour Analysis
-- Which corridors are worst during rush hour?
-- ─────────────────────────────────────────────
SELECT
    corridor_name,
    hour_band,
    year,
    ROUND(AVG(congestion_index), 2) AS avg_congestion,
    ROUND(AVG(vehicle_count), 0)    AS avg_vehicles,
    -- Rank corridors within each hour band
    RANK() OVER (
        PARTITION BY hour_band, year
        ORDER BY AVG(congestion_index) DESC
    )                               AS congestion_rank
FROM traffic_volume
WHERE year = 2024
GROUP BY corridor_name, hour_band, year
ORDER BY hour_band, congestion_rank;


-- ─────────────────────────────────────────────
-- QUERY 4: Metro Ridership Growth
-- How fast is metro adoption growing?
-- ─────────────────────────────────────────────
SELECT
    line,
    phase,
    year,
    SUM(daily_avg_ridership)        AS total_daily_ridership,
    -- YoY growth
    ROUND(
        (SUM(daily_avg_ridership) - LAG(SUM(daily_avg_ridership))
            OVER (PARTITION BY line ORDER BY year)) /
        LAG(SUM(daily_avg_ridership))
            OVER (PARTITION BY line ORDER BY year) * 100,
    2)                              AS yoy_growth_pct
FROM metro_ridership
GROUP BY line, phase, year
ORDER BY line, year;


-- ─────────────────────────────────────────────
-- QUERY 5: Top 5 Most Improved Corridors
-- Post Metro Phase 2
-- ─────────────────────────────────────────────
WITH corridor_change AS (
    SELECT
        corridor_name,
        zone,
        metro_line,
        AVG(CASE WHEN metro_phase = 'Pre-Phase2'  THEN congestion_index END) AS pre_avg,
        AVG(CASE WHEN metro_phase = 'Post-Phase2' THEN congestion_index END) AS post_avg
    FROM traffic_volume
    GROUP BY corridor_name, zone, metro_line
    HAVING AVG(CASE WHEN metro_phase = 'Pre-Phase2'  THEN congestion_index END) IS NOT NULL
       AND AVG(CASE WHEN metro_phase = 'Post-Phase2' THEN congestion_index END) IS NOT NULL
)
SELECT
    corridor_name,
    zone,
    metro_line,
    ROUND(pre_avg, 2)               AS pre_phase2_congestion,
    ROUND(post_avg, 2)              AS post_phase2_congestion,
    ROUND((post_avg - pre_avg) / pre_avg * 100, 2) AS improvement_pct
FROM corridor_change
ORDER BY improvement_pct ASC
LIMIT 5;


-- ─────────────────────────────────────────────
-- QUERY 6: Monsoon vs Non-Monsoon Congestion
-- ─────────────────────────────────────────────
SELECT
    corridor_name,
    CASE WHEN month IN (6,7,8,9) THEN 'Monsoon' ELSE 'Non-Monsoon' END AS season,
    ROUND(AVG(congestion_index), 2) AS avg_congestion,
    ROUND(AVG(vehicle_count), 0)    AS avg_vehicles
FROM traffic_volume
WHERE year >= 2022
GROUP BY corridor_name,
         CASE WHEN month IN (6,7,8,9) THEN 'Monsoon' ELSE 'Non-Monsoon' END
ORDER BY corridor_name, season;


-- ─────────────────────────────────────────────
-- QUERY 7: Metro ROI — Ridership vs Road Relief
-- Did ridership growth translate to road relief?
-- ─────────────────────────────────────────────
WITH metro_growth AS (
    SELECT
        year,
        SUM(daily_avg_ridership) AS total_ridership
    FROM metro_ridership
    GROUP BY year
),
road_congestion AS (
    SELECT
        year,
        AVG(congestion_index) AS avg_congestion
    FROM traffic_volume
    WHERE metro_nearby = TRUE
    GROUP BY year
)
SELECT
    m.year,
    m.total_ridership,
    ROUND(r.avg_congestion, 3) AS avg_congestion_metro_corridors,
    -- Correlation: as ridership grows, does congestion drop?
    ROUND(m.total_ridership / 1000.0, 1) AS ridership_thousands,
    ROUND(r.avg_congestion - LAG(r.avg_congestion)
        OVER (ORDER BY m.year), 3)       AS congestion_yoy_change
FROM metro_growth m
JOIN road_congestion r ON m.year = r.year
ORDER BY m.year;
