import snowflake.connector
from datetime import datetime, timedelta
import logging

class DataQualityChecker:
    def __init__(self, conn):
        self.conn = conn
        self.checks_passed = 0
        self.checks_failed = 0
    
    def check_record_counts(self):
        """Check if record counts flow correctly between layers"""
        logging.info("🔍 Running Record Count Checks...")
        
        queries = {
            "raw_to_stage": """
                SELECT 
                    (SELECT COUNT(*) FROM RAW_GA_SESSIONS) as raw_count,
                    (SELECT COUNT(*) FROM STAGE_GA_SESSIONS) as stage_count
            """,
            "stage_to_mart": """
                SELECT 
                    (SELECT COUNT(DISTINCT session_id) FROM STAGE_GA_SESSIONS) as stage_sessions,
                    (SELECT COUNT(DISTINCT session_id) FROM MART_DAILY_PERFORMANCE) as mart_sessions
            """
        }
        
        # Execute checks
        for check_name, query in queries.items():
            result = self.execute_query(query)
            if result:
                raw_count, stage_count = result[0]
                if raw_count == stage_count:
                    logging.info(f"✅ {check_name}: Counts match - Raw: {raw_count}, Stage: {stage_count}")
                    self.checks_passed += 1
                else:
                    logging.error(f"❌ {check_name}: Counts mismatch - Raw: {raw_count}, Stage: {stage_count}")
                    self.checks_failed += 1
    
    def check_null_values(self):
        """Check for unexpected null values in critical columns"""
        logging.info("🔍 Checking for Null Values...")
        
        critical_columns = {
            "STAGE_GA_SESSIONS": ["session_id", "visit_date", "channel"],
            "MART_DAILY_PERFORMANCE": ["date", "total_visits"]
        }
        
        for table, columns in critical_columns.items():
            for column in columns:
                query = f"SELECT COUNT(*) FROM {table} WHERE {column} IS NULL"
                result = self.execute_query(query)
                if result and result[0][0] == 0:
                    logging.info(f"✅ {table}.{column}: No null values")
                    self.checks_passed += 1
                else:
                    logging.warning(f"⚠️ {table}.{column}: {result[0][0]} null values found")
                    self.checks_failed += 1
    
    def check_data_freshness(self):
        """Ensure data is up-to-date"""
        logging.info("🔍 Checking Data Freshness...")
        
        query = """
            SELECT MAX(visit_date) as latest_date 
            FROM STAGE_GA_SESSIONS
        """
        result = self.execute_query(query)
        
        if result:
            latest_date = result[0][0]
            today = datetime.now().date()
            data_age = (today - latest_date).days
            
            if data_age <= 2:  # Data should be no more than 2 days old
                logging.info(f"✅ Data Freshness: Latest data from {latest_date} ({data_age} days ago)")
                self.checks_passed += 1
            else:
                logging.error(f"❌ Data Freshness: Data is {data_age} days old - latest: {latest_date}")
                self.checks_failed += 1
    
    def execute_query(self, query):
        """Helper method to execute Snowflake queries"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(query)
            result = cursor.fetchall()
            cursor.close()
            return result
        except Exception as e:
            logging.error(f"Query failed: {e}")
            return None
    
    def run_all_checks(self):
        """Execute all data quality checks"""
        logging.info("🚀 Starting Comprehensive Data Quality Checks...")
        
        self.check_record_counts()
        self.check_null_values()
        self.check_data_freshness()
        
        # Summary
        logging.info(f"\n📊 DATA QUALITY SUMMARY:")
        logging.info(f"   ✅ Checks Passed: {self.checks_passed}")
        logging.info(f"   ❌ Checks Failed: {self.checks_failed}")
        logging.info(f"   📈 Success Rate: {(self.checks_passed/(self.checks_passed + self.checks_failed))*100:.1f}%")
        
        return self.checks_failed == 0

# Usage function
def run_data_quality_checks():
    """Main function to run data quality checks"""
    try:
        # Initialize Snowflake connection (you'll need to add your credentials)
        conn = snowflake.connector.connect(
            user='your_username',
            password='your_password',
            account='your_account',
            warehouse='your_warehouse',
            database='your_database',
            schema='your_schema'
        )
        
        checker = DataQualityChecker(conn)
        success = checker.run_all_checks()
        
        conn.close()
        return success
        
    except Exception as e:
        logging.error(f"Data quality check failed: {e}")
        return False