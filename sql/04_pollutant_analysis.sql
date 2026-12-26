-- ==========================================
-- POLLUTANT-WISE ANALYSIS
-- ==========================================

-- 1. Overall pollutant statistics

SELECT
    p.parameter_name,

    COUNT(m.measurement_id) AS total_records,

    ROUND(AVG(m.value)::numeric, 2) AS average_value,

    ROUND(MIN(m.value)::numeric, 2) AS minimum_value,

    ROUND(MAX(m.value)::numeric, 2) AS maximum_value,

    ROUND(STDDEV(m.value)::numeric, 2) AS standard_deviation

FROM pollutants p

JOIN measurements m
    ON p.pollutant_id = m.pollutant_id

GROUP BY p.parameter_name

ORDER BY average_value DESC;


-- 2. City-wise pollutant comparison

SELECT
    c.city_name,
    p.parameter_name,

    ROUND(AVG(m.value)::numeric, 2)
        AS average_concentration

FROM measurements m

JOIN stations s
    ON m.station_id = s.station_id

JOIN cities c
    ON s.city_id = c.city_id

JOIN pollutants p
    ON m.pollutant_id = p.pollutant_id

GROUP BY
    c.city_name,
    p.parameter_name

ORDER BY
    p.parameter_name,
    average_concentration DESC;


-- 3. Highest recorded pollutant values

SELECT
    p.parameter_name,
    c.city_name,
    s.station_name,
    MAX(m.value) AS highest_value

FROM measurements m

JOIN stations s
    ON m.station_id = s.station_id

JOIN cities c
    ON s.city_id = c.city_id

JOIN pollutants p
    ON m.pollutant_id = p.pollutant_id

GROUP BY
    p.parameter_name,
    c.city_name,
    s.station_name

ORDER BY highest_value DESC;


-- 4. Observation count by pollutant

SELECT
    p.parameter_name,

    SUM(m.observation_count) AS total_observations

FROM measurements m

JOIN pollutants p
    ON m.pollutant_id = p.pollutant_id

GROUP BY p.parameter_name

ORDER BY total_observations DESC;