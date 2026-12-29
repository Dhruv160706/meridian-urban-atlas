param([switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$port = if ($env:PLANNING_PORT) { $env:PLANNING_PORT } else { '8775' }
$env:PLANNING_PORT = $port
$env:PLANNING_KNOWLEDGE_DB = Join-Path $root 'data\knowledge.sqlite'
$url = "http://127.0.0.1:$port"
$python = Join-Path $env:ProgramFiles 'ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    $candidate = Get-Command python.exe -ErrorAction SilentlyContinue
    if ($candidate -and $candidate.Source -notmatch '\\WindowsApps\\') { $python = $candidate.Source }
}
function Test-App {
    try {
        $r = Invoke-WebRequest -UseBasicParsing "$url/api/summary" -TimeoutSec 2
        return $r.StatusCode -eq 200
    } catch { return $false }
}
if (-not (Test-App)) {
    if (-not (Test-Path -LiteralPath $python)) {
        Add-Type -AssemblyName System.Windows.Forms
        [System.Windows.Forms.MessageBox]::Show('The app could not find Python on this computer. Please contact the person who set it up.','Planning Knowledge App') | Out-Null
        exit 1
    }
    $serverFile = Join-Path $root 'backend\server.py'
    $quotedServerFile = '"{0}"' -f $serverFile
    Start-Process -FilePath $python -ArgumentList $quotedServerFile -WorkingDirectory $root -WindowStyle Hidden | Out-Null
    $ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 500
        if (Test-App) { $ready = $true; break }
    }
    if (-not $ready) {
        Add-Type -AssemblyName System.Windows.Forms
        [System.Windows.Forms.MessageBox]::Show('The app did not start. Please try again in a moment.','Planning Knowledge App') | Out-Null
        exit 1
    }
}
if (-not $NoBrowser) { Start-Process $url }
