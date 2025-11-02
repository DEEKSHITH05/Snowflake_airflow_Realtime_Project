import os
import sys

# Add config to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.snowflake_config import SNOWFLAKE_CONFIG

print("🔍 Debugging Snowflake Configuration:")
print(f"Account: {SNOWFLAKE_CONFIG['account']}")
print(f"User: {SNOWFLAKE_CONFIG['user']}")
print(f"Password: {'*' * len(SNOWFLAKE_CONFIG['password']) if SNOWFLAKE_CONFIG['password'] else 'EMPTY'}")
print(f"Warehouse: {SNOWFLAKE_CONFIG['warehouse']}")
print(f"Database: {SNOWFLAKE_CONFIG['database']}")
print(f"Schema: {SNOWFLAKE_CONFIG['schema']}")
print(f"Role: {SNOWFLAKE_CONFIG['role']}")

# Check if .env file exists
env_path = os.path.join(os.path.dirname(__file__), '..', 'config', '.env')
print(f"\n📁 .env file exists: {os.path.exists(env_path)}")