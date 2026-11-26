# Diagramas de Wokwi (guía visual de conexiones)

Las dos peceras se cablean igual, así que `pecera_a` y `pecera_b` son el mismo circuito: solo cambia el título.

| Carpeta | Qué muestra | Piezas |
|---------|-------------|--------|
| `pecera_a/diagram.json` | Pico 2 W + OLED + 2 botones + sensor Hall + LDR + buzzer + LED | 19 |
| `pecera_b/diagram.json` | Lo mismo, con el título de la pecera B | 19 |
| `plan_b_uart/diagram.json` | Las dos Pico unidas por el cable UART cruzado (solo visual) | 6 |

## Cómo abrirlos (los pasos importan)

1. Abre **exactamente** este enlace: <https://wokwi.com/projects/new/micropython-pi-pico-2w>
2. Haz clic en la pestaña **diagram.json**.
3. Selecciona todo el contenido (Ctrl+A o Cmd+A) y **bórralo**.
4. Pega el contenido del archivo de esta carpeta.
5. **Arrastra el lienzo** con el ratón para ver todas las piezas: al pegar, Wokwi no ajusta la vista sola.

> **El paso 1 no es opcional.** El proyecto tiene que crearse como **Pico 2 W**. Si lo creas como Pico normal
> y pegas estos diagramas, Wokwi deja el lienzo **completamente en blanco y sin ningún mensaje de error**,
> porque la pieza `board-pi-pico-2w` no existe en un proyecto de RP2040.

## La OLED sí se simula

A diferencia de las pantallas del video original, **Wokwi sí tiene la SSD1306**. Eso significa que pueden
ver el pez nadando en la simulación, sin hardware:

1. Carga el diagrama de una pecera.
2. En la pestaña del editor, crea los archivos `ssd1306.py` y `render_oled.py` y pega el contenido de
   `common/`. MicroPython no trae el driver de la OLED incluido, hay que subirlo.
3. Pega en `main.py` el código que quieras probar.

Para solo comprobar el cableado basta con `pasos/paso2_entradas.py` en `main.py`: el sensor Hall es un
interruptor deslizante y ponerlo en una posición equivale a acercar el imán.

## Equivalencias simulación ↔ realidad

| En Wokwi | En físico | Nota |
|----------|-----------|------|
| `board-ssd1306` | OLED SSD1306 128×64 I2C | Mismos pines: VCC, GND, SDA, SCL. Responde en `0x3c`, igual que la real. |
| `wokwi-slide-switch` "hall" | Sensor Hall A3144 (o reed switch) | Cerrado = imán cerca. El A3144 real va a **VBUS** (5 V), GND y OUT→GP22. |
| `wokwi-photoresistor-sensor` | LDR + resistencia de 10 kΩ | El módulo de Wokwi da menos voltaje con más luz, al revés que el divisor real: en la simulación la lectura sale invertida. |

## Si al pegar se queda en blanco

Wokwi no avisa cuando un diagrama tiene un error: simplemente no dibuja nada. Dos causas conocidas:

1. **El proyecto no es de Pico 2 W.** Vuelve al paso 1.
2. **Un `fontSize` escrito como número.** Tiene que ir entre comillas (`"fontSize": "14"`, no `"fontSize": 14`).
   Un solo número así tumba el diagrama completo. Estos archivos ya están corregidos.

Los tres diagramas se probaron pegándolos en un proyecto nuevo de Pico 2 W: dibujan todas sus piezas, y
corriendo la simulación la Pico encuentra la OLED en el bus I2C.

Para conectar en físico sigue [docs/conexiones.md](../docs/conexiones.md) (tablas con número de pin y color de cable).
