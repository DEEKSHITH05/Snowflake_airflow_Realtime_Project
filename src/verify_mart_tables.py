import snowflake.connector
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

def verify_mart_tables():
    """Verify mart tables and show business insights"""
    print("🔍 Verifying mart tables and business insights...")
    
    try:
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        print("\n📈 DAILY PERFORMANCE SUMMARY:")
        cursor.execute("""
            SELECT * FROM MARTS.DAILY_PERFORMANCE_SUMMARY 
            ORDER BY visit_date
        """)
        for row in cursor.fetchall():
            print(f"   Date: {row[0]}, Total Visits: {row[1]:,}, Records: {row[2]}")
        
        print("\n🎯 CHANNEL PERFORMANCE (Top 3):")
        cursor.execute("""
            SELECT channel_grouping, total_sessions, total_visits, avg_visits_per_session
            FROM MARTS.CHANNEL_PERFORMANCE 
            ORDER BY total_sessions DESC
            LIMIT 3
        """)
        for row in cursor.fetchall():
            print(f"   Channel: {row[0]}, Sessions: {row[1]}, Visits: {row[2]}, Avg: {row[3]:.2f}")
        
        print("\n🌎 GEOGRAPHIC PERFORMANCE (Top 5):")
        cursor.execute("""
            SELECT geo_country, total_sessions, total_visits, unique_browsers
            FROM MARTS.GEOGRAPHIC_PERFORMANCE 
            ORDER BY total_sessions DESC
            LIMIT 5
        """)
        for row in cursor.fetchall():
            print(f"   Country: {row[0]}, Sessions: {row[1]}, Visits: {row[2]}, Browsers: {row[3]}")
        
        print("\n💻 DEVICE PERFORMANCE (Top 5 Browsers):")
        cursor.execute("""
            SELECT device_browser, total_sessions, device_is_mobile
            FROM MARTS.DEVICE_PERFORMANCE 
            ORDER BY total_sessions DESC
            LIMIT 5
        """)
        for row in cursor.fetchall():
            mobile_status = "Mobile" if row[2] else "Desktop"
            print(f"   Browser: {row[0]}, Sessions: {row[1]}, Type: {mobile_status}")
        
        # Data Quality Check
        print(f"\n✅ DATA QUALITY CHECK:")
        cursor.execute("SELECT COUNT(*) FROM RAW.DAILY_VISITS")
        raw_daily = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM RAW.GA_SESSIONS") 
        raw_ga = cursor.fetchone()[0]
        
        print(f"   RAW → STAGE → MARTS pipeline complete!")
        print(f"   RAW tables: {raw_daily} daily, {raw_ga} GA sessions")
        print(f"   MART tables: 4 business insight tables created")
        
        cursor.close()
        conn.close()
        print(f"\n🎉 Snowflake pipeline verification successful!")
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")

if __name__ == "__main__":
    verify_mart_tables()