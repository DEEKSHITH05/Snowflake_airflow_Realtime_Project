-- Create mart tables with business transformations
USE DATABASE DISH_ANALYTICS;
USE SCHEMA MARTS;

-- Drop existing mart tables to avoid column conflicts
DROP TABLE IF EXISTS MARTS.CHANNEL_PERFORMANCE;
DROP TABLE IF EXISTS MARTS.DAILY_PERFORMANCE_SUMMARY;
DROP TABLE IF EXISTS MARTS.GEOGRAPHIC_PERFORMANCE;
DROP TABLE IF EXISTS MARTS.DEVICE_PERFORMANCE;

-- Mart 1: Daily Performance Summary
CREATE OR REPLACE TABLE MARTS.DAILY_PERFORMANCE_SUMMARY AS
SELECT 
    visit_date,
    SUM(total_visits) as total_daily_visits,
    COUNT(*) as records_count,
    MIN(total_visits) as min_visits,
    MAX(total_visits) as max_visits,
    AVG(total_visits) as avg_visits
FROM STAGE.DAILY_VISITS_FLAT
GROUP BY visit_date
ORDER BY visit_date;

-- Mart 2: Channel Performance (FIXED - removed TOTAL_HITS)
CREATE OR REPLACE TABLE MARTS.CHANNEL_PERFORMANCE AS
SELECT 
    channel_grouping,
    COUNT(*) as total_sessions,
    SUM(total_visits) as total_visits,
    AVG(total_visits) as avg_visits_per_session,
    COUNT(DISTINCT geo_country) as countries_reached
FROM STAGE.GA_SESSIONS_FLAT
GROUP BY channel_grouping
ORDER BY total_sessions DESC;

-- Mart 3: Geographic Performance
CREATE OR REPLACE TABLE MARTS.GEOGRAPHIC_PERFORMANCE AS
SELECT 
    geo_country,
    COUNT(*) as total_sessions,
    SUM(total_visits) as total_visits,
    COUNT(DISTINCT device_browser) as unique_browsers,
    AVG(total_visits) as avg_visits_per_session
FROM STAGE.GA_SESSIONS_FLAT
WHERE geo_country IS NOT NULL
GROUP BY geo_country
ORDER BY total_sessions DESC;

-- Mart 4: Device & Browser Performance
CREATE OR REPLACE TABLE MARTS.DEVICE_PERFORMANCE AS
SELECT 
    device_browser,
    device_os,
    device_is_mobile,
    COUNT(*) as total_sessions,
    SUM(total_visits) as total_visits,
    AVG(total_visits) as avg_visits_per_session
FROM STAGE.GA_SESSIONS_FLAT
WHERE device_browser IS NOT NULL
GROUP BY device_browser, device_os, device_is_mobile
ORDER BY total_sessions DESC;

-- Verify mart tables
SELECT 'DAILY_PERFORMANCE_SUMMARY' as table_name, COUNT(*) as row_count FROM MARTS.DAILY_PERFORMANCE_SUMMARY
UNION ALL
SELECT 'CHANNEL_PERFORMANCE' as table_name, COUNT(*) as row_count FROM MARTS.CHANNEL_PERFORMANCE
UNION ALL
SELECT 'GEOGRAPHIC_PERFORMANCE' as table_name, COUNT(*) as row_count FROM MARTS.GEOGRAPHIC_PERFORMANCE
UNION ALL
SELECT 'DEVICE_PERFORMANCE' as table_name, COUNT(*) as row_count FROM MARTS.DEVICE_PERFORMANCE;