import snowflake.connector
import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

def create_stage_tables():
    """Create stage tables with flattened data"""
    print("🏗️ Creating stage tables with flattened data...")
    
    try:
        conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
        cursor = conn.cursor()
        
        # Read and execute SQL file
        sql_path = os.path.join(os.path.dirname(__file__), '..', 'sql', 'create_stage_tables.sql')
        
        with open(sql_path, 'r') as file:
            sql_commands = file.read()
        
        # Execute each command separately (skip verification for now)
        commands = sql_commands.split(';')
        for command in commands:
            command = command.strip()
            if command and not command.startswith('--') and not command.startswith('SELECT'):
                print(f"Executing: {command[:60]}...")
                cursor.execute(command)
        
        print("✅ Stage tables created successfully!")
        
        # Now verify by checking if tables exist
        print("\n🔍 Verifying table creation...")
        cursor.execute("SHOW TABLES IN SCHEMA STAGE")
        stage_tables = [table[1] for table in cursor.fetchall()]
        print(f"📊 Tables in STAGE schema: {stage_tables}")
        
        # Check row counts for created tables
        if 'DAILY_VISITS_FLAT' in stage_tables:
            cursor.execute("SELECT COUNT(*) FROM STAGE.DAILY_VISITS_FLAT")
            daily_count = cursor.fetchone()[0]
            print(f"✅ DAILY_VISITS_FLAT: {daily_count} rows")
        
        if 'GA_SESSIONS_FLAT' in stage_tables:
            cursor.execute("SELECT COUNT(*) FROM STAGE.GA_SESSIONS_FLAT")
            ga_count = cursor.fetchone()[0]
            print(f"✅ GA_SESSIONS_FLAT: {ga_count} rows")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Stage table creation failed: {e}")
        return False

if __name__ == "__main__":
    create_stage_tables()