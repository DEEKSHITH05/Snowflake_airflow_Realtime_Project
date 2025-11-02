import snowflake.connector
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

def create_mart_tables():
    """Create mart tables with business transformations"""
    print("🏗️ Creating mart tables with business logic...")
    
    try:
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        # Read and execute SQL file
        sql_path = os.path.join(os.path.dirname(__file__), '..', 'sql', 'create_mart_tables.sql')
        
        with open(sql_path, 'r') as file:
            sql_commands = file.read()
        
        # Execute commands
        commands = []
        current_command = ""
        
        for line in sql_commands.split('\n'):
            line = line.strip()
            if line and not line.startswith('--'):
                current_command += " " + line
                if line.endswith(';'):
                    commands.append(current_command.strip())
                    current_command = ""
        
        if current_command.strip():
            commands.append(current_command.strip())
        
        print(f"Executing {len(commands)} commands...")
        
        for i, command in enumerate(commands):
            if command and not command.startswith('SELECT'):  # Skip verification for now
                print(f"  Command {i+1}: {command[:60]}...")
                cursor.execute(command)
        
        print("✅ Mart tables created successfully!")
        
        # Verify mart tables
        print("\n📊 Mart Table Verification:")
        cursor.execute("SHOW TABLES IN SCHEMA MARTS")
        mart_tables = [table[1] for table in cursor.fetchall()]
        print(f"   Tables in MARTS: {mart_tables}")
        
        # Show sample from each mart
        for table in mart_tables:
            cursor.execute(f"SELECT COUNT(*) FROM MARTS.{table}")
            count = cursor.fetchone()[0]
            print(f"   {table}: {count} rows")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Mart table creation failed: {e}")
        return False

if __name__ == "__main__":
    create_mart_tables()