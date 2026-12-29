$ErrorActionPreference = "Stop"
$arcgisPython = Join-Path $env:ProgramFiles "ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe"
$python = $null
if (Test-Path -LiteralPath $arcgisPython) {
    $python = $arcgisPython
} else {
    $candidate = Get-Command python.exe -ErrorAction SilentlyContinue
    if ($candidate -and $candidate.Source -notmatch "\\WindowsApps\\") {
        $python = $candidate.Source
    }
}
if (-not $python) {
    throw "Python 3.11+ was not found. Install Python or use ArcGIS Pro's Python environment."
}
Write-Host "Starting the local Planning Knowledge app with $python"
if (-not $env:PLANNING_PORT) { $env:PLANNING_PORT = "8775" }
$env:PLANNING_KNOWLEDGE_DB = Join-Path $PSScriptRoot "data\knowledge.sqlite"
& $python (Join-Path $PSScriptRoot "backend\server.py")
