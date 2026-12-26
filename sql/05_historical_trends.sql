-- ==========================================
-- HISTORICAL POLLUTION TRENDS
-- ==========================================

-- 1. Year-wise average pollution

SELECT
    EXTRACT(YEAR FROM m.collected_at)::INTEGER AS year,

    p.parameter_name,

    ROUND(AVG(m.value)::numeric, 2)
        AS average_concentration

FROM measurements m

JOIN pollutants p
    ON m.pollutant_id = p.pollutant_id

GROUP BY
    year,
    p.parameter_name

ORDER BY
    year,
    p.parameter_name;


-- 2. City-wise historical PM2.5 trends

SELECT
    c.city_name,

    EXTRACT(YEAR FROM m.collected_at)::INTEGER AS year,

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

GROUP BY
    c.city_name,
    year

ORDER BY
    c.city_name,
    year;


-- 3. Year-wise pollution change

WITH yearly_data AS (

    SELECT
        EXTRACT(YEAR FROM m.collected_at)::INTEGER AS year,

        c.city_name,

        p.parameter_name,

        AVG(m.value) AS avg_value

    FROM measurements m

    JOIN stations s
        ON m.station_id = s.station_id

    JOIN cities c
        ON s.city_id = c.city_id

    JOIN pollutants p
        ON m.pollutant_id = p.pollutant_id

    GROUP BY
        year,
        c.city_name,
        p.parameter_name
)

SELECT
    city_name,
    parameter_name,
    year,

    ROUND(avg_value::numeric, 2) AS average_value,

    ROUND(
        (
            avg_value -
            LAG(avg_value) OVER (
                PARTITION BY city_name, parameter_name
                ORDER BY year
            )
        )::numeric,
        2
    ) AS change_from_previous_year

FROM yearly_data

ORDER BY
    city_name,
    parameter_name,
    year;


-- 4. Monthly PM2.5 trends

SELECT
    c.city_name,

    DATE_TRUNC('month', m.collected_at)::DATE
        AS month,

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

GROUP BY
    c.city_name,
    month

ORDER BY
    month,
    c.city_name;