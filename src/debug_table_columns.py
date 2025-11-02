import snowflake.connector
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config.snowflake_config import SNOWFLAKE_CONFIG

def debug_table_columns():
    """Debug table columns to fix the reference issue"""
    print("🔍 Debugging table columns...")
    
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cursor = conn.cursor()
    
    print("\n📋 STAGE.GA_SESSIONS_FLAT Columns:")
    cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns 
        WHERE table_schema = 'STAGE' 
        AND table_name = 'GA_SESSIONS_FLAT'
        ORDER BY ordinal_position
    """)
    for col_name, data_type in cursor.fetchall():
        print(f"   {col_name}: {data_type}")
    
    print("\n📋 MARTS.CHANNEL_PERFORMANCE Columns:")
    cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns 
        WHERE table_schema = 'MARTS' 
        AND table_name = 'CHANNEL_PERFORMANCE'
        ORDER BY ordinal_position
    """)
    for col_name, data_type in cursor.fetchall():
        print(f"   {col_name}: {data_type}")
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    debug_table_columns()