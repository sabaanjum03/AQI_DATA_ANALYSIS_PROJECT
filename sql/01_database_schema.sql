-- ==========================================
-- AQI360 DATABASE OVERVIEW
-- ==========================================

-- Check all tables

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
AND table_type = 'BASE TABLE'
ORDER BY table_name;


-- Check total records in each table

SELECT 'cities' AS table_name, COUNT(*) AS total
FROM cities

UNION ALL

SELECT 'stations', COUNT(*)
FROM stations

UNION ALL

SELECT 'pollutants', COUNT(*)
FROM pollutants

UNION ALL

SELECT 'measurements', COUNT(*)
FROM measurements;


-- View available pollutants

SELECT *
FROM pollutants
ORDER BY parameter_name;


-- View available cities

SELECT *
FROM cities
ORDER BY city_name;