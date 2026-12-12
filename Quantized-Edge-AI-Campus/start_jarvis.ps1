# Launch Quantized Edge AI Campus server (binds 0.0.0.0:5050 for both browser + ESP32-S3 LAN nodes)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
Remove-Item Env:HTTP_PROXY, Env:HTTPS_PROXY, Env:http_proxy, Env:https_proxy -ErrorAction SilentlyContinue
$env:OLLAMA_HOST = '127.0.0.1:11435'
$env:HOST = '0.0.0.0'
$env:PORT = '5051'
$env:PYTHONIOENCODING = 'utf-8'

$py = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $py)) {
  $py = 'E:\5th THE LAST DANCE\GRAD\University-Agent\.venv\Scripts\python.exe'
}
Write-Host "Starting Quantized Edge AI Campus on http://0.0.0.0:5051 (LAN + ESP32-S3 ready)..."
& $py (Join-Path $root 'app.py')
