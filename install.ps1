# Jarvis - Offline Edge AI Campus Assistant: one-command installer for Windows 10/11.
#
#   irm https://raw.githubusercontent.com/B0lll0/edge-ai-campus-assistant/main/install.ps1 | iex
#
# Downloads the app, installs what it needs (Python, Ollama, AI models, offline speech) and
# puts a "Jarvis" icon on the Desktop and in the Start menu. Run it again any time to update:
# downloaded models and tools are kept. Needs internet only while installing (~3 GB);
# after that Jarvis runs fully offline.
#
# Options (when running the file directly):
#   powershell -ExecutionPolicy Bypass -File install.ps1 -InstallDir D:\Jarvis -SkipModels

param(
    [string]$InstallDir = (Join-Path $HOME "Jarvis"),
    [switch]$SkipModels,   # skip the Ollama + speech downloads (app files and icon only)
    [switch]$NoLaunch,     # do not open Jarvis at the end
    [switch]$NoShortcut    # do not create the Desktop / Start menu icons
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$Repo = "B0lll0/edge-ai-campus-assistant"
$Branch = "main"
$AppFolder = "University-Agent"                     # the kiosk app inside the repo
$LlmModel = "qwen2.5:1.5b-instruct-q4_K_M"
$EmbedModel = "nomic-embed-text"
$OllamaPort = 11435

function Step($n, $text) { Write-Host "`n[$n/7] $text" -ForegroundColor Cyan }
function Info($text) { Write-Host "      $text" }
function Refresh-Path {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}
function Have-Winget { [bool](Get-Command winget -ErrorAction SilentlyContinue) }

Write-Host "Jarvis installer -> $InstallDir" -ForegroundColor Green

# ---------------------------------------------------------------- 1. app files
Step 1 "Downloading the Jarvis app from github.com/$Repo"
$tmp = Join-Path $env:TEMP ("jarvis-setup-" + [Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force $tmp | Out-Null
$zip = Join-Path $tmp "repo.zip"
Invoke-WebRequest "https://github.com/$Repo/archive/refs/heads/$Branch.zip" -OutFile $zip -UseBasicParsing
Expand-Archive $zip $tmp -Force
$src = Get-ChildItem $tmp -Directory | Where-Object { Test-Path (Join-Path $_.FullName $AppFolder) } | Select-Object -First 1
if (-not $src) { throw "The download does not contain the $AppFolder folder." }
New-Item -ItemType Directory -Force $InstallDir | Out-Null
# Copy the app over any older version; tools\, .venv\ and the Edge profile are not in the zip, so they stay.
Copy-Item (Join-Path $src.FullName "$AppFolder\*") $InstallDir -Recurse -Force
Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
Info "app files are in $InstallDir"

# ---------------------------------------------------------------- 2. Python
Step 2 "Python"
function Find-Python {
    $ErrorActionPreference = "Continue"   # probing versions writes errors that are expected
    $cands = @()
    if (Get-Command py -ErrorAction SilentlyContinue) {
        foreach ($v in "3.12", "3.13", "3.11", "3.14", "3.10") {
            $p = (& py "-$v" -c "import sys; print(sys.executable)" 2>$null)
            if ($LASTEXITCODE -eq 0 -and $p) { $cands += $p.Trim() }
        }
    }
    $cands += Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe", "$env:ProgramFiles\Python3*\python.exe" -ErrorAction SilentlyContinue | ForEach-Object FullName
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notlike "*WindowsApps*") { $cands += $cmd.Source }  # skip the Microsoft Store stub
    foreach ($c in $cands) {
        $ok = & $c -c "import sys; print(int((3,10) <= sys.version_info[:2] <= (3,14)))" 2>$null
        if ($ok -eq "1") { return $c }
    }
    return $null
}
$python = Find-Python
if (-not $python) {
    if (-not (Have-Winget)) { throw "Python 3.10-3.14 is needed. Install it from https://www.python.org/downloads/ and run this again." }
    Info "installing Python 3.12 (winget)"
    winget install -e --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements | Out-Null
    Refresh-Path
    $python = Find-Python
    if (-not $python) { throw "Python was installed but not found. Open a new PowerShell window and run the installer again." }
}
Info "using $python"

# ---------------------------------------------------------------- 3. Python packages
Step 3 "Python packages (Flask, ChromaDB, Piper TTS, ...)"
$venvPy = Join-Path $InstallDir ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPy)) { & $python -m venv (Join-Path $InstallDir ".venv") }
& $venvPy -m pip install --upgrade pip --quiet --disable-pip-version-check
& $venvPy -m pip install -r (Join-Path $InstallDir "requirements.txt") --quiet --disable-pip-version-check
if ($LASTEXITCODE -ne 0) { throw "pip could not install requirements.txt (see the messages above)." }
Info "packages installed in .venv"

