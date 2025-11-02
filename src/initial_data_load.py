# import snowflake.connector
# import requests
# import json
# from datetime import datetime, timedelta
# from config.snowflake_config import SNOWFLAKE_CONFIG
# import os
# import sys

# # Add config to Python path
# sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# class InitialDataLoader:
#     def __init__(self):
#         self.base_url = "https://dish-second-course-gateway-2tximoqc.nw.gateway.dev"
#         self.api_key = "AIzaSyDMMWBOHgMG1u7P9jX9neaUQHY2vwlBTbM"
#         self.headers = {'X-API-Key': self.api_key}
#         self.batch_id = f"initial_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
#     def fetch_daily_visits(self, start_date, end_date):
#         """Fetch daily visits data with pagination"""
#         print(f"📈 Fetching Daily Visits: {start_date} to {end_date}")
        
#         all_records = []
#         page = 1
        
#         while True:
#             params = {
#                 'start_date': start_date,
#                 'end_date': end_date,
#                 'limit': 1000,
#                 'page': page
#             }
            
#             try:
#                 response = requests.get(
#                     f"{self.base_url}/daily-visits",
#                     headers=self.headers,
#                     params=params,
#                     timeout=30
#                 )
#                 response.raise_for_status()
#                 data = response.json()
                
#                 records = data.get('records', [])
#                 all_records.extend(records)
                
#                 pagination = data.get('pagination', {})
#                 has_next = pagination.get('has_next', False)
                
#                 print(f"   Page {page}: {len(records)} records")
                
#                 if not has_next:
#                     break
                    
#                 page += 1
                
#             except Exception as e:
#                 print(f"❌ Error fetching page {page}: {e}")
#                 break
        
#         print(f"✅ Total Daily Visits fetched: {len(all_records)}")
#         return all_records
    
#     def fetch_ga_sessions(self, date):
#         """Fetch GA sessions data for a specific date"""
#         print(f"📊 Fetching GA Sessions for: {date}")
        
#         all_records = []
#         page = 1
        
#         while True:
#             params = {
#                 'date': date,
#                 'limit': 500,
#                 'page': page
#             }
            
#             try:
#                 response = requests.get(
#                     f"{self.base_url}/ga-sessions-data",
#                     headers=self.headers,
#                     params=params,
#                     timeout=30
#                 )
#                 response.raise_for_status()
#                 data = response.json()
                
#                 records = data.get('records', [])
#                 all_records.extend(records)
                
#                 pagination = data.get('pagination', {})
#                 has_next = pagination.get('has_next', False)
                
#                 print(f"   Date {date}, Page {page}: {len(records)} records")
                
#                 if not has_next:
#                     break
                    
#                 page += 1
                
#             except Exception as e:
#                 print(f"❌ Error fetching GA sessions for {date}, page {page}: {e}")
#                 break
        
#         print(f"✅ Total GA Sessions for {date}: {len(all_records)}")
#         return all_records
    
#     def load_to_snowflake(self, table_name, records, extract_date):
#         """Load records to Snowflake as JSON Variant"""
#         print(f"💾 Loading {len(records)} records to {table_name}...")
        
#         try:
#             conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
#             cursor = conn.cursor()
            
#             # Prepare insert statement
#             insert_sql = f"""
#             INSERT INTO RAW.{table_name} (RAW_DATA, EXTRACT_DATE, BATCH_ID)
#             SELECT PARSE_JSON(%s), %s, %s
#             """
            
#             loaded_count = 0
#             for record in records:
#                 cursor.execute(insert_sql, (
#                     json.dumps(record),
#                     extract_date,
#                     self.batch_id
#                 ))
#                 loaded_count += 1
            
#             conn.commit()
#             print(f"✅ Successfully loaded {loaded_count} records to {table_name}")
            
#             cursor.close()
#             conn.close()
#             return loaded_count
            
#         except Exception as e:
#             print(f"❌ Error loading to {table_name}: {e}")
#             return 0
    
#     def run_initial_load(self):
#         """Run initial data load for 2016-08-01 to 2016-08-02"""
#         print("🚀 STARTING INITIAL DATA LOAD TO SNOWFLAKE")
#         print("=" * 50)
#         print(f"Date Range: 2016-08-01 to 2016-08-02")
#         print(f"Batch ID: {self.batch_id}")
#         print("=" * 50)
        
#         start_time = datetime.now()
        
#         try:
#             # Load Daily Visits for 2 days
#             daily_records = self.fetch_daily_visits('2016-08-01', '2016-08-02')
#             daily_loaded = self.load_to_snowflake('DAILY_VISITS', daily_records, '2016-08-01')
            
#             # Load GA Sessions for each day
#             dates = ['20160801', '20160802']
#             total_ga_loaded = 0
            
