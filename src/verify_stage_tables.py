import snowflake.connector
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

def verify_stage_tables():
    """Verify stage tables and show data samples"""
    print("🔍 Verifying stage tables...")
    
    try:
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        # Check Daily Visits flat
        print("\n📊 DAILY_VISITS_FLAT Structure:")
        cursor.execute("""
            SELECT 
                visit_date,
                total_visits,
                extract_date,
                batch_id
            FROM STAGE.DAILY_VISITS_FLAT
            ORDER BY visit_date
        """)
        for row in cursor.fetchall():
            print(f"   {row}")
        
        # Check GA Sessions flat structure
        print("\n📊 GA_SESSIONS_FLAT Sample Structure:")
        cursor.execute("""
            SELECT 
                visit_id,
                visit_date,
                channel_grouping,
                total_visits,
                device_browser,
                geo_country
            FROM STAGE.GA_SESSIONS_FLAT
            LIMIT 3
        """)
        for row in cursor.fetchall():
            print(f"   Visit: {row[0]}, Date: {row[1]}, Channel: {row[2]}, Visits: {row[3]}, Browser: {row[4]}, Country: {row[5]}")
        
        # Show data distribution
        print("\n📈 Data Distribution:")
        
        # Channel grouping distribution
        cursor.execute("""
            SELECT channel_grouping, COUNT(*) as count
            FROM STAGE.GA_SESSIONS_FLAT
            GROUP BY channel_grouping
            ORDER BY count DESC
        """)
        print("   Channel Grouping:")
        for channel, count in cursor.fetchall():
            print(f"     {channel}: {count}")
        
        # Country distribution
        cursor.execute("""
            SELECT geo_country, COUNT(*) as count
            FROM STAGE.GA_SESSIONS_FLAT
            GROUP BY geo_country
            ORDER BY count DESC
            LIMIT 5
        """)
        print("   Top Countries:")
        for country, count in cursor.fetchall():
            print(f"     {country}: {count}")
        
        cursor.close()
        conn.close()
        print(f"\n✅ Stage tables verified successfully!")
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")

if __name__ == "__main__":
    verify_stage_tables()