# import os
# from dotenv import load_dotenv

# load_dotenv('.env')

# SNOWFLAKE_CONFIG = {
#     'account': os.getenv('SNOWFLAKE_ACCOUNT'),
#     'user': os.getenv('SNOWFLAKE_USER'),
#     'password': os.getenv('SNOWFLAKE_PASSWORD'),
#     'warehouse': os.getenv('SNOWFLAKE_WAREHOUSE'),
#     'database': os.getenv('SNOWFLAKE_DATABASE'),
#     'schema': os.getenv('SNOWFLAKE_SCHEMA'),
#     'role': os.getenv('SNOWFLAKE_ROLE')
# }

import os
from dotenv import load_dotenv

# Load from the correct path - go up one level from config folder
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

SNOWFLAKE_CONFIG = {
    'account': os.getenv('SNOWFLAKE_ACCOUNT'),
    'user': os.getenv('SNOWFLAKE_USER'),
    'password': os.getenv('SNOWFLAKE_PASSWORD'),
    'warehouse': os.getenv('SNOWFLAKE_WAREHOUSE'),
    'database': os.getenv('SNOWFLAKE_DATABASE'),
    'schema': os.getenv('SNOWFLAKE_SCHEMA'),
    'role': os.getenv('SNOWFLAKE_ROLE')
}

# Debug print to verify loading
if __name__ == "__main__":
    print("🔍 Config loaded:")
    for key, value in SNOWFLAKE_CONFIG.items():
        print(f"  {key}: {value if key != 'password' else '***'}")