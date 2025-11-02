import snowflake.connector
import requests
import json
from datetime import datetime, timedelta
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config.snowflake_config import SNOWFLAKE_CONFIG

class DailyPipeline:
    def __init__(self):
        self.base_url = "https://dish-second-course-gateway-2tximoqc.nw.gateway.dev"
        self.api_key = "AIzaSyDMMWBOHgMG1u7P9jX9neaUQHY2vwlBTbM"
        self.headers = {'X-API-Key': self.api_key}
        self.batch_id = f"daily_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def run_daily_pipeline(self):
        """Run complete daily pipeline"""
        print(f"🚀 STARTING DAILY PIPELINE - {datetime.now()}")
        print("=" * 60)
        
        try:
            # 1. Load new data
            self.load_new_data()
            
            # 2. Refresh stage tables
            self.refresh_stage_tables()
            
            # 3. Refresh mart tables  
            self.refresh_mart_tables()
            
            # 4. Verify pipeline
            self.verify_pipeline()
            
            print(f"\n🎉 DAILY PIPELINE COMPLETED SUCCESSFULLY!")
            
        except Exception as e:
            print(f"❌ Pipeline failed: {e}")
    
    def load_new_data(self):
        """Load yesterday's data"""
        print("\n📥 STEP 1: Loading new data...")
        
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        date_ga = (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')
        
        # Load daily visits
        daily_records = self.fetch_daily_visits(yesterday, yesterday)
        self.load_to_snowflake('DAILY_VISITS', daily_records, yesterday)
        
        # Load GA sessions
        ga_records = self.fetch_ga_sessions(date_ga)
        self.load_to_snowflake('GA_SESSIONS', ga_records, yesterday)
    
    def fetch_daily_visits(self, start_date, end_date):
        """Fetch daily visits data"""
        print(f"   Fetching Daily Visits: {start_date}")
        # Add your API call logic here
        return []  # Placeholder
    
    def fetch_ga_sessions(self, date):
        """Fetch GA sessions data"""
        print(f"   Fetching GA Sessions: {date}")
        # Add your API call logic here  
        return []  # Placeholder
    
    def load_to_snowflake(self, table_name, records, extract_date):
        """Load to Snowflake"""
        if records:
            print(f"   Loading {len(records)} records to {table_name}")
            # Add your Snowflake load logic here
    
    def refresh_stage_tables(self):
        """Refresh stage tables using existing RAW data"""
        print("\n🔄 STEP 1: Refreshing stage tables...")
        
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        # Refresh Daily Visits
        cursor.execute("""
            CREATE OR REPLACE TABLE STAGE.DAILY_VISITS_FLAT AS
            SELECT 
                RAW_DATA:visit_date::DATE as visit_date,
                RAW_DATA:total_visits::INTEGER as total_visits,
                EXTRACT_DATE,
                BATCH_ID,
                LOAD_TIMESTAMP
            FROM RAW.DAILY_VISITS
        """)
        
        # Refresh GA Sessions with ALL available columns from RAW data
        cursor.execute("""
            CREATE OR REPLACE TABLE STAGE.GA_SESSIONS_FLAT AS
            SELECT 
                -- Basic visit info
                RAW_DATA:visitId::STRING as visit_id,
                RAW_DATA:visitNumber::INTEGER as visit_number,
                RAW_DATA:visitStartTime::INTEGER as visit_start_time,
                RAW_DATA:date::STRING as visit_date,
                RAW_DATA:fullVisitorId::STRING as full_visitor_id,
                RAW_DATA:channelGrouping::STRING as channel_grouping,
                
                -- Totals (all available metrics)
                RAW_DATA:totals:visits::INTEGER as total_visits,
                RAW_DATA:totals:hits::INTEGER as total_hits,
                RAW_DATA:totals:pageviews::INTEGER as total_pageviews,
                RAW_DATA:totals:bounces::INTEGER as total_bounces,
                RAW_DATA:totals:newVisits::INTEGER as total_new_visits,
                RAW_DATA:totals:timeOnSite::INTEGER as total_time_on_site,
                
                -- Device info
                RAW_DATA:device:browser::STRING as device_browser,
                RAW_DATA:device:operatingSystem::STRING as device_os,
                RAW_DATA:device:isMobile::BOOLEAN as device_is_mobile,
                RAW_DATA:device:browserVersion::STRING as device_browser_version,
                RAW_DATA:device:operatingSystemVersion::STRING as device_os_version,
                RAW_DATA:device:browserSize::STRING as device_browser_size,
                
                -- Geo network
                RAW_DATA:geoNetwork:continent::STRING as geo_continent,
                RAW_DATA:geoNetwork:country::STRING as geo_country,
                RAW_DATA:geoNetwork:region::STRING as geo_region,
                RAW_DATA:geoNetwork:city::STRING as geo_city,
                RAW_DATA:geoNetwork:metro::STRING as geo_metro,
                RAW_DATA:geoNetwork:networkDomain::STRING as geo_network_domain,
                
                -- Traffic source
                RAW_DATA:trafficSource:source::STRING as traffic_source,
                RAW_DATA:trafficSource:medium::STRING as traffic_medium,
                RAW_DATA:trafficSource:referralPath::STRING as traffic_referral_path,
                RAW_DATA:trafficSource:campaign::STRING as traffic_campaign,
                RAW_DATA:trafficSource:adContent::STRING as traffic_ad_content,
                RAW_DATA:trafficSource:keyword::STRING as traffic_keyword,
                
                -- Metadata
                EXTRACT_DATE,
                BATCH_ID,
                LOAD_TIMESTAMP
                
            FROM RAW.GA_SESSIONS
        """)
        
        cursor.close()
        conn.close()
        print("   ✅ Stage tables refreshed")
    
    def refresh_mart_tables(self):
        """Refresh all mart tables"""
        print("\n📊 STEP 3: Refreshing mart tables...")
        
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        # Execute mart table refresh SQL
        mart_sql_path = os.path.join(os.path.dirname(__file__), '..', 'sql', 'create_mart_tables.sql')
        with open(mart_sql_path, 'r') as file:
            sql_commands = file.read()
        
        commands = []
        current_command = ""
        for line in sql_commands.split('\n'):
            line = line.strip()
            if line and not line.startswith('--'):
                current_command += " " + line
                if line.endswith(';'):
                    commands.append(current_command.strip())
                    current_command = ""
        
        for command in commands:
            if command and not command.startswith('SELECT'):
                cursor.execute(command)
        
        cursor.close()
        conn.close()
        print("   ✅ Mart tables refreshed")
    
    def verify_pipeline(self):
        """Verify pipeline success"""
        print("\n✅ STEP 4: Pipeline verification...")
        
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM MARTS.DAILY_PERFORMANCE_SUMMARY")
        daily_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM MARTS.CHANNEL_PERFORMANCE")
        channel_count = cursor.fetchone()[0]
        
        print(f"   Daily Performance: {daily_count} days")
        print(f"   Channel Performance: {channel_count} channels")
        print(f"   Pipeline Batch: {self.batch_id}")
        
        cursor.close()
        conn.close()

if __name__ == "__main__":
    pipeline = DailyPipeline()
    pipeline.run_daily_pipeline()