#             for date in dates:
#                 ga_records = self.fetch_ga_sessions(date)
#                 extract_date = f"{date[:4]}-{date[4:6]}-{date[6:8]}"  # Convert to YYYY-MM-DD
#                 ga_loaded = self.load_to_snowflake('GA_SESSIONS', ga_records, extract_date)
#                 total_ga_loaded += ga_loaded
            
#             duration = (datetime.now() - start_time).total_seconds()
            
#             print("\n" + "=" * 50)
#             print("📊 INITIAL LOAD SUMMARY")
#             print("=" * 50)
#             print(f"✅ Daily Visits: {len(daily_records)} fetched, {daily_loaded} loaded")
#             print(f"✅ GA Sessions: {total_ga_loaded} loaded across {len(dates)} days")
#             print(f"⏱️  Duration: {duration:.2f} seconds")
#             print(f"🎯 Batch ID: {self.batch_id}")
            
#         except Exception as e:
#             print(f"❌ Initial load failed: {e}")

# if __name__ == "__main__":
#     loader = InitialDataLoader()
#     loader.run_initial_load()

import snowflake.connector
import requests
import json
from datetime import datetime, timedelta
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

class InitialDataLoader:
    def __init__(self):
        self.base_url = "https://dish-second-course-gateway-2tximoqc.nw.gateway.dev"
        self.api_key = "AIzaSyDMMWBOHgMG1u7P9jX9neaUQHY2vwlBTbM"
        self.headers = {'X-API-Key': self.api_key}
        self.batch_id = f"initial_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def fetch_daily_visits(self, start_date, end_date):
        """Fetch daily visits data with pagination"""
        print(f"📈 Fetching Daily Visits: {start_date} to {end_date}")
        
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
                
                print(f"   Page {page}: {len(records)} records")
                
                if not has_next:
                    break
                    
                page += 1
                
            except Exception as e:
                print(f"❌ Error fetching page {page}: {e}")
                break
        
        print(f"✅ Total Daily Visits fetched: {len(all_records)}")
        return all_records
    
    def fetch_ga_sessions(self, date):
        """Fetch GA sessions data for a specific date"""
        print(f"📊 Fetching GA Sessions for: {date}")
        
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
                
                print(f"   Date {date}, Page {page}: {len(records)} records")
                
                if not has_next:
                    break
                    
                page += 1
                
            except Exception as e:
                print(f"❌ Error fetching GA sessions for {date}, page {page}: {e}")
                break
        
        print(f"✅ Total GA Sessions for {date}: {len(all_records)}")
        return all_records
    
    def load_to_snowflake(self, table_name, records, extract_date):
        """Load records to Snowflake as JSON Variant"""
        print(f"💾 Loading {len(records)} records to {table_name}...")
        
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
            print(f"✅ Successfully loaded {loaded_count} records to {table_name}")
            
            cursor.close()
            conn.close()
            return loaded_count
            
        except Exception as e:
            print(f"❌ Error loading to {table_name}: {e}")
            return 0
    
    def run_initial_load(self):
        """Run initial data load for 2016-08-01 to 2016-08-02"""
        print("🚀 STARTING INITIAL DATA LOAD TO SNOWFLAKE")
        print("=" * 50)
        print(f"Date Range: 2016-08-01 to 2016-08-02")
        print(f"Batch ID: {self.batch_id}")
        print("=" * 50)
        
        start_time = datetime.now()
        
        try:
            # Load Daily Visits for 2 days
            daily_records = self.fetch_daily_visits('2016-08-01', '2016-08-02')
            daily_loaded = self.load_to_snowflake('DAILY_VISITS', daily_records, '2016-08-01')
            
            # Load GA Sessions for each day
            dates = ['20160801', '20160802']
            total_ga_loaded = 0
            
            for date in dates:
                ga_records = self.fetch_ga_sessions(date)
                extract_date = f"{date[:4]}-{date[4:6]}-{date[6:8]}"  # Convert to YYYY-MM-DD
                ga_loaded = self.load_to_snowflake('GA_SESSIONS', ga_records, extract_date)
                total_ga_loaded += ga_loaded
            
            duration = (datetime.now() - start_time).total_seconds()
            
            print("\n" + "=" * 50)
            print("📊 INITIAL LOAD SUMMARY")
            print("=" * 50)
            print(f"✅ Daily Visits: {len(daily_records)} fetched, {daily_loaded} loaded")
            print(f"✅ GA Sessions: {total_ga_loaded} loaded across {len(dates)} days")
            print(f"⏱️  Duration: {duration:.2f} seconds")
            print(f"🎯 Batch ID: {self.batch_id}")
            
        except Exception as e:
            print(f"❌ Initial load failed: {e}")

if __name__ == "__main__":
    loader = InitialDataLoader()
    loader.run_initial_load()