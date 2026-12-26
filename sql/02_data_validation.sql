-- ==========================================
-- AQI360 DATA VALIDATION
-- ==========================================

-- 1. Total measurements

SELECT COUNT(*) AS total_measurements
FROM measurements;


-- 2. Missing values

SELECT
    COUNT(*) FILTER (
        WHERE value IS NULL
    ) AS missing_value,

    COUNT(*) FILTER (
        WHERE collected_at IS NULL
    ) AS missing_date,

    COUNT(*) FILTER (
        WHERE station_id IS NULL
    ) AS missing_station,

    COUNT(*) FILTER (
        WHERE pollutant_id IS NULL
    ) AS missing_pollutant

FROM measurements;


-- 3. Duplicate measurement check

SELECT
    station_id,
    pollutant_id,
    collected_at,
    COUNT(*) AS duplicate_count

FROM measurements

GROUP BY
    station_id,
    pollutant_id,
    collected_at

HAVING COUNT(*) > 1;


-- 4. Invalid measurement values

SELECT COUNT(*) AS invalid_values
FROM measurements
WHERE value < 0
   OR min_value < 0
   OR max_value < 0;


-- 5. Date coverage

SELECT
    MIN(collected_at) AS first_date,
    MAX(collected_at) AS last_date
FROM measurements;


-- 6. Measurement statistics

SELECT
    ROUND(AVG(value)::numeric, 2) AS overall_average,
    ROUND(MIN(value)::numeric, 2) AS minimum_value,
    ROUND(MAX(value)::numeric, 2) AS maximum_value,
    COUNT(*) AS total_records
FROM measurements;