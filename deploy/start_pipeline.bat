@echo off
echo 🚀 Starting Snowflake Production Pipeline...
echo ==========================================

REM Activate virtual environment
call ..\snowflake_env\Scripts\activate.bat

REM Run production pipeline
python ..\src\production_pipeline.py

REM Check exit code
if %errorlevel% equ 0 (
    echo ✅ Pipeline completed successfully!
) else (
    echo ❌ Pipeline failed with error code %errorlevel%
)

pause