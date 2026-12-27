"""Adaptadores de programas previos al estudio. No se redistribuyen sus tablas."""
from hashlib import sha256
from itertools import product
from pathlib import Path
from urllib.request import urlopen

from external_suite import cases, witnesses
from tools.machine import Machine

REV = "896a32029b6cfe861ada2501cedb83910b16f525"
BASE = f"https://raw.githubusercontent.com/awmorp/turing/{REV}/machines/"
HASHES = {
    "palindrome2": "48f453b30ff8c64ac8225237f4996e02df53e1643a6d2a4eed80ebef4048a509",
    "concatenate": "f772f74393ece6f396ac54a4346ed584f986ee2646511ae08cf353029f9bcd3c"
}
CACHE = Path(__file__).resolve().parents[1] / "run" / "morphett"
BOUND = 32


def read(name):
    path = CACHE / (name + ".txt")
    if path.is_file():
        data = path.read_bytes()
    else:
        with urlopen(BASE + path.name, timeout=25) as response:
            data = response.read(10000)
    if sha256(data).hexdigest() != HASHES[name]:
        raise ValueError("La tabla no coincide con la revisión fijada")
    if not path.exists():
        CACHE.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    return data.decode("utf8")


def translate(name):
    # Subconjunto del formato de Morphett que utilizan estas dos tablas.
    table = {}
    states = {"0": None}
    for line in read(name).splitlines():
        fields = line.split(";")[0].split()
        if not fields:
            continue
        q, a, b, d, t = fields
        assert q != "*" and t != "*" and (q, a) not in table
        assert a in ("0", "1", "x", "_", "*") and b in ("0", "1", "x", "_", "*")
        table[q, a] = b, d, t
        states[q] = states[t] = None
    symbols = dict(zip("01x_", "01XB"))
    rules = []
    for q in states:
        for a, x in symbols.items():
            action = table.get((q, a), table.get((q, "*")))
            if action is not None:
                b, d, t = action
                rules.append((q, x, x if b == "*" else symbols[b],
                              {"l": "L", "r": "R", "*": "S"}[d], t))
    # halt-reject no tiene reglas y no es final. La comprobación sin regla
    # produce REJECT sin añadir un movimiento lógico.
    finals = tuple(q for q in states if q in ("halt", "halt-accept"))
    assert len(finals) == 1
    return Machine(tuple(states), "0", finals, tuple(rules))


def entries():
    yield from cases()
    pal, cat = translate("palindrome2"), translate("concatenate")
    for size in range(5):
        for chars in product("01", repeat=size):
            w = "".join(chars)
            yield "pal_" + (w or "empty"), pal, w
    for i, j, k in product((1, 2, 3), (1, 2), (1, 2, 3)):
        yield f"cat_{i}{j}{k}", cat, "1"*i + "0"*j + "1"*k


def reference(m, w, bound=BOUND):
    """Cinta densa bidireccional con margen suficiente para toda la ejecución acotada."""
    m.validate(w)
    tape = ["B"] * bound + list(w) + ["B"] * (bound + 1)
    origin = cursor = bound
    q, history = m.start, ""
    width = max(1, (len(m.states)-1).bit_length())
    for step in range(bound+1):
        cells = ",".join(f"{i-origin}:{a}" for i, a in enumerate(tape) if a != "B")
        state = bin(m.states.index(q))[2:].zfill(width)
        tail = (state, str(cursor-origin), cells, history)
        if q in m.finals:
            yield (str(step), "ACCEPT", *tail)
            return
        yield (str(step), "READY", *tail)
        if step == bound:
            return
        for src, a, b, d, t in m.rules:
            if src == q and a == tape[cursor]:
                tape[cursor] = b
                cursor += "LSR".index(d) - 1
                q = t
                history += d
                break
        else:
            yield (str(step), "REJECT", *tail)
            return


def check_task(key, m, w):
    last = list(reference(m, w, 256))[-1]
    steps, outcome, _, _, cells, _ = last
    assert outcome != "READY", key
    if key.startswith("bb"):
        witness = witnesses()[key]
        assert (outcome, int(steps), cells.count(":1")) == (
            "ACCEPT", witness["steps"], witness["ones"]), key
    elif key.startswith("pal_"):
        # Los dos desacuerdos de base se documentaron antes de las mutaciones.
        differs = (outcome == "ACCEPT") != (w == w[::-1])
        assert differs == (w in ("0010", "1011")), key
    else:
        i, j, k = map(int, key[4:])
        expected = "X"*i + "0"*j + "1"*(i+k)
        assert outcome == "ACCEPT" and cells == ",".join(
            f"{n}:{a}" for n, a in enumerate(expected)), (key, last)
    return int(steps)


def prepared():
    rows = list(entries())
    assert len(rows) == len(set(k for k, _, _ in rows)) == 83
    assert len(set(m for _, m, _ in rows)) == 36
    for key, m, w in rows:
        steps = check_task(key, m, w)
        yield key, m, w, steps, list(reference(m, w))


if __name__ == "__main__":
    from collections import Counter
    print(Counter((k.split("_")[0], ref[-1][1]) for k, _, _, _, ref in prepared()))
