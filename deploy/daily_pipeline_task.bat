@echo off
echo ===============================================
echo  DAILY SNOWFLAKE PIPELINE - %date% %time%
echo ===============================================

REM Change to project directory
cd /d "C:\Users\91968\Documents\ETL_Project\DISH_SNOWFLAKE_PIPELINE"

REM Activate virtual environment
call snowflake_env\Scripts\activate.bat

echo Starting incremental data load...
python src\incremental_data_load.py

echo Refreshing pipeline...
python src\production_pipeline.py

echo Generating daily report...
python src\monitoring_dashboard.py

REM Log completion
echo SUCCESS: Pipeline completed at %date% %time% >> logs\daily_execution.log
echo ===============================================
echo DAILY PIPELINE COMPLETED SUCCESSFULLY
echo ===============================================

pause