# ---------------------------------------------------------------- 4. Ollama
Step 4 "Ollama (runs the AI models locally)"
function Find-Ollama {
    @((Join-Path $env:LOCALAPPDATA "Programs\Ollama\ollama.exe"), (Get-Command ollama -ErrorAction SilentlyContinue).Source) |
        Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
}
$ollama = Find-Ollama
if (-not $ollama) {
    if (Have-Winget) {
        Info "installing Ollama (winget)"
        winget install -e --id Ollama.Ollama --silent --accept-package-agreements --accept-source-agreements | Out-Null
        Refresh-Path
        $ollama = Find-Ollama
    }
    if (-not $ollama) { Write-Warning "Ollama is not installed. Get it from https://ollama.com/download, then run this installer again. (Jarvis still answers prepared questions without it.)" }
}
if ($ollama) { Info "using $ollama" }

# ---------------------------------------------------------------- 5. AI models
Step 5 "AI models: $LlmModel (~1 GB) + $EmbedModel (~0.3 GB)"
if ($SkipModels) { Info "skipped (-SkipModels)" }
elseif ($ollama) {
    $env:OLLAMA_HOST = "127.0.0.1:$OllamaPort"
    $serve = Start-Process $ollama -ArgumentList "serve" -WindowStyle Hidden -PassThru
    try {
        for ($i = 0; $i -lt 30; $i++) {
            try { Invoke-WebRequest "http://127.0.0.1:$OllamaPort/api/version" -UseBasicParsing -TimeoutSec 2 | Out-Null; break } catch { Start-Sleep 1 }
        }
        foreach ($m in $EmbedModel, $LlmModel) {
            Info "ollama pull $m"
            & $ollama pull $m
            if ($LASTEXITCODE -ne 0) { Write-Warning "Could not download $m - run the installer again later." }
        }
    } finally {
        if ($serve -and -not $serve.HasExited) { Stop-Process -Id $serve.Id -Force -ErrorAction SilentlyContinue }
    }
}

# ---------------------------------------------------------------- 6. offline speech
Step 6 "Offline speech: Whisper.cpp (speech-to-text) + Piper voices (~0.7 GB)"
if ($SkipModels) { Info "skipped (-SkipModels)" }
else { & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $InstallDir "scripts\setup_offline_speech.ps1") }

# ---------------------------------------------------------------- 7. Jarvis icon
Step 7 "Jarvis icon on the Desktop and in the Start menu"
$shell = New-Object -ComObject WScript.Shell
$desktop = [Environment]::GetFolderPath("Desktop")
$startMenu = [Environment]::GetFolderPath("Programs")
foreach ($dir in $(if ($NoShortcut) { @() } else { @($desktop, $startMenu) })) {
    $lnk = $shell.CreateShortcut((Join-Path $dir "Jarvis.lnk"))
    $lnk.TargetPath = Join-Path $env:WINDIR "System32\wscript.exe"
    $lnk.Arguments = "`"$(Join-Path $InstallDir 'launcher\Jarvis.vbs')`""
    $lnk.WorkingDirectory = $InstallDir
    $lnk.IconLocation = (Join-Path $InstallDir "launcher\jarvis.ico") + ",0"
    $lnk.Description = "Jarvis - Offline Edge AI Campus Assistant"
    $lnk.Save()
}
if ($NoShortcut) { Info "skipped (-NoShortcut)" } else { Info "created Jarvis.lnk on the Desktop and in the Start menu" }

Write-Host "`nJarvis is installed. Open it with the Jarvis icon (first start takes ~30 s)." -ForegroundColor Green
if (-not $NoLaunch) { Start-Process (Join-Path $env:WINDIR "System32\wscript.exe") "`"$(Join-Path $InstallDir 'launcher\Jarvis.vbs')`"" }
