import snowflake.connector
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

def debug_sql_execution():
    """Debug SQL execution step by step"""
    print("🔍 Debugging SQL execution...")
    
    try:
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        # Read the SQL file
        sql_path = os.path.join(os.path.dirname(__file__), '..', 'sql', 'create_stage_tables.sql')
        
        with open(sql_path, 'r') as file:
            sql_content = file.read()
        
        # Better command splitting - handle multi-line statements
        commands = []
        current_command = ""
        
        for line in sql_content.split('\n'):
            line = line.strip()
            if line and not line.startswith('--'):  # Skip comments
                current_command += " " + line
                if line.endswith(';'):
                    commands.append(current_command.strip())
                    current_command = ""
        
        # Add any remaining command
        if current_command.strip():
            commands.append(current_command.strip())
        
        print(f"📄 Found {len(commands)} commands to execute")
        
        # Execute each command
        for i, command in enumerate(commands):
            print(f"\n🔧 Command {i+1}: {command[:80]}...")
            try:
                cursor.execute(command)
                if command.upper().startswith('SELECT'):
                    result = cursor.fetchall()
                    print(f"   📊 Result: {result}")
                else:
                    print(f"   ✅ Executed successfully")
            except Exception as e:
                print(f"   ❌ Error: {e}")
        
        # Check final state
        print(f"\n📊 Final state - Tables in STAGE:")
        cursor.execute("SHOW TABLES IN SCHEMA STAGE")
        tables = cursor.fetchall()
        for table in tables:
            print(f"   - {table[1]}")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Debug failed: {e}")

if __name__ == "__main__":
    debug_sql_execution()