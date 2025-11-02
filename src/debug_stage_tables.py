import snowflake.connector
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

def debug_stage():
    """Debug stage table creation"""
    print("🔍 Debugging stage table creation...")
    
    try:
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        # Check if schemas exist
        print("\n📁 Checking schemas:")
        cursor.execute("SHOW SCHEMAS IN DATABASE DISH_ANALYTICS")
        schemas = [schema[1] for schema in cursor.fetchall()]
        print(f"   Available schemas: {schemas}")
        
        # Check if STAGE schema exists and has tables
        if 'STAGE' in schemas:
            print("\n📊 Checking tables in STAGE schema:")
            cursor.execute("SHOW TABLES IN SCHEMA STAGE")
            stage_tables = [table[1] for table in cursor.fetchall()]
            print(f"   Tables in STAGE: {stage_tables}")
        else:
            print("❌ STAGE schema doesn't exist!")
        
        # Check RAW tables
        print("\n📊 Checking RAW tables:")
        cursor.execute("SHOW TABLES IN SCHEMA RAW")
        raw_tables = [table[1] for table in cursor.fetchall()]
        print(f"   Tables in RAW: {raw_tables}")
        
        # Test simple table creation
        print("\n🧪 Testing simple table creation...")
        try:
            cursor.execute("""
                CREATE OR REPLACE TABLE STAGE.TEST_TABLE (
                    id INTEGER,
                    name STRING
                )
            """)
            print("✅ Simple table creation works!")
            
            cursor.execute("DROP TABLE STAGE.TEST_TABLE")
            print("✅ Test table cleaned up!")
            
        except Exception as e:
            print(f"❌ Simple table creation failed: {e}")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Debug failed: {e}")

if __name__ == "__main__":
    debug_stage()