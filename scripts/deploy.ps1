# deploy.ps1 — Igual que deploy.sh pero para Windows (PowerShell)
#   Uso:  .\scripts\deploy.ps1 a        o   .\scripts\deploy.ps1 b COM5
param([Parameter(Mandatory=$true)][ValidateSet("a","b")]$Tank, $Port = "auto")
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path secrets.py)) { Write-Host "Falta secrets.py (copialo de common/secrets_template.py)"; exit 1 }
$common = "common/fish.py","common/sensors.py","common/link.py","common/tank.py","common/web.py","common/ssd1306.py","common/render_oled.py"
mpremote connect $Port fs cp @common secrets.py :
mpremote connect $Port fs cp "tank/config_$Tank.py" :config.py
if ($Tank -eq "a") { mpremote connect $Port fs cp tank/www/index.html :index.html }
mpremote connect $Port fs cp tank/main.py :main.py
mpremote connect $Port reset
