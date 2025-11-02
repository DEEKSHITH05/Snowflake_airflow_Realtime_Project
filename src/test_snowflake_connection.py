# import snowflake.connector
# from config.snowflake_config import SNOWFLAKE_CONFIG

# def test_snowflake_connection():
#     """Test connection to Snowflake"""
#     print("🔌 Testing Snowflake connection...")
    
#     try:
#         # Create connection
#         conn = snowflake.connector.connect(
#             account=SNOWFLAKE_CONFIG['account'],
#             user=SNOWFLAKE_CONFIG['user'],
#             password=SNOWFLAKE_CONFIG['password'],
#             warehouse=SNOWFLAKE_CONFIG['warehouse'],
#             database=SNOWFLAKE_CONFIG['database'],
#             schema=SNOWFLAKE_CONFIG['schema'],
#             role=SNOWFLAKE_CONFIG['role']
#         )
        
#         # Test query
#         cursor = conn.cursor()
#         cursor.execute("SELECT CURRENT_VERSION()")
#         version = cursor.fetchone()[0]
        
#         print(f"✅ Snowflake connected successfully!")
#         print(f"📊 Snowflake version: {version}")
#         print(f"🏠 Database: {SNOWFLAKE_CONFIG['database']}")
#         print(f"📁 Schema: {SNOWFLAKE_CONFIG['schema']}")
        
#         cursor.close()
#         conn.close()
#         return True
        
#     except Exception as e:
#         print(f"❌ Snowflake connection failed: {e}")
#         return False

# if __name__ == "__main__":
#     test_snowflake_connection()


import snowflake.connector
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

def test_snowflake_connection():
    """Test connection to Snowflake"""
    print("🔌 Testing Snowflake connection...")
    
    try:
        # Create connection
        conn = snowflake.connector.connect(
            account=SNOWFLAKE_CONFIG['account'],
            user=SNOWFLAKE_CONFIG['user'],
            password=SNOWFLAKE_CONFIG['password'],
            warehouse=SNOWFLAKE_CONFIG['warehouse'],
            database=SNOWFLAKE_CONFIG['database'],
            schema=SNOWFLAKE_CONFIG['schema'],
            role=SNOWFLAKE_CONFIG['role']
        )
        
        # Test query
        cursor = conn.cursor()
        cursor.execute("SELECT CURRENT_VERSION()")
        version = cursor.fetchone()[0]
        
        print(f"✅ Snowflake connected successfully!")
        print(f"📊 Snowflake version: {version}")
        print(f"🏠 Database: {SNOWFLAKE_CONFIG['database']}")
        print(f"📁 Schema: {SNOWFLAKE_CONFIG['schema']}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Snowflake connection failed: {e}")
        return False

if __name__ == "__main__":
    test_snowflake_connection()