#!/usr/bin/env bash
# deploy.sh — Copia el código a una Pico con mpremote.
#   Uso:   ./scripts/deploy.sh a            (pecera A, detecta el puerto solo)
#          ./scripts/deploy.sh b /dev/tty.usbmodem1101
# Requisitos: pip install mpremote   y   MicroPython instalado en la Pico 2 W.
set -e
cd "$(dirname "$0")/.."
TANK="${1:-}"
PORT="${2:-auto}"
if [[ "$TANK" != "a" && "$TANK" != "b" ]]; then
  echo "Uso: $0 a|b [puerto]"; exit 1
fi
if [[ ! -f secrets.py ]]; then
  echo "Falta secrets.py en la raíz del repo."
  echo "Cópialo de common/secrets_template.py y escribe tu Wi-Fi."; exit 1
fi
MP="mpremote connect $PORT"
$MP fs cp common/fish.py common/sensors.py common/link.py common/tank.py \
          common/web.py common/ssd1306.py common/render_oled.py secrets.py :
$MP fs cp "tank/config_${TANK}.py" :config.py
if [[ "$TANK" == "a" ]]; then
  $MP fs cp tank/www/index.html :index.html
fi
$MP fs cp tank/main.py :main.py
echo "Listo. Reiniciando la Pico..."
$MP reset
