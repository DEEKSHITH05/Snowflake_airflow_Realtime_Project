# Setup Windows Task Scheduler for Snowflake Pipeline

$TaskName = "Snowflake Daily Pipeline"
$ScriptPath = "C:\Users\91968\Documents\ETL_Project\DISH_SNOWFLAKE_PIPELINE\deploy\daily_pipeline_task.bat"
$WorkingDirectory = "C:\Users\91968\Documents\ETL_Project\DISH_SNOWFLAKE_PIPELINE"

# Create scheduled task
$Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$ScriptPath`"" -WorkingDirectory $WorkingDirectory
$Trigger = New-ScheduledTaskTrigger -Daily -At "2:00 AM"
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
$Principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest

# Register the task
Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Principal $Principal -Description "Automated daily Snowflake data pipeline execution"

Write-Host "✅ Scheduled task created successfully!"
Write-Host "Task Name: $TaskName"
Write-Host "Runs Daily at: 2:00 AM"
Write-Host "Script: $ScriptPath"