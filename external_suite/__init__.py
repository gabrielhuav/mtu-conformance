"""Programas de Busy Beaver sobre cinta vacía. Solo se importan tablas de texto."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

from tools.machine import Machine

REVISION = "094686459c7b46fc7e374dd7bad5ca8a0ecced60"
SOURCE = f"https://raw.githubusercontent.com/sligocki/busy-beaver/{REVISION}/Machines/bb/"
CACHE = Path(__file__).resolve().parent / ".cache"
# Tabla, tamaño en bytes, filas, máximo tiempo de parada y SHA-256 de los bytes originales.
FILES = {
    2: ("2x2.txt", 345, 15, 6, "ad35a510f64d495e0df109e0c655ba10c64b35a737ad2b06bd7eceb6b675d746"),
    3: ("3x2.txt", 41574, 1379, 21, "03edab5e7783f0ef31bdd4430c7d830e63dfe946aa6e68c6a344ff79413d3cae"),
}


def checked(n, data):
    filename, size, _, _, checksum = FILES[n]
    if len(data) != size or sha256(data).hexdigest() != checksum:
        raise ValueError(f"Contenido inesperado en {filename}. Revisar su origen y finales de línea.")
    return data.decode("ascii")


def source_text(n):
    filename, size, *_ = FILES[n]
    path = CACHE / filename
    if path.exists():
        return checked(n, path.read_bytes())
    with urlopen(SOURCE + filename, timeout=25) as response:
        data = response.read(size + 1)
    text = checked(n, data)
    CACHE.mkdir(exist_ok=True)
    with NamedTemporaryFile(dir=CACHE, delete=False) as tmp:
        tmp.write(data)
    Path(tmp.name).replace(path)
    return text


def canonical(n, code):
    """Adapta una tabla completa. El cero de la fuente denota el blanco B."""
    rows = code.split("_")
    if len(rows) != n or not all(re.fullmatch(r"(?:[01][LR][A-Z]){2}", row) for row in rows):
        raise ValueError("Tabla incompleta o inválida")
    names = {chr(65+i): f"q{i}" for i in range(n)}
    names["Z"] = "H"
    rules = []
    for i, row in enumerate(rows):
        for j, read in enumerate("B1"):
            write, move, target = row[3*j:3*j+3]
            if target not in names:
                raise ValueError("Destino desconocido")
            rules.append((f"q{i}", read, "B" if write == "0" else "1", move, names[target]))
    m = Machine(tuple(names.values()), "q0", ("H",), tuple(rules))
    m.validate("")
    return m


def replay(m, bound=32):
    """Comprobador de los dos testigos publicados, independiente del límite de Machine.direct."""
    # Sólo se representan las posiciones que contienen una marca.
    tape = set()
    state, head = m.start, 0
    rules = {(q, read): (write, move, target) for q, read, write, move, target in m.rules}
    for step in range(bound + 1):
        if state in m.finals:
            return step, len(tape)
        if step == bound:
            break
        write, move, state = rules[state, "1" if head in tape else "B"]
        if write == "1":
            tape.add(head)
        else:
            tape.discard(head)
        head += 1 if move == "R" else -1
    raise ValueError(f"Sin parada demostrada en {bound} pasos")


@lru_cache(maxsize=1)
def _records():
    results = []
    for n, (_, _, total, maximum, _) in FILES.items():
        rows = [line.split() for line in source_text(n).splitlines()]
        if len(rows) != total or max(int(r[2]) for r in rows) != maximum:
            raise ValueError("Metadatos incompatibles con la edición fijada")
        for line, (code, verdict, steps, ones) in enumerate(rows, 1):
            steps, ones = int(steps), int(ones)
            # Regla definida sobre los metadatos publicados. Sin observar al detector.
            if verdict != "Halt" or "---" in code or 3 * steps < 2 * maximum:
                continue
            machine = canonical(n, code)
            tag = f"bb{n}_{line:04d}"
            if replay(machine) != (steps, ones):
                raise ValueError("No se reprodujeron los testigos publicados de " + tag)
            results.append((tag, machine, n, line, steps, ones))
    if len(set(row[1] for row in results)) != 34:
        raise ValueError("La selección debe incluir 34 programas distintos")
    return tuple(results)


def cases():
    """Genera (id, Machine, palabra) en orden de tabla y número de línea."""
    for tag, machine, *_ in _records():
        yield tag, machine, ""


def witnesses():
    """Número de pasos y marcas publicados para cada identificador de caso."""
    return {tag: dict(steps=steps, ones=ones, line=line, states=n)
            for tag, _, n, line, steps, ones in _records()}
