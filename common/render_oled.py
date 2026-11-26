# render_oled.py — Dibuja la pecera en una OLED SSD1306 de 128x64 (blanco y negro)
#
# Las dos peceras usan este mismo archivo. Solo cambia el estilo del pez:
#   STYLE = "pixel"  -> pez dibujado con figuras (pecera A)
#   STYLE = "ascii"  -> pez de caracteres  ><(((>  (pecera B)
# Así se nota en la demo que el mismo pez se dibuja de dos maneras distintas.

import math
import random
import time
from array import array

ON, OFF = 1, 0


def _layout(h):
    """Medidas de la escena segun el alto real de la pantalla (64 o 32)."""
    if h >= 64:
        return {"bar": 10, "sand": 56, "top": 13, "bottom": 52,
                "fish_rx": 9, "fish_ry": 5, "weeds": [(10, 3), (30, 2), (100, 3), (118, 2)],
                "msg_y": 26, "info_y": 13, "info_step": 10, "info_rows": 5}
    return {"bar": 9, "sand": 29, "top": 11, "bottom": 26,
            "fish_rx": 7, "fish_ry": 3, "weeds": [(8, 2), (118, 2)],
            "msg_y": 11, "info_y": 11, "info_step": 10, "info_rows": 2}


def _short_ip(ip):
    """Solo el ultimo numero de la IP, para que quepa en la pantalla."""
    if not ip:
        return "--"
    return ip.split(".")[-1]


