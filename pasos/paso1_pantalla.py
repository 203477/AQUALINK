# PASO 1 — ¿Funciona la OLED?
# Sube antes a la Pico:  ssd1306.py
# Conecta: VCC->3V3 (pin 36), GND->GND, SDA->GP4 (pin 6), SCL->GP5 (pin 7)
# Ejecuta este archivo desde Thonny (boton verde).
#
# Debes ver: un marco, el texto "OLED OK", un pez de caracteres y un contador
# que avanza del 1 al 10. Al final la pantalla baja y sube el brillo.

from machine import Pin, I2C
import ssd1306
import time

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=100_000)   # lento y seguro para empezar
print("Dispositivos I2C encontrados:", [hex(a) for a in i2c.scan()])

# 128 es el ancho (siempre); 64 es el alto (pon 32 si tu OLED es de las chicas)
oled = ssd1306.SSD1306_I2C(128, 32, i2c)
oled.fill(0)
oled.rect(0, 0, 128, 64, 1)
oled.text("OLED OK", 32, 7, 1)
oled.text("><(((>", 36, 16, 1)
oled.show()
print("PASO 1 OK si ves el marco, el texto y el pez")
time.sleep(2)

for n in range(1, 11):
    oled.fill_rect(20, 44, 90, 10, 0)
    oled.text("contador %d" % n, 22, 22, 1)
    oled.show()
    time.sleep(0.3)

for c in (255, 128, 20, 128, 255):
    oled.contrast(c)                      # asi se atenua en el modo noche
    time.sleep(0.5)
print("Listo. Si el contador avanzo y el brillo cambio, la pantalla sirve.")
