# test_logic.py — Pruebas en la PC (Python 3) de la lógica del pez y del protocolo.
# No necesitan la Pico:   python3 tests/test_logic.py
#
# Simula dos peceras unidas por un "cable" en memoria y comprueba que el pez viaja
# de A a B y de regreso, que nunca se duplica y que no se pierde si falla el envío.

import os
import sys
import time
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "common"))

# --- MicroPython tiene time.ticks_ms(); en la PC lo imitamos con un reloj virtual ---
_clock = [0]
time.ticks_ms = lambda: _clock[0]
time.ticks_diff = lambda a, b: a - b
time.ticks_add = lambda a, b: a + b

from fish import Aquarium, Fish, valid_name, MARGIN   # noqa: E402
from tank import TankBrain                             # noqa: E402
from web import parse_query                            # noqa: E402
import link as link_mod                                # noqa: E402


class FakeLink:
    """Imita link.Link pero entregando los mensajes directo a la otra pecera."""
    def __init__(self, brain):
        self.brain = brain
        self.other = None
        self.peer = {}
        self.up = True
        self.peer_ip = "fake"

    def peer_alive(self):
        return self.up

    def refresh(self):
        self.peer = dict(self.other.brain.status(), id=self.other.brain.id)

    def send(self, msg, timeout_s=2.5):
        if not self.up:
            return None
        b = self.other.brain
        if msg["t"] == "FISH":
            ok, why = b.on_fish(msg)
            return {"t": "ACK", "seq": msg["seq"]} if ok else {"t": "NACK", "why": why}
        return b.on_cmd(msg)


def make_pair():
    a = TankBrain("A", Aquarium("A"))
    b = TankBrain("B", Aquarium("B"))
    la, lb = FakeLink(a), FakeLink(b)
    la.other, lb.other = lb, la
    a.attach(la)
    b.attach(lb)
    return a, b, la, lb


def step(a, b, la, lb, seconds, dt=0.05, until=None):
    for _ in range(int(seconds / dt)):
        if until and until():
            return True
        _clock[0] += int(dt * 1000)
        la.refresh()
        lb.refresh()
        a.update_link()
        b.update_link()
        a.handle_events(a.aq.update(dt))
        b.handle_events(b.aq.update(dt))
        fishes = (a.aq.fish is not None) + (b.aq.fish is not None)
        assert fishes <= 1, "¡pez duplicado!"
        assert fishes == 1, "¡pez perdido!"
    return until() if until else True


def test_names():
    assert valid_name("Nemo") and valid_name("Pez2")
    assert not valid_name("") and not valid_name("Nombre muy largo") and not valid_name("a b")
    print("ok  nombres")


def test_query():
    q = parse_query("value=Nemo&x=1%2B2&vacio")
    assert q == {"value": "Nemo", "x": "1+2", "vacio": ""}, q
    assert link_mod._broadcast_addr("192.168.43.20", "255.255.255.0") == "192.168.43.255"
    print("ok  parse_query y broadcast")


def test_bounce_without_link():
    a, b, la, lb = make_pair()
    a.aq.fish = Fish()
    la.up = lb.up = False
    step(a, b, la, lb, 30)
    assert a.aq.fish is not None and b.aq.fish is None
    assert MARGIN - 0.01 <= a.aq.fish.x <= 1 - MARGIN + 0.01
    print("ok  sin enlace el pez rebota y se queda")


def test_transfer_roundtrip():
    a, b, la, lb = make_pair()
    a.aq.fish = Fish("Nemo")
    a.hall = True                       # B está pegada a la DERECHA de A
    step(a, b, la, lb, 0.1)
    assert a.aq.link_side == "right" and b.aq.link_side == "left", (a.aq.link_side, b.aq.link_side)

    assert a.local_cmd("send")[0]
    step(a, b, la, lb, 15, until=lambda: b.aq.fish is not None)
    assert a.aq.fish is None and b.aq.fish is not None, "el pez no llegó a B"
    f = b.aq.fish
    assert f.name == "Nemo" and f.gen == 1
    print("ok  A -> B   (entra por la izquierda, gen=%d)" % f.gen)

    assert b.local_cmd("send")[0]
    step(a, b, la, lb, 15, until=lambda: a.aq.fish is not None)
    assert a.aq.fish is not None and b.aq.fish is None, "el pez no regresó a A"
    assert a.aq.fish.gen == 2
    print("ok  B -> A   (gen=%d)  ok/fallos A=%d/%d B=%d/%d" % (
        a.aq.fish.gen, a.transfers_ok, a.transfers_failed, b.transfers_ok, b.transfers_failed))

    # juntas un buen rato: el pez cruza solo varias veces, sin perderse ni duplicarse
    step(a, b, la, lb, 300)
    total = a.transfers_ok + b.transfers_ok
    print("ok  5 min juntas: %d cruces solos, sin pérdidas ni duplicados" % total)


def test_failed_send_keeps_fish():
    a, b, la, lb = make_pair()
    a.aq.fish = Fish()
    a.hall = True
    step(a, b, la, lb, 0.1)
    a.aq.request_send()
    la.send = lambda msg, timeout_s=2.5: None      # la red se cae justo al enviar
    step(a, b, la, lb, 15)
    assert a.aq.fish is not None and b.aq.fish is None
    assert a.transfers_failed >= 1
    print("ok  si el envío falla, el pez se queda (fallos=%d)" % a.transfers_failed)


def test_duplicate_resolution():
    a, b, la, lb = make_pair()
    a.aq.fish = Fish()
    a.aq.fish.gen = 3
    b.aq.fish = Fish()  # (estado imposible a propósito: dos peces tras un reinicio)
    b.aq.fish.gen = 5
    a.aq.save = b.aq.save = lambda path="fish.json": True
    la.refresh()
    lb.refresh()
    a.resolve_conflict()
    b.resolve_conflict()
    assert a.aq.fish is None and b.aq.fish is not None
    print("ok  pez duplicado tras reinicio: se queda el de mayor gen")


def test_feeding_and_hunger():
    aq = Aquarium("A")
    aq.fish = Fish()
    aq.fish.hunger = 80
    aq.drop_food(aq.fish.x)
    ate = False
    for _ in range(400):
        if "eat" in aq.update(0.05):
            ate = True
            break
    assert ate and aq.fish.hunger <= 50.5, aq.fish.hunger
    print("ok  el pez busca la comida y baja su hambre")


def test_web_cmd_remote():
    a, b, la, lb = make_pair()
    b.aq.fish = Fish("Dory")
    la.refresh()
    code, body = a.cmd_anywhere("name", "Bruce")
    assert code == 200 and b.aq.fish.name == "Bruce", (code, body)
    code, body = a.cmd_anywhere("name", "mal nombre!")
    assert code == 400
    code, body = a.cmd_anywhere("send")
    assert code == 409                       # no están juntas
    print("ok  órdenes web llegan a la pecera donde está el pez (200/400/409)")


if __name__ == "__main__":
    random.seed(7)
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    test_names()
    test_query()
    test_bounce_without_link()
    test_transfer_roundtrip()
    test_failed_send_keeps_fish()
    test_duplicate_resolution()
    test_feeding_and_hunger()
    test_web_cmd_remote()
    for f in ("fish.json",):
        if os.path.exists(f):
            os.remove(f)
    print("\nTodas las pruebas pasaron.")
