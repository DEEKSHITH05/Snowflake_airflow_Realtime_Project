import snowflake.connector
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

def verify_data():
    """Verify data loaded to Snowflake and show samples"""
    print("🔍 Verifying data in Snowflake...")
    
    try:
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        # Check row counts
        print("\n📊 ROW COUNTS:")
        cursor.execute("SELECT COUNT(*) FROM RAW.DAILY_VISITS")
        daily_count = cursor.fetchone()[0]
        print(f"   DAILY_VISITS: {daily_count} rows")
        
        cursor.execute("SELECT COUNT(*) FROM RAW.GA_SESSIONS")
        ga_count = cursor.fetchone()[0]
        print(f"   GA_SESSIONS: {ga_count} rows")
        
        # Show sample data
        print("\n📋 DAILY_VISITS Sample:")
        cursor.execute("""
            SELECT 
                RAW_DATA:visit_date::STRING as visit_date,
                RAW_DATA:total_visits::INTEGER as total_visits,
                EXTRACT_DATE,
                BATCH_ID
            FROM RAW.DAILY_VISITS 
            LIMIT 5
        """)
        for row in cursor.fetchall():
            print(f"   {row}")
        
        print("\n📋 GA_SESSIONS Sample (first record):")
        cursor.execute("""
            SELECT 
                RAW_DATA:visitId::STRING as visit_id,
                RAW_DATA:date::STRING as date,
                RAW_DATA:channelGrouping::STRING as channel,
                RAW_DATA:totals:visits::INTEGER as visits,
                EXTRACT_DATE
            FROM RAW.GA_SESSIONS 
            LIMIT 1
        """)
        row = cursor.fetchone()
        print(f"   Visit ID: {row[0]}")
        print(f"   Date: {row[1]}")
        print(f"   Channel: {row[2]}")
        print(f"   Visits: {row[3]}")
        print(f"   Extract Date: {row[4]}")
        
        # Check stream status
        print("\n🔁 STREAM STATUS:")
        cursor.execute("SELECT COUNT(*) FROM RAW.DAILY_VISITS_STREAM")
        daily_stream = cursor.fetchone()[0]
        print(f"   DAILY_VISITS_STREAM: {daily_stream} changes")
        
        cursor.execute("SELECT COUNT(*) FROM RAW.GA_SESSIONS_STREAM")
        ga_stream = cursor.fetchone()[0]
        print(f"   GA_SESSIONS_STREAM: {ga_stream} changes")
        
        cursor.close()
        conn.close()
        
        print(f"\n✅ Verification completed successfully!")
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")

if __name__ == "__main__":
    verify_data()