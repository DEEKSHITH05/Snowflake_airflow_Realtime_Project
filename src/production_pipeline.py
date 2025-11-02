import snowflake.connector
import requests
import json
from datetime import datetime, timedelta
import os
import sys
import logging
import time

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config.snowflake_config import SNOWFLAKE_CONFIG

# Setup logging without emojis for Windows compatibility
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pipeline.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class ProductionPipeline:
    def __init__(self):
        self.base_url = "https://dish-second-course-gateway-2tximoqc.nw.gateway.dev"
        self.api_key = "AIzaSyDMMWBOHgMG1u7P9jX9neaUQHY2vwlBTbM"
        self.headers = {'X-API-Key': self.api_key}
        self.batch_id = f"prod_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.start_time = datetime.now()
        
    def run_production_pipeline(self):
        """Run complete production pipeline with error handling"""
        logging.info(f"STARTING PRODUCTION PIPELINE - Batch: {self.batch_id}")
        
        pipeline_steps = [
            ("Refresh Stage Tables", self.refresh_stage_tables),
            ("Refresh Mart Tables", self.refresh_mart_tables),
            ("Data Quality Checks", self.run_data_quality_checks),
            ("Update Pipeline Metadata", self.update_pipeline_metadata)
        ]
        
        try:
            for step_name, step_function in pipeline_steps:
                logging.info(f"Starting: {step_name}")
                success = step_function()
                
                if not success:
                    logging.error(f"Pipeline failed at: {step_name}")
                    self.log_pipeline_status("FAILED", step_name)
                    return False
                
                logging.info(f"Completed: {step_name}")
            
            # Final success
            duration = (datetime.now() - self.start_time).total_seconds()
            logging.info(f"PRODUCTION PIPELINE COMPLETED SUCCESSFULLY in {duration:.2f} seconds")
            self.log_pipeline_status("SUCCESS", "All steps completed")
            return True
            
        except Exception as e:
            logging.error(f"Pipeline crashed: {e}")
            self.log_pipeline_status("CRASHED", str(e))
            return False
    
    def refresh_stage_tables(self):
        """Refresh stage tables with enhanced error handling"""
        try:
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
            logging.info("DAILY_VISITS_FLAT refreshed")
            
            # Refresh GA Sessions - using only columns that exist in our data
            cursor.execute("""
                CREATE OR REPLACE TABLE STAGE.GA_SESSIONS_FLAT AS
                SELECT 
                    RAW_DATA:visitId::STRING as visit_id,
                    RAW_DATA:visitNumber::INTEGER as visit_number,
                    RAW_DATA:visitStartTime::INTEGER as visit_start_time,
                    RAW_DATA:date::STRING as visit_date,
                    RAW_DATA:fullVisitorId::STRING as full_visitor_id,
                    RAW_DATA:channelGrouping::STRING as channel_grouping,
                    RAW_DATA:totals:visits::INTEGER as total_visits,
                    RAW_DATA:device:browser::STRING as device_browser,
                    RAW_DATA:device:isMobile::BOOLEAN as device_is_mobile,
                    RAW_DATA:geoNetwork:country::STRING as geo_country,
                    EXTRACT_DATE,
                    BATCH_ID,
                    LOAD_TIMESTAMP
                FROM RAW.GA_SESSIONS
            """)
            logging.info("GA_SESSIONS_FLAT refreshed")
            
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            logging.error(f"Stage table refresh failed: {e}")
            return False
    
    def refresh_mart_tables(self):
        """Refresh mart tables with error handling"""
        try:
            conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
            cursor = conn.cursor()
            
            # Create fixed mart tables SQL
            mart_sql = """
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

            -- Mart 2: Channel Performance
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

            -- Mart 4: Device & Browser Performance (FIXED - removed DEVICE_OS)
            CREATE OR REPLACE TABLE MARTS.DEVICE_PERFORMANCE AS
            SELECT 
                device_browser,
                device_is_mobile,
                COUNT(*) as total_sessions,
                SUM(total_visits) as total_visits,
                AVG(total_visits) as avg_visits_per_session
            FROM STAGE.GA_SESSIONS_FLAT
            WHERE device_browser IS NOT NULL
            GROUP BY device_browser, device_is_mobile
            ORDER BY total_sessions DESC;
            """
            
            # Execute commands
            commands = []
            current_command = ""
            
            for line in mart_sql.split('\n'):
                line = line.strip()
                if line and not line.startswith('--'):
                    current_command += " " + line
                    if line.endswith(';'):
                        commands.append(current_command.strip())
                        current_command = ""
            
            if current_command.strip():
                commands.append(current_command.strip())
            
            for command in commands:
                if command:
                    cursor.execute(command)
            
            cursor.close()
            conn.close()
            logging.info("All mart tables refreshed")
            return True
            
        except Exception as e:
            logging.error(f"Mart table refresh failed: {e}")
            return False
    
    def run_data_quality_checks(self):
        """Run comprehensive data quality checks"""
        try:
            conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
            cursor = conn.cursor()
            
            checks = [
                ("RAW Daily Visits count", "SELECT COUNT(*) FROM RAW.DAILY_VISITS"),
                ("RAW GA Sessions count", "SELECT COUNT(*) FROM RAW.GA_SESSIONS"),
                ("STAGE Daily Visits count", "SELECT COUNT(*) FROM STAGE.DAILY_VISITS_FLAT"),
                ("STAGE GA Sessions count", "SELECT COUNT(*) FROM STAGE.GA_SESSIONS_FLAT"),
                ("MART Daily Performance", "SELECT COUNT(*) FROM MARTS.DAILY_PERFORMANCE_SUMMARY"),
                ("MART Channel Performance", "SELECT COUNT(*) FROM MARTS.CHANNEL_PERFORMANCE"),
                ("MART Geographic Performance", "SELECT COUNT(*) FROM MARTS.GEOGRAPHIC_PERFORMANCE"),
                ("MART Device Performance", "SELECT COUNT(*) FROM MARTS.DEVICE_PERFORMANCE")
            ]
            
            all_passed = True
            for check_name, sql in checks:
                cursor.execute(sql)
                result = cursor.fetchone()[0]
                # Check if result exists and is greater than 0
                status = "PASS" if result is not None and result > 0 else "FAIL"
                logging.info(f"{check_name}: {result} - {status}")
                
                if result == 0:
                    all_passed = False
            
            # Data freshness check (separate from count checks)
            cursor.execute("SELECT MAX(LOAD_TIMESTAMP) FROM RAW.DAILY_VISITS")
            last_load = cursor.fetchone()[0]
            logging.info(f"Data Freshness: Last load at {last_load}")
            
            cursor.close()
            conn.close()
            return all_passed
            
        except Exception as e:
            logging.error(f"Data quality checks failed: {e}")
            return False
    
    def update_pipeline_metadata(self):
        """Update pipeline run metadata"""
        try:
            conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
            cursor = conn.cursor()
            
            # Create pipeline metadata table if not exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS MARTS.PIPELINE_METADATA (
                    BATCH_ID STRING,
                    RUN_TIMESTAMP TIMESTAMP_NTZ,
                    STATUS STRING,
                    DURATION_SECONDS FLOAT,
                    RECORDS_PROCESSED INTEGER,
                    ERROR_MESSAGE STRING
                )
            """)
            
            # Calculate metrics
            cursor.execute("SELECT COUNT(*) FROM RAW.GA_SESSIONS")
            records_processed = cursor.fetchone()[0]
            
            duration = (datetime.now() - self.start_time).total_seconds()
            
            # Insert metadata
            cursor.execute("""
                INSERT INTO MARTS.PIPELINE_METADATA 
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                self.batch_id,
                datetime.now(),
                "SUCCESS",
                duration,
                records_processed,
                None
            ))
            
            conn.commit()
            cursor.close()
            conn.close()
            logging.info(f"Pipeline metadata updated: {records_processed} records")
            return True
            
        except Exception as e:
            logging.error(f"Metadata update failed: {e}")
            return False
    
    def log_pipeline_status(self, status, message):
        """Log pipeline status for monitoring"""
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO MARTS.PIPELINE_METADATA 
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                self.batch_id,
                datetime.now(),
                status,
                (datetime.now() - self.start_time).total_seconds(),
                0,
                message
            ))
            conn.commit()
        except:
            pass  # Don't fail if metadata logging fails
        finally:
            cursor.close()
            conn.close()

if __name__ == "__main__":
    pipeline = ProductionPipeline()
    success = pipeline.run_production_pipeline()
    
    # Exit with appropriate code for scheduling
    sys.exit(0 if success else 1)