@echo off
echo Running Daily Snowflake Pipeline...
echo ==================================

REM Change to project directory
cd C:\Users\91968\Documents\ETL_Project\DISH_SNOWFLAKE_PIPELINE

REM Activate virtual environment
call snowflake_env\Scripts\activate.bat

REM Run incremental load for today's data
python src\incremental_data_load.py

REM Refresh the entire pipeline
python src\production_pipeline.py

REM Log completion
echo Daily pipeline completed at %date% %time% >> pipeline_daily.log

echo Daily pipeline execution completed!
pause