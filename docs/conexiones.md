# Conexiones físicas paso a paso

**Las dos peceras se cablean exactamente igual.** Arma una, pruébala con `pasos/paso2_entradas.py`,
y repite la misma receta en la otra.

> Guía visual: abre `wokwi/pecera_a/diagram.json` en Wokwi (ver [wokwi/README.md](../wokwi/README.md)).
> Los colores de cable de esta guía son los mismos que en el diagrama.

## Antes de empezar

- **Desconecta el USB** antes de mover cables.
- Los números de pin físico se cuentan así: con el USB hacia arriba, el pin 1 es el de arriba a la
  izquierda (GP0) y el pin 40 es el de arriba a la derecha (VBUS). Lo más seguro es voltear la Pico:
  abajo vienen impresos los nombres (`GP22`, `3V3`, `GND`…). Guíate por los nombres, no por contar patitas.
- Hay 8 pines GND repartidos (3, 8, 13, 18, 23, 28, 33, 38). Si un GND de la tabla te queda incómodo,
  usa cualquier otro: son todos el mismo.

## Tabla de conexiones (igual para la pecera A y la B)

| # | Componente | Pata del componente | Pin de la Pico (n.º) | Cable |
|---|------------|---------------------|----------------------|-------|
| 1 | **OLED SSD1306** | VCC | **3V3(OUT)** (36) | rojo |
| 2 | | GND | GND (38) | negro |
| 3 | | SDA | **GP4** (6) | verde |
| 4 | | SCL | **GP5** (7) | amarillo |
| 5 | **Botón FEED** | una pata | **GP2** (4) | verde |
| 6 | | pata opuesta | GND (3) | negro |
| 7 | **Botón SEND** | una pata | **GP3** (5) | verde |
| 8 | | pata opuesta | GND (3) | negro |
| 9 | **Módulo Hall MH-Sensor-Series** (4 pines: VCC GND D0 A0) | **VCC** | **3V3(OUT)** (36) | rojo |
| 10 | | **GND** | GND (38) | negro |
| 11 | | **D0** | **GP22** (29) | morado |
| 11b | | **A0** | *sin conectar* | — |
| 12 | **Fotorresistencia (LDR)** | una pata | **3V3(OUT)** (36) | rojo |
| 13 | | otra pata | **GP26** (31) | naranja |
| 14 | **Resistencia 10 kΩ** | de **GP26** (31) | a **AGND** (33) | negro |
| 15 | **Resistencia 100 Ω** | de **GP14** (19) | a la pata **+** del buzzer | azul |
| 16 | **Buzzer pasivo** | pata **−** | GND (18) | negro |
| 17 | **Resistencia 220 Ω** | de **GP16** (21) | al **ánodo** (pata larga) del LED | blanco |
| 18 | **LED blanco** | **cátodo** (pata corta) | GND (23) | negro |
| 19 | **Imán de neodimio** | — | pegado en el borde **izquierdo** de la carcasa | — |
| — | El sensor Hall | — | pegado por dentro en el borde **derecho** | — |

**Notas**

- **El módulo Hall va a 3V3, no a VBUS.** La salida D0 sale al mismo voltaje con el que alimentes el
  módulo, y los GPIO de la Pico **no toleran 5 V**. Con 3V3 es seguro conectar D0 directo a GP22.
- Prueba rápida sin código: con solo VCC y GND prende el LED de encendido; al acercar el imán al domo
  negro prende el segundo LED. Si no prende con ninguna cara, **voltea el imán** (el 3144 es unipolar,
  solo responde a un polo).
- Si el módulo enciende pero nunca detecta el imán a 3V3, tu chip pide 4.5 V. Solo en ese caso
  aliméntalo con **VBUS (40)** y baja la salida con un divisor: `D0 → 10 kΩ → GP22` y
  `GP22 → 10 kΩ → GND`. Nunca metas D0 a 5 V directo al GPIO.
- Si en vez del módulo usas un **A3144 pelón** (3 patas), ese sí va a VBUS: 1 VCC → VBUS (40),
  2 GND → GND (28), 3 OUT → GP22 (29). Su salida es de colector abierto, así que con el pull-up
  interno de la Pico nunca sube de 3.3 V y es seguro.
- Alternativa más simple al Hall: un **reed switch** entre GP22 y GND. No necesita alimentación y el
  código funciona igual.
- Si usas un **módulo** LDR de 3 o 4 pines (con AO/DO), conecta AO a GP26, VCC a 3V3 y GND a GND, y pon
  `LDR_INVERT = True` en `config.py`.
- La OLED solo necesita 3.3 V. **No la conectes a VBUS.**
- **Buzzer pasivo o activo:** el pasivo no suena solo, necesita que la Pico le mande la frecuencia, y por eso
  cada aviso tiene su melodía. El activo trae su propio oscilador y solo hace un tono fijo. Si el tuyo es activo,
  pon `BUZZER_ACTIVE = True` en `config.py`: los avisos se seguirán distinguiendo por el ritmo. Para saber cuál
  tienes, míralo por abajo: el pasivo deja ver el circuito verde; el activo está sellado, casi siempre con una
  etiqueta y una marca de **+**. En este proyecto usamos **activo**, así que las dos `config.py` ya traen
  `BUZZER_ACTIVE = True`. Con el buzzer activo cada aviso tiene su propio ritmo:

  | Aviso | Suena así |
  |-------|-----------|
  | Enlace detectado (imán) | un blip muy corto |
  | El pez comió | un blip corto |
  | Pez enviado | dos blips |
  | Llegó el pez | tres blips |
  | Hambre | dos pitidos largos |
  | Error de envío | un pitido largo |
- El LED blanco es la "luz de la pecera": se atenúa de noche por PWM. Colócalo apuntando a la OLED.

## ¿Por qué imán a la izquierda y sensor a la derecha en las DOS peceras?

Así el enlace funciona en cualquier orden:

```
  [ imán | PECERA A | Hall ] [ imán | PECERA B | Hall ]   -> el Hall de A ve el imán de B: B está a la derecha de A
  [ imán | PECERA B | Hall ] [ imán | PECERA A | Hall ]   -> el Hall de B ve el imán de A: A está a la derecha de B
```

Cada pecera avisa en su mensaje `HELLO` si su sensor está activo, y así ambas saben de qué lado está la otra.

## Plan B — cable UART entre peceras

| Pecera A | | Pecera B |
|----------|---|----------|
| GP0 (TX, pin 1) | → | GP1 (RX, pin 2) |
| GP1 (RX, pin 2) | ← | GP0 (TX, pin 1) |
| GND (pin 3) | — | GND (pin 3) |

En ambos `config.py`: `LINK_MODE = "uart"`. Si el Wi-Fi no conecta al arrancar, el código cambia solo a UART.

## Alimentación

Cada pecera con su cable USB a un power bank o cargador de 5 V. Para la demo, mejor dos power banks:
así las peceras se pueden mover y juntar libremente.
