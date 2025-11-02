# import snowflake.connector
# from config.snowflake_config import SNOWFLAKE_CONFIG
# import os

# def setup_database():
#     """Setup Snowflake database, schemas, and tables"""
#     print("🏗️ Setting up Snowflake database structure...")
    
#     try:
#         # Create connection
#         conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
#         cursor = conn.cursor()
        
#         # Read and execute SQL file
#         sql_path = os.path.join(os.path.dirname(__file__), '..', 'sql', 'setup_database.sql')
        
#         with open(sql_path, 'r') as file:
#             sql_commands = file.read()
        
#         # Execute each command separately
#         commands = sql_commands.split(';')
#         for command in commands:
#             command = command.strip()
#             if command:
#                 print(f"Executing: {command[:50]}...")
#                 cursor.execute(command)
        
#         print("✅ Database setup completed successfully!")
        
#         # Verify tables were created
#         cursor.execute("SHOW TABLES IN SCHEMA RAW")
#         tables = cursor.fetchall()
#         print(f"📊 Tables in RAW schema: {[table[1] for table in tables]}")
        
#         cursor.execute("SHOW STREAMS IN SCHEMA RAW")
#         streams = cursor.fetchall()
#         print(f"🔁 Streams in RAW schema: {[stream[1] for stream in streams]}")
        
#         cursor.close()
#         conn.close()
#         return True
        
#     except Exception as e:
#         print(f"❌ Database setup failed: {e}")
#         return False

# if __name__ == "__main__":
#     setup_database()

import snowflake.connector
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

def setup_database():
    """Setup Snowflake database, schemas, and tables"""
    print("🏗️ Setting up Snowflake database structure...")
    
    try:
        # Create connection
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        # Read and execute SQL file
        sql_path = os.path.join(os.path.dirname(__file__), '..', 'sql', 'setup_database.sql')
        
        with open(sql_path, 'r') as file:
            sql_commands = file.read()
        
        # Execute each command separately
        commands = sql_commands.split(';')
        for command in commands:
            command = command.strip()
            if command:
                print(f"Executing: {command[:50]}...")
                cursor.execute(command)
        
        print("✅ Database setup completed successfully!")
        
        # Verify tables were created
        cursor.execute("SHOW TABLES IN SCHEMA RAW")
        tables = cursor.fetchall()
        print(f"📊 Tables in RAW schema: {[table[1] for table in tables]}")
        
        cursor.execute("SHOW STREAMS IN SCHEMA RAW")
        streams = cursor.fetchall()
        print(f"🔁 Streams in RAW schema: {[stream[1] for stream in streams]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

if __name__ == "__main__":
    setup_database()