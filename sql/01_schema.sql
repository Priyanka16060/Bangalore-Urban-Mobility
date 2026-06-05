-- ============================================================
-- 01_schema.sql
-- Bengaluru Urban Mobility Intelligence Platform
-- Run: psql -U postgres -d bangalore_urban -f sql/01_schema.sql
-- ============================================================

-- CREATE DATABASE bangalore_urban;
-- \c bangalore_urban;

DROP TABLE IF EXISTS corridor_summary CASCADE;
DROP TABLE IF EXISTS metro_ridership CASCADE;
DROP TABLE IF EXISTS traffic_volume CASCADE;
DROP TABLE IF EXISTS metro_stations CASCADE;

-- ─────────────────────────────────────────────
-- TABLE 1: Traffic Volume
-- ─────────────────────────────────────────────
CREATE TABLE traffic_volume (
    record_id           SERIAL PRIMARY KEY,
    corridor_name       VARCHAR(100) NOT NULL,
    zone                VARCHAR(30),
    metro_line          VARCHAR(20),
    year                INT  NOT NULL,
    month               INT  NOT NULL CHECK (month BETWEEN 1 AND 12),
    hour_band           VARCHAR(40),
    vehicle_count       INT,
    congestion_index    NUMERIC(4,2) CHECK (congestion_index BETWEEN 0 AND 10),
    metro_nearby        BOOLEAN DEFAULT FALSE,
    metro_phase         VARCHAR(20),
    phase2_launch_year  INT
);

-- ─────────────────────────────────────────────
-- TABLE 2: Metro Ridership
-- ─────────────────────────────────────────────
CREATE TABLE metro_ridership (
    ridership_id        SERIAL PRIMARY KEY,
    station_name        VARCHAR(100) NOT NULL,
    line                VARCHAR(20),
    phase               VARCHAR(10),
    year                INT NOT NULL,
    month               INT NOT NULL,
    daily_avg_ridership INT,
    lat                 NUMERIC(9,6),
    lon                 NUMERIC(9,6),
    launch_year         INT
);

-- ─────────────────────────────────────────────
-- TABLE 3: Corridor Summary
-- ─────────────────────────────────────────────
CREATE TABLE corridor_summary (
    corridor_name           VARCHAR(100) PRIMARY KEY,
    zone                    VARCHAR(30),
    metro_line              VARCHAR(20),
    phase2_year             INT,
    base_congestion         NUMERIC(4,2),
    pre_phase2_congestion   NUMERIC(6,4),
    post_phase2_congestion  NUMERIC(6,4),
    congestion_change_pct   NUMERIC(6,2),
    verdict                 VARCHAR(30)
);

-- ─────────────────────────────────────────────
-- INDEXES
-- ─────────────────────────────────────────────
CREATE INDEX idx_traffic_corridor ON traffic_volume(corridor_name);
CREATE INDEX idx_traffic_year     ON traffic_volume(year);
CREATE INDEX idx_traffic_phase    ON traffic_volume(metro_phase);
CREATE INDEX idx_metro_station    ON metro_ridership(station_name);
CREATE INDEX idx_metro_year       ON metro_ridership(year);
CREATE INDEX idx_metro_line       ON metro_ridership(line);
