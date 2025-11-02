import snowflake.connector
import requests
import json
from datetime import datetime, timedelta
import os
import sys
import logging

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config.snowflake_config import SNOWFLAKE_CONFIG

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('incremental_load.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class IncrementalDataLoader:
    def __init__(self):
        self.base_url = "https://dish-second-course-gateway-2tximoqc.nw.gateway.dev"
        self.api_key = "AIzaSyDMMWBOHgMG1u7P9jX9neaUQHY2vwlBTbM"
        self.headers = {'X-API-Key': self.api_key}
        self.batch_id = f"inc_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def get_latest_dates(self):
        """Get the latest dates from existing data to determine what to load next"""
        logging.info("Checking latest dates in database...")
        
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        # Get latest daily visits date
        cursor.execute("SELECT MAX(visit_date) FROM STAGE.DAILY_VISITS_FLAT")
        latest_daily = cursor.fetchone()[0]
        
        # Get latest GA sessions date (convert string to date)
        cursor.execute("SELECT MAX(TO_DATE(visit_date, 'YYYYMMDD')) FROM STAGE.GA_SESSIONS_FLAT")
        latest_ga = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        logging.info(f"Latest Daily Visits date: {latest_daily}")
        logging.info(f"Latest GA Sessions date: {latest_ga}")
        
        return latest_daily, latest_ga
    
    def fetch_daily_visits(self, start_date, end_date):
        """Fetch daily visits data for incremental load"""
        logging.info(f"Fetching Daily Visits: {start_date} to {end_date}")
        
        all_records = []
        page = 1
        
        while True:
            params = {
                'start_date': start_date,
                'end_date': end_date,
                'limit': 1000,
                'page': page
            }
            
            try:
                response = requests.get(
                    f"{self.base_url}/daily-visits",
                    headers=self.headers,
                    params=params,
                    timeout=30
                )
                response.raise_for_status()
                data = response.json()
                
                records = data.get('records', [])
                all_records.extend(records)
                
                pagination = data.get('pagination', {})
                has_next = pagination.get('has_next', False)
                
                logging.info(f"Page {page}: {len(records)} records")
                
                if not has_next or not records:
                    break
                    
                page += 1
                
            except Exception as e:
                logging.error(f"Error fetching page {page}: {e}")
                break
        
        logging.info(f"Total Daily Visits fetched: {len(all_records)}")
        return all_records
    
    def fetch_ga_sessions(self, date):
        """Fetch GA sessions data for incremental load"""
        logging.info(f"Fetching GA Sessions for: {date}")
        
        all_records = []
        page = 1
        
        while True:
            params = {
                'date': date,
                'limit': 500,
                'page': page
            }
            
            try:
                response = requests.get(
                    f"{self.base_url}/ga-sessions-data",
                    headers=self.headers,
                    params=params,
                    timeout=30
                )
                response.raise_for_status()
                data = response.json()
                
                records = data.get('records', [])
                all_records.extend(records)
                
                pagination = data.get('pagination', {})
                has_next = pagination.get('has_next', False)
                
                logging.info(f"Date {date}, Page {page}: {len(records)} records")
                
                if not has_next or not records:
                    break
                    
                page += 1
                
            except Exception as e:
                logging.error(f"Error fetching GA sessions for {date}, page {page}: {e}")
                break
        
        logging.info(f"Total GA Sessions for {date}: {len(all_records)}")
        return all_records
    
    def load_to_snowflake(self, table_name, records, extract_date):
        """Load records to Snowflake as JSON Variant"""
        if not records:
            logging.info(f"No records to load for {table_name}")
            return 0
            
        logging.info(f"Loading {len(records)} records to {table_name}...")
        
        try:
            conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
            cursor = conn.cursor()
            
            # Prepare insert statement
            insert_sql = f"""
            INSERT INTO RAW.{table_name} (RAW_DATA, EXTRACT_DATE, BATCH_ID)
            SELECT PARSE_JSON(%s), %s, %s
            """
            
            loaded_count = 0
            for record in records:
                cursor.execute(insert_sql, (
                    json.dumps(record),
                    extract_date,
                    self.batch_id
                ))
                loaded_count += 1
            
            conn.commit()
            logging.info(f"Successfully loaded {loaded_count} records to {table_name}")
            
            cursor.close()
            conn.close()
            return loaded_count
            
        except Exception as e:
            logging.error(f"Error loading to {table_name}: {e}")
            return 0
    
    def run_incremental_load(self, target_date=None):
        """Run incremental data load for next available date"""
        logging.info("STARTING INCREMENTAL DATA LOAD")
        logging.info("=" * 50)
        
        start_time = datetime.now()
        
        try:
            # Get latest dates from database
            latest_daily, latest_ga = self.get_latest_dates()
            
            # Determine next date to load
            if target_date:
                next_date = target_date
            else:
                # Auto-increment from latest date
                next_date = latest_daily + timedelta(days=1) if latest_daily else datetime(2016, 8, 3).date()
            
            logging.info(f"Next date to load: {next_date}")
            
            # Convert dates to required formats
            daily_date_str = next_date.strftime('%Y-%m-%d')
            ga_date_str = next_date.strftime('%Y%m%d')
            
            # Check if we should load this date (don't load future dates)
            if next_date > datetime.now().date():
                logging.info(f"Date {next_date} is in the future, skipping load")
                return False
            
            # Load Daily Visits for the next date
            daily_records = self.fetch_daily_visits(daily_date_str, daily_date_str)
            daily_loaded = self.load_to_snowflake('DAILY_VISITS', daily_records, next_date)
            
            # Load GA Sessions for the next date
            ga_records = self.fetch_ga_sessions(ga_date_str)
            ga_loaded = self.load_to_snowflake('GA_SESSIONS', ga_records, next_date)
            
            duration = (datetime.now() - start_time).total_seconds()
            
            logging.info("=" * 50)
            logging.info("INCREMENTAL LOAD SUMMARY")
            logging.info("=" * 50)
            logging.info(f"Date: {next_date}")
            logging.info(f"Daily Visits: {len(daily_records)} fetched, {daily_loaded} loaded")
            logging.info(f"GA Sessions: {len(ga_records)} fetched, {ga_loaded} loaded")
            logging.info(f"Duration: {duration:.2f} seconds")
            logging.info(f"Batch ID: {self.batch_id}")
            
            return True
            
        except Exception as e:
            logging.error(f"Incremental load failed: {e}")
            return False

if __name__ == "__main__":
    loader = IncrementalDataLoader()
    
    # You can specify a specific date, or let it auto-detect
    # loader.run_incremental_load(target_date=datetime(2016, 8, 3).date())
    
    # Auto-detect next date
    success = loader.run_incremental_load()
    
    if success:
        logging.info("Incremental load completed successfully!")
    else:
        logging.error("Incremental load failed!")