class Scene:
    def __init__(self, oled, style="pixel"):
        self.oled = oled
        self.style = style
        self.W = oled.width
        self.H = oled.height
        self.L = _layout(self.H)
        self.bubbles = []
        self.weeds = self.L["weeds"]
        self._t0 = time.ticks_ms()
        self._next_bubble = 0

    # ---------------------------------------------------------------- pantallas sueltas
    def center(self, s, y, c=ON):
        self.oled.text(s[:16], max(0, (self.W - len(s) * 8) // 2), y, c)

    def boot(self, lines):
        o = self.oled
        o.fill(OFF)
        o.rect(0, 0, self.W, self.H, ON)
        self.center("AQUALINK", 2 if self.H < 64 else 6)
        first, paso, cuantas = (12, 9, 2) if self.H < 64 else (24, 11, 3)
        for i, s in enumerate(lines[:cuantas]):
            self.center(s, first + i * paso)
        o.show()

    def info(self, ui, snap):
        """Pantalla de datos (boton INFO). Cabe justo en 128x64."""
        o = self.oled
        o.fill(OFF)
        o.text("AQUALINK  " + ui.get("tank", "?"), 0, 0, ON)
        o.hline(0, 9, self.W, ON)
        enlace = {"right": "der", "left": "izq"}.get(snap["link_side"], "no")
        if self.L["info_rows"] >= 5:
            rows = [
                "IP %s" % (ui.get("ip") or "sin red"),
                "otra %s" % _short_ip(ui.get("peer_ip")),
                "enlace %s" % enlace,
                "luz %d%% %s" % (ui.get("light", 0), "noche" if snap["night"] else "dia"),
                "envios %d/%d" % (ui.get("ok", 0), ui.get("fail", 0)),
            ]
        else:
            # 128x32: solo caben dos lineas, se juntan los datos
            rows = [
                "IP %s>%s" % (_short_ip(ui.get("ip")), _short_ip(ui.get("peer_ip"))),
                "%s %d%% %d/%d" % (enlace, ui.get("light", 0),
                                   ui.get("ok", 0), ui.get("fail", 0)),
            ]
        for i, linea in enumerate(rows[:self.L["info_rows"]]):
            o.text(linea[:16], 0, self.L["info_y"] + i * self.L["info_step"], ON)
        o.show()

    # ---------------------------------------------------------------- escena
    def draw(self, snap, ui):
        o = self.oled
        t = time.ticks_diff(time.ticks_ms(), self._t0) / 1000
        o.fill(OFF)

        fish = snap["fish"]
        self._top_bar(snap, fish)

        # arena
        sand = self.L["sand"]
        o.hline(0, sand, self.W, ON)
        for x in range(2, self.W, 10):
            o.pixel(x, sand + 3, ON)
            if sand + 5 < self.H:
                o.pixel(x + 4, sand + 5, ON)

        # algas que se mecen
        for k, (bx, n) in enumerate(self.weeds):
            x0, y0 = bx, sand
            for j in range(1, n * 2 + 1):
                x1 = bx + int(math.sin(t * 1.5 + k + j * 0.6) * j * 0.8)
                y1 = sand - j * 4
                o.line(x0, y0, x1, y1, ON)
                x0, y0 = x1, y1

        # flecha hacia la otra pecera
        side = snap["link_side"]
        if side:
            ax = self.W - 3 if side == "right" else 2
            d = 1 if side == "right" else -1
            for k in range(4):
                o.vline(ax - k * d, (self.L["top"] + self.L["bottom"]) // 2 - k, 2 * k + 1, ON)

        # comida
        for (fx, fy) in snap["food"]:
            x = int(fx * self.W)
            y = self.L["top"] + int(fy * (self.L["bottom"] - self.L["top"]))
            o.fill_rect(x - 1, y - 1, 2, 2, ON)

        # pez
        if fish:
            self._fish(fish, t)
        else:
            if self.H >= 64:
                self.center("el pez esta", 26)
                self.center("en la otra", 36)
            else:
                self.center("en la otra", 16)

        # burbujas
        if random.random() < 0.25:
            self.bubbles.append([random.randint(8, self.W - 8), sand - 4])
        alive = []
        for b in self.bubbles:
            b[1] -= 2
            b[0] += random.randint(-1, 1)
            if b[1] > self.L["top"]:
                o.pixel(b[0], b[1], ON)
                o.pixel(b[0] + 1, b[1], ON)
                alive.append(b)
        self.bubbles = alive[-8:]

        # mensaje temporal
        msg = ui.get("msg")
        if msg:
            box = min(self.W, len(msg) * 8 + 6)
            x = (self.W - box) // 2
            my = self.L["msg_y"]
            o.fill_rect(x, my, box, 12, OFF)
            o.rect(x, my, box, 12, ON)
            self.center(msg, my + 2)

        o.show()

    # ---------------------------------------------------------------- partes
    def _top_bar(self, snap, fish):
        o = self.oled
        o.fill_rect(0, 0, self.W, self.L["bar"], ON)
        if fish:
            o.text(fish["name"][:6], 1, 1, OFF)            # texto en negro sobre blanco
            hunger = fish["hunger"]
            bw = 44 if self.W >= 128 else 30
            bx = self.W - 28 - bw
            o.rect(bx, 1, bw, 7, OFF)
            if hunger > 2:
                o.fill_rect(bx + 1, 2, int((bw - 2) * hunger / 100), 5, OFF)
        else:
            o.text("pecera", 1, 1, OFF)
        o.text("<>" if snap["link_side"] else "--", self.W - 17, 1, OFF)
        if snap["night"]:
            o.fill_rect(self.W - 36, 2, 5, 5, OFF)

    def _fish(self, fish, t):
        o = self.oled
        x = int(fish["x"] * self.W)
        y = self.L["top"] + int(fish["y"] * (self.L["bottom"] - self.L["top"]))
        right = fish["right"]
        d = 1 if right else -1
        wag = int(math.sin(t * (3 if fish["asleep"] else 9)) * 2)

        if self.style == "ascii":
            s = "><(((>" if right else "<)))><"
            x0 = max(0, min(self.W - len(s) * 8, x - len(s) * 4))
            o.text(s, x0, y - 4, ON)
        else:
            rx, ry = self.L["fish_rx"], self.L["fish_ry"]
            o.ellipse(x, y, rx, ry, ON, True)              # cuerpo
            tail = [x - rx * d, y, x - (rx + 8) * d, y - ry - 1 + wag, x - (rx + 8) * d, y + ry + 1 + wag]
            o.poly(0, 0, _arr(tail), ON, True)             # cola
            o.poly(0, 0, _arr([x - 2 * d, y - ry + 1, x + 4 * d, y - ry + 1, x, y - ry - 4]), ON, True)
            o.pixel(x + (rx - 4) * d, y - 2, OFF)          # ojo
            o.pixel(x + (rx - 3) * d, y - 2, OFF)

        if fish["asleep"]:
            o.text("z", x + 11 * d, y - 14, ON)
            o.text("Z", x + 16 * d, y - 22, ON)


def _arr(coords):
    """framebuf.poly necesita un array de enteros con signo."""
    return array("h", [int(v) for v in coords])
