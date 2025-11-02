# Snowflake Data Pipeline Documentation

## Architecture
API Data → RAW (Variant JSON) → STAGE (Flattened) → MARTS (Business Insights)

## Database Structure
### RAW Layer (JSON Storage)
- `DAILY_VISITS` - Raw JSON daily visits data
- `GA_SESSIONS` - Raw JSON GA sessions data

### STAGE Layer (Flattened Data)  
- `DAILY_VISITS_FLAT` - Flattened daily visits
- `GA_SESSIONS_FLAT` - Flattened GA sessions with 25+ columns

### MARTS Layer (Business Insights)
- `DAILY_PERFORMANCE_SUMMARY` - Daily aggregations
- `CHANNEL_PERFORMANCE` - Marketing channel analysis
- `GEOGRAPHIC_PERFORMANCE` - Country-level insights  
- `DEVICE_PERFORMANCE` - Browser/device analysis

## Key Features
- ✅ Incremental loading with batch tracking
- ✅ Change Data Capture with Snowflake Streams
- ✅ JSON Variant storage for raw data
- ✅ Business-ready mart tables
- ✅ Automated data quality checks

## Data Volume
- Initial Load: 2 days of data
- Daily Visits: 2 records
- GA Sessions: 3,851 records
- Countries: 114 unique countries
- Channels: 7 marketing channels