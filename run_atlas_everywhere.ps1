<#
  Atlas · Run Everywhere (All-in-One Free Launcher)
  - Starts Atlas locally on http://127.0.0.1:8766 (standalone desktop app window)
  - Shares it on your Wi-Fi for phones/tablets/Mac/Linux (http://<LAN-IP>:8766)
  - Opens a FREE public HTTPS link via Cloudflare Quick Tunnel (no account needed!)
    so ANY device anywhere in the world (Android, iOS, Windows, macOS, Linux) can
    open and install Atlas immediately as an app.
#>
$ErrorActionPreference = "Stop"
$base = "D:\Data\Spatial\outputs\nagar-lens-antigravity-build-20261130-0140"
Set-Location $base

# 1. Pick Python
$py = "C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe"
if (-not (Test-Path $py)) { $py = (Get-Command python -ErrorAction Stop).Source }

# 2. Clear any old server on port 8766
Get-NetTCPConnection -LocalPort 8766 -State Listen -ErrorAction SilentlyContinue |
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
Start-Sleep -Milliseconds 600

# 3. Start Atlas on 0.0.0.0:8766 (reachable locally + LAN + tunnel)
$env:PLANNING_HOST = "0.0.0.0"
$env:PLANNING_PORT = "8766"
$env:PLANNING_KNOWLEDGE_DB = "$base\data\knowledge.sqlite"
$srv = Start-Process -FilePath $py -ArgumentList "backend\server.py" -WorkingDirectory $base -PassThru -WindowStyle Hidden

# Wait until healthy
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
  try {
    $r = Invoke-WebRequest -Uri "http://127.0.0.1:8766/api/health" -TimeoutSec 2 -UseBasicParsing
    if ($r.StatusCode -eq 200) { $ready = $true; break }
  } catch {}
  Start-Sleep -Milliseconds 500
}
if (-not $ready) { throw "Atlas server did not start on port 8766." }

# 4. Find LAN IP for same-Wi-Fi devices
$lanIp = (Get-NetIPAddress -AddressFamily IPv4 |
  Where-Object { $_.IPAddress -notlike "127.*" -and $_.IPAddress -notlike "169.254.*" -and $_.PrefixOrigin -ne "WellKnown" } |
  Select-Object -First 1 -ExpandProperty IPAddress)

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  ATLAS IS LIVE (Desktop + LAN + Worldwide HTTPS)" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  This PC:       http://127.0.0.1:8766" -ForegroundColor Green
if ($lanIp) {
  Write-Host "  Same Wi-Fi:    http://${lanIp}:8766" -ForegroundColor Green
}

# 5. Open standalone Desktop App window (Edge or Chrome --app mode)
$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
if (-not (Test-Path $edge)) { $edge = "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe" }
$chrome = "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
if (Test-Path $edge) {
  Start-Process -FilePath $edge -ArgumentList "--app=http://127.0.0.1:8766/"
} elseif (Test-Path $chrome) {
  Start-Process -FilePath $chrome -ArgumentList "--app=http://127.0.0.1:8766/"
} else {
  Start-Process "http://127.0.0.1:8766/"
}

# 6. Start FREE worldwide HTTPS tunnel via official Cloudflare Tunnel (no account!)
$cfDir = Join-Path $base "tools"
$cfExe = Join-Path $cfDir "cloudflared.exe"
$cmdCf = Get-Command cloudflared -ErrorAction SilentlyContinue
if ($cmdCf) {
  $cfExe = $cmdCf.Source
} elseif (-not (Test-Path $cfExe)) {
  Write-Host "  Downloading free Cloudflare Tunnel (one-time)..." -ForegroundColor Yellow
  New-Item -ItemType Directory -Force -Path $cfDir | Out-Null
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  Invoke-WebRequest -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" -OutFile $cfExe -UseBasicParsing
}

Write-Host ""
Write-Host "  Starting FREE worldwide HTTPS link (look for *.trycloudflare.com below):" -ForegroundColor Yellow
Write-Host "  - On Android (Chrome): open the URL -> menu -> Install app" -ForegroundColor Gray
Write-Host "  - On iPhone/iPad (Safari): open the URL -> Share -> Add to Home Screen" -ForegroundColor Gray
Write-Host "  - On Mac/Linux/Windows: open the URL -> Install icon in address bar" -ForegroundColor Gray
Write-Host "  - For APK/AAB: paste the *.trycloudflare.com URL into https://www.pwabuilder.com" -ForegroundColor Gray
Write-Host "  Press Ctrl+C to stop both the tunnel and Atlas server." -ForegroundColor Gray
Write-Host ""

try {
  & $cfExe tunnel --url http://127.0.0.1:8766 --no-autoupdate
} finally {
  if ($srv -and -not $srv.HasExited) { Stop-Process -Id $srv.Id -Force -ErrorAction SilentlyContinue }
  Write-Host "Atlas stopped." -ForegroundColor DarkGray
}
