import snowflake.connector
import os
import sys
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config.snowflake_config import SNOWFLAKE_CONFIG

def monitoring_dashboard():
    """Generate pipeline monitoring dashboard"""
    print("📊 SNOWFLAKE PIPELINE MONITORING DASHBOARD")
    print("=" * 60)
    
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cursor = conn.cursor()
    
    # Data Freshness
    print("\n🕒 DATA FRESHNESS:")
    cursor.execute("""
        SELECT MAX(LOAD_TIMESTAMP) as last_load,
               DATEDIFF(hour, MAX(LOAD_TIMESTAMP), CURRENT_TIMESTAMP()) as hours_ago
        FROM RAW.DAILY_VISITS
    """)
    last_load, hours_ago = cursor.fetchone()
    print(f"   Last Data Load: {last_load} ({hours_ago} hours ago)")
    
    # Data Volume
    print("\n📈 DATA VOLUME:")
    cursor.execute("SELECT COUNT(*) FROM RAW.DAILY_VISITS")
    daily_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM RAW.GA_SESSIONS")
    ga_count = cursor.fetchone()[0]
    print(f"   Daily Visits: {daily_count} records")
    print(f"   GA Sessions: {ga_count:,} records")
    
    # Business Metrics
    print("\n🎯 BUSINESS METRICS:")
    cursor.execute("SELECT SUM(total_daily_visits) FROM MARTS.DAILY_PERFORMANCE_SUMMARY")
    total_visits = cursor.fetchone()[0]
    print(f"   Total Visits: {total_visits:,}")
    
    cursor.execute("SELECT COUNT(DISTINCT geo_country) FROM MARTS.GEOGRAPHIC_PERFORMANCE")
    countries = cursor.fetchone()[0]
    print(f"   Countries Reached: {countries}")
    
    cursor.execute("SELECT COUNT(*) FROM MARTS.DEVICE_PERFORMANCE")
    devices = cursor.fetchone()[0]
    print(f"   Device Types: {devices}")
    
    # Data Quality
    print("\n✅ DATA QUALITY:")
    cursor.execute("SELECT COUNT(*) FROM RAW.DAILY_VISITS WHERE RAW_DATA IS NULL")
    null_daily = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM RAW.GA_SESSIONS WHERE RAW_DATA IS NULL") 
    null_ga = cursor.fetchone()[0]
    print(f"   Null Records: Daily={null_daily}, GA={null_ga}")
    
    cursor.close()
    conn.close()
    
    print(f"\n📋 Generated: {datetime.now()}")
    print("=" * 60)

if __name__ == "__main__":
    monitoring_dashboard()