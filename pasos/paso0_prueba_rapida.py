# PASO 0 — Prueba rápida al conectar una Pico por primera vez
#
# Este archivo NO necesita ningún otro: pégalo en Thonny y dale al botón verde.
# Sirve para saber, en 10 segundos, si la Pico y la OLED están bien.
#
# Conexión mínima: OLED VCC->3V3 (pin 36), GND->GND (pin 38),
#                       SDA->GP4 (pin 6), SCL->GP5 (pin 7)
#
# Qué debes ver:
#   - En la consola: "I2C: ['0x3c']"  (si sale [] la OLED no está conectada)
#   - En la pantalla: un marco, "AQUALINK OK" y un pez nadando de lado a lado
#   - El LED verde de la Pico parpadeando

from machine import Pin, I2C
import framebuf
import time

# ---------------- driver mínimo de la OLED (el completo está en common/ssd1306.py)
class OLED(framebuf.FrameBuffer):
    def __init__(self, i2c, addr=0x3C, w=128, h=64):
        self.i2c, self.addr, self.width, self.height = i2c, addr, w, h
        self.pages = h // 8
        self.buffer = bytearray(self.pages * w)
        super().__init__(self.buffer, w, h, framebuf.MONO_VLSB)
        for cmd in (0xAE, 0x20, 0x00, 0x40, 0xA1, 0xA8, h - 1, 0xC8, 0xD3, 0x00,
                    0xDA, 0x02 if h == 32 else 0x12, 0xD5, 0x80, 0xD9, 0xF1,
                    0xDB, 0x30, 0x81, 0xFF, 0xA4, 0xA6, 0x8D, 0x14, 0xAF):
            self.cmd(cmd)
        self.fill(0)
        self.show()

    def cmd(self, c):
        self.i2c.writeto(self.addr, bytearray([0x80, c]))

    def show(self):
        for c in (0x21, 0, self.width - 1, 0x22, 0, self.pages - 1):
            self.cmd(c)
        self.i2c.writevto(self.addr, [b"\x40", self.buffer])


# ---------------- la prueba
led = Pin("LED", Pin.OUT)
i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=100_000)

encontrados = i2c.scan()
print("I2C:", [hex(a) for a in encontrados])
if not encontrados:
    print("No veo la OLED. Revisa los 4 cables; SDA y SCL se confunden facil.")
    raise SystemExit

oled = OLED(i2c, encontrados[0])
print("Pantalla lista. Si ves el pez nadando, la Pico y la OLED estan bien.")

x, paso = 20, 3
for n in range(80):
    oled.fill(0)
    oled.rect(0, 0, 128, 64, 1)
    oled.text("AQUALINK OK", 20, 6, 1)
    oled.hline(4, 56, 120, 1)                       # la arena
    oled.ellipse(x, 34, 9, 5, 1, True)              # cuerpo del pez
    oled.text("><" if paso > 0 else "<>", x - 24 if paso > 0 else x + 10, 30, 1)
    oled.show()
    led.toggle()
    x += paso
    if x > 108 or x < 20:
        paso = -paso
    time.sleep(0.05)

oled.fill(0)
oled.text("Listo!", 40, 28, 1)
oled.show()
print("PASO 0 terminado sin errores.")
