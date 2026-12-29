$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$port = '8766'
$url = "http://127.0.0.1:$port"

function Test-Meridian {
    try {
        $html = (Invoke-WebRequest -UseBasicParsing "$url/" -TimeoutSec 2).Content
        return $html -match 'MERIDIAN'
    } catch {
        return $false
    }
}

if (-not (Test-Meridian)) {
    # Stop any legacy NagarLens server occupying port 8766
    Get-NetTCPConnection -LocalPort ([int]$port) -State Listen -ErrorAction SilentlyContinue | ForEach-Object {
        $procId = $_.OwningProcess
        $p = Get-CimInstance Win32_Process -Filter "ProcessId=$procId" -ErrorAction SilentlyContinue
        if ($p -and $p.CommandLine -match 'unified-planning-knowledge-infrastructure\\backend\\server\.py') {
            Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
            Start-Sleep -Milliseconds 400
        }
    }
}

$env:PLANNING_PORT = $port
$env:PLANNING_KNOWLEDGE_DB = Join-Path $root 'data\knowledge.sqlite'
& (Join-Path $root 'open_app.ps1')
