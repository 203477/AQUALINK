# config_a.py — Pecera A.  Cópialo a la Pico A con el nombre  config.py
#
# Las dos peceras son iguales por dentro. Solo cambian estas opciones:
#   la A crea el pez la primera vez, sirve el dashboard y dibuja el pez con figuras.

TANK_ID = "A"
CREATE_FISH = True        # la primera vez, el pez nace aqui
SERVE_DASHBOARD = True    # esta pecera sirve la pagina web en el puerto 80
FISH_STYLE = "pixel"      # "pixel" (figuras) o "ascii" (caracteres)
USE_DUAL_CORE = True      # nucleo 1 dibuja, nucleo 0 atiende red y botones
LINK_MODE = "wifi"        # "wifi" o "uart" (Plan B: cable GP0/GP1 cruzado)
TARGET_FPS = 20

# --- Pantalla OLED SSD1306 (I2C0) ---
PIN_SDA = 4
PIN_SCL = 5
OLED_WIDTH = 128
OLED_HEIGHT = 64          # pon 32 si tu OLED es de 128x32 (prueba de las 3 rayas en docs/guia_montaje.md)
I2C_FREQ = 400_000

# --- Botones (una pata al pin, la otra a GND) ---
PIN_BTN_FEED = 2          # alimentar
PIN_BTN_SEND = 3          # enviar el pez / mantener 1 s = pantalla de datos

# --- Sensores y salidas ---
PIN_HALL = 22             # sensor Hall A3144 o reed switch
PIN_LDR = 26              # ADC0, divisor LDR + 10k
PIN_BUZZER = 14           # PWM
PIN_LAMP = 16             # PWM, LED blanco + 220 ohm (luz de la pecera)
PIN_UART_TX = 0           # Plan B
PIN_UART_RX = 1

# --- Ajustes ---
LDR_INVERT = False        # True si de noche marca mucho y de dia poco
NIGHT_BELOW = 25          # % de luz para entrar en modo noche
DAY_ABOVE = 35            # % de luz para volver al modo dia
LAMP_DAY = 80
LAMP_NIGHT = 10
OLED_CONTRAST_DAY = 255   # brillo de la OLED de dia
OLED_CONTRAST_NIGHT = 20  # y de noche
BUZZER_ON = True
BUZZER_ACTIVE = True      # nuestro buzzer es ACTIVO (trae su propio tono)
