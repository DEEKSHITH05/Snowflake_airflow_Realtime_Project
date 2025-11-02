
-- Create stage tables with flattened structure
--USE ROLE SYSADMIN;
USE DATABASE DISH_ANALYTICS;

-- Ensure STAGE schema exists
CREATE SCHEMA IF NOT EXISTS STAGE;
USE SCHEMA STAGE;

-- Flattened Daily Visits (simple structure)
CREATE OR REPLACE TABLE DAILY_VISITS_FLAT AS
SELECT 
    RAW_DATA:visit_date::DATE as visit_date,
    RAW_DATA:total_visits::INTEGER as total_visits,
    EXTRACT_DATE,
    BATCH_ID,
    LOAD_TIMESTAMP
FROM RAW.DAILY_VISITS;

-- Flattened GA Sessions (complex nested structure)
CREATE OR REPLACE TABLE GA_SESSIONS_FLAT AS
SELECT 
    -- Basic visit info
    RAW_DATA:visitId::STRING as visit_id,
    RAW_DATA:visitNumber::INTEGER as visit_number,
    RAW_DATA:visitStartTime::INTEGER as visit_start_time,
    RAW_DATA:date::STRING as visit_date,
    RAW_DATA:fullVisitorId::STRING as full_visitor_id,
    RAW_DATA:channelGrouping::STRING as channel_grouping,
    
    -- Totals (flattened from nested object)
    RAW_DATA:totals:visits::INTEGER as total_visits,
    RAW_DATA:totals:hits::INTEGER as total_hits,
    RAW_DATA:totals:pageviews::INTEGER as total_pageviews,
    RAW_DATA:totals:bounces::INTEGER as total_bounces,
    RAW_DATA:totals:newVisits::INTEGER as total_new_visits,
    
    -- Device info (flattened)
    RAW_DATA:device:browser::STRING as device_browser,
    RAW_DATA:device:operatingSystem::STRING as device_os,
    RAW_DATA:device:isMobile::BOOLEAN as device_is_mobile,
    
    -- Traffic source (flattened)
    RAW_DATA:trafficSource:source::STRING as traffic_source,
    RAW_DATA:trafficSource:medium::STRING as traffic_medium,
    RAW_DATA:trafficSource:keyword::STRING as traffic_keyword,
    
    -- Geo network (flattened)
    RAW_DATA:geoNetwork:continent::STRING as geo_continent,
    RAW_DATA:geoNetwork:country::STRING as geo_country,
    RAW_DATA:geoNetwork:region::STRING as geo_region,
    RAW_DATA:geoNetwork:city::STRING as geo_city,
    
    -- Metadata
    EXTRACT_DATE,
    BATCH_ID,
    LOAD_TIMESTAMP
    
FROM RAW.GA_SESSIONS;

-- Verify stage tables
SELECT 'DAILY_VISITS_FLAT' as table_name, COUNT(*) as row_count FROM DAILY_VISITS_FLAT
UNION ALL
SELECT 'GA_SESSIONS_FLAT' as table_name, COUNT(*) as row_count FROM GA_SESSIONS_FLAT;