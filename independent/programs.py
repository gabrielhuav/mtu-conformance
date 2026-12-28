"""Lectura de tablas externas fijadas y controles de operaciones sobre cinta."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import product
from pathlib import Path
import re
from urllib.parse import quote
from urllib.request import urlopen
from xml.etree import ElementTree as ET

from replication.programs import reference
from tools.machine import Machine

HERE = Path(__file__).resolve().parent
ORIGINS = {
    "Massaioli": "fbbdev/turing/3a223046b257668d361780622c81f5a0a88cef9f/examples/",
    "Robertson": "Robetron/Turing-Machines-JFLAP/4e4174775e311a3229af32cf8b67fc9bbb24226f/",
}
FILES = {
    "inc": "binaryIncr.txt", "dup": "unaryDup.txt", "add": "Unary Addition.jff",
    "sub": "Unary Subtraction.jff", "rev": "Reversal.jff",
    "ins": "Insert a Symbol.jff", "del": "Delete a Symbol.jff",
}
HASHES = {file: digest for digest, file in re.findall(
    r"^([0-9a-f]{64})  (.+)$", (HERE / "plan.md").read_text(encoding="utf-8"), re.M)}
BOUND = 64


def collection(key):
    return "Massaioli" if FILES[key].endswith(".txt") else "Robertson"


def read(key, local=None):
    filename = FILES[key]
    if local is None:
        url = "https://raw.githubusercontent.com/" + ORIGINS[collection(key)] + quote(filename)
        with urlopen(url, timeout=30) as response:
            data = response.read(10_000)
    else:
        data = (local / filename).read_bytes()
    if sha256(data).hexdigest() != HASHES[filename]:
        raise ValueError(f"Huella discordante en {filename}. Se omite el experimento.")
    return data.decode("utf8")


def parse_text(text):
    init, blank, *lines = [s.split() for s in text.splitlines() if s.strip()]
    assert init[0] == "init" and len(init) == 2 and blank == ["blank", "*"]
    names, rules = {init[1]: None}, []
    symbols = {"*": "B", "0": "0", "1": "1"}
    for q, x, y, d, dest in lines:
        names[q] = names[dest] = None
        rules.append((q, symbols[x], symbols[y], d, dest))
    return Machine(tuple(names), init[1], ("halt",), tuple(rules))


def parse_jff(text):
    root = ET.fromstring(text)
    assert root.findtext("type") == "turing" and root.findtext("tapes", "1") == "1"
    graph = root.find("automaton")
    states, initial, finals, rules = {}, [], [], []
    for block in graph.findall("block"):
        tag, key = block.findtext("tag"), block.attrib["id"]
        child = graph.find(tag)
        assert key not in states and child is not None and len(child) == 0
        states[key] = block.attrib["name"]
        if block.find("initial") is not None:
            initial.append(states[key])
        if block.find("final") is not None:
            finals.append(states[key])
    assert len(initial) == len(finals) == 1 and not graph.findall("state")
    symbols = {"": "B", "a": "0", "b": "1", "1": "1", "+": "X", "-": "X", "x": "X"}
    used = set()
    for t in graph.findall("transition"):
        q, dest = states[t.findtext("from")], states[t.findtext("to")]
        x, y = t.findtext("read"), t.findtext("write")
        used.update((x, y))
        rules.append((q, symbols[x], symbols[y], t.findtext("move"), dest))
    assert len({symbols[x] for x in used}) == len(used)
    return Machine(tuple(states.values()), initial[0], tuple(finals), tuple(rules))


def programs(local=None):
    assert set(HASHES) == set(FILES.values())
    with ThreadPoolExecutor(max_workers=4) as pool:
        texts = pool.map(lambda name: read(name, local), FILES)
        tables = {k: (parse_text(s) if collection(k) == "Massaioli" else parse_jff(s))
                  for k, s in zip(FILES, texts, strict=True)}
    for m in tables.values():
        m.validate("")
    return tables


def tasks(key):
    """Entrada, salida y posición inicial de la salida. El blanco no cuenta como dato."""
    if key == "dup":
        for n in range(1, 5):
            yield "1"*n, "1"*(2*n), n+1
    elif key == "add":
        for i, j in product(range(1, 4), repeat=2):
            yield "1"*i+"X"+"1"*j, "1"*(i+j), 1
    elif key == "sub":
        for i in range(1, 5):
            for j in range(1, i+1):
                yield "1"*i+"X"+"1"*j, "1"*(i-j), j
    else:
        for n in range(1, 4 if key == "rev" else 5):
            for data in product("01", repeat=n):
                w = "".join(data)
                if key == "inc":
                    out = bin(int(w, 2)+1)[2:].zfill(n)
                    yield w, out, n-len(out)
                elif key == "rev":
                    yield w, w[::-1], n
                elif key == "ins":
                    yield w, "1"+w, 0
                elif key == "del":
                    yield w, w[1:], 0
                else:
                    raise KeyError(key)


def prefix(trace, bound):
    """Corta antes de la búsqueda que seguiría a READY en el límite."""
    return trace[:bound+1]


def prepared(local=None):
    for key, m in programs(local).items():
        for word, output, start in tasks(key):
            k = key+"_"+word
            trace = list(reference(m, word, 256))
            expected = ",".join(f"{i}:{a}" for i, a in enumerate(output, start))
            phase, cells = trace[-1][1], trace[-1][4]
            if (phase, cells) != ("ACCEPT", expected):
                raise ValueError((k, phase, cells, expected))
            yield k, m, word, output, trace
