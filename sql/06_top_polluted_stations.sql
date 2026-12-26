-- ==========================================
-- TOP POLLUTED MONITORING STATIONS
-- ==========================================

-- 1. Top 10 stations by average PM2.5

SELECT
    s.station_id,
    s.station_name,
    c.city_name,

    ROUND(AVG(m.value)::numeric, 2)
        AS avg_pm25,

    COUNT(m.measurement_id)
        AS total_records

FROM measurements m

JOIN stations s
    ON m.station_id = s.station_id

JOIN cities c
    ON s.city_id = c.city_id

JOIN pollutants p
    ON m.pollutant_id = p.pollutant_id

WHERE p.parameter_name = 'PM2.5'

GROUP BY
    s.station_id,
    s.station_name,
    c.city_name

ORDER BY avg_pm25 DESC

LIMIT 10;


-- 2. Top 10 stations by average PM10

SELECT
    s.station_name,
    c.city_name,

    ROUND(AVG(m.value)::numeric, 2)
        AS avg_pm10

FROM measurements m

JOIN stations s
    ON m.station_id = s.station_id

JOIN cities c
    ON s.city_id = c.city_id

JOIN pollutants p
    ON m.pollutant_id = p.pollutant_id

WHERE p.parameter_name = 'PM10'

GROUP BY
    s.station_name,
    c.city_name

ORDER BY avg_pm10 DESC

LIMIT 10;


-- 3. Station-wise pollution summary

SELECT
    s.station_name,
    c.city_name,
    p.parameter_name,

    ROUND(AVG(m.value)::numeric, 2) AS average_value,

    ROUND(MAX(m.value)::numeric, 2) AS maximum_value,

    COUNT(*) AS total_records

FROM measurements m

JOIN stations s
    ON m.station_id = s.station_id

JOIN cities c
    ON s.city_id = c.city_id

JOIN pollutants p
    ON m.pollutant_id = p.pollutant_id

GROUP BY
    s.station_name,
    c.city_name,
    p.parameter_name

ORDER BY average_value DESC;


-- 4. Station coordinates for mapping

SELECT
    s.station_id,
    s.station_name,
    c.city_name,
    s.latitude,
    s.longitude

FROM stations s

JOIN cities c
    ON s.city_id = c.city_id

WHERE s.latitude IS NOT NULL
  AND s.longitude IS NOT NULL

ORDER BY c.city_name, s.station_name;