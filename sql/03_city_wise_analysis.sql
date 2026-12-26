-- ==========================================
-- CITY-WISE POLLUTION ANALYSIS
-- ==========================================

-- 1. Total stations in each city

SELECT
    c.city_name,
    COUNT(s.station_id) AS total_stations

FROM cities c

LEFT JOIN stations s
    ON c.city_id = s.city_id

GROUP BY c.city_name

ORDER BY total_stations DESC;


-- 2. City-wise average pollutant concentration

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
    c.city_name,
    average_concentration DESC;


-- 3. Compare PM2.5, PM10 and NO2 by city

SELECT
    c.city_name,

    ROUND(
        AVG(m.value) FILTER (
            WHERE p.parameter_name = 'PM2.5'
        )::numeric, 2
    ) AS avg_pm25,

    ROUND(
        AVG(m.value) FILTER (
            WHERE p.parameter_name = 'PM10'
        )::numeric, 2
    ) AS avg_pm10,

    ROUND(
        AVG(m.value) FILTER (
            WHERE p.parameter_name = 'NO2'
        )::numeric, 2
    ) AS avg_no2

FROM measurements m

JOIN stations s
    ON m.station_id = s.station_id

JOIN cities c
    ON s.city_id = c.city_id

JOIN pollutants p
    ON m.pollutant_id = p.pollutant_id

GROUP BY c.city_name

ORDER BY avg_pm25 DESC;


-- 4. Highest average PM2.5 city

SELECT
    c.city_name,
    ROUND(AVG(m.value)::numeric, 2)
        AS avg_pm25

FROM measurements m

JOIN stations s
    ON m.station_id = s.station_id

JOIN cities c
    ON s.city_id = c.city_id

JOIN pollutants p
    ON m.pollutant_id = p.pollutant_id

WHERE p.parameter_name = 'PM2.5'

GROUP BY c.city_name

ORDER BY avg_pm25 DESC

LIMIT 1;