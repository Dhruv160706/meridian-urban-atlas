$ErrorActionPreference = "Stop"
$taskName = "NagarLens-Continuous-Atlas-Refresh"
$projectDir = Split-Path -Parent $PSScriptRoot
$scriptPath = Join-Path $PSScriptRoot "continuous_refresh.py"
$arcgisPython = Join-Path $env:ProgramFiles "ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe"
$python = if (Test-Path -LiteralPath $arcgisPython) { $arcgisPython } else { (Get-Command python.exe).Source }

$action = New-ScheduledTaskAction -Execute $python -Argument "`"$scriptPath`" --trigger schedule" -WorkingDirectory $projectDir
$trigger = New-ScheduledTaskTrigger -Daily -At 8:00AM
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Description "Daily polite public-API refresh for NagarLens Planning Intelligence Atlas (OpenAlex + World Bank India)." -Force
Write-Host "Registered daily refresh task '$taskName' at 08:00 AM local time using $python"
