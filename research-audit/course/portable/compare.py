"""Course-only helpers for the two programs used by both.py."""
import csv
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
HASHES = {
    "jar": "a22c095ddc56b18163e8ebeeef165b3a04cb570f35eb46b96105166e06c99406",
    "trace": "fcf895c0473b93b0962632c863e1823ddf929f3a259d2671703cbce046cb05c9",
}


@dataclass(frozen=True)
class Machine:
    states: tuple
    start: str
    finals: tuple
    rules: tuple

    def encode(self, word):
        # The prototype uses a fixed-width binary state index and a final-state flag.
        width = max(1, (len(self.states)-1).bit_length())
        codes = {name: format(i, "0%db" % width) for i, name in enumerate(self.states)}

        def tagged(q):
            return codes[q] + ("A" if q in self.finals else "N")

        records = ["r"+codes[q]+"c"+a+b+d+tagged(t) for q, a, b, d, t in self.rules]
        return "i"+word+"p"+tagged(self.start)+"".join(records)+"e"

    def direct(self, word):
        # Independent sparse-tape run. Yield only the two columns used by both.py.
        rules = {(q, a): (b, d, t) for q, a, b, d, t in self.rules}
        assert len(rules) == len(self.rules)
        tape, head, q = dict(enumerate(word)), 0, self.start
        for steps in range(21):
            if q in self.finals:
                yield str(steps), "ACCEPT"
                return
            rule = rules.get((q, tape.get(head, "B")))
            if rule is None:
                yield str(steps), "REJECT"
                return
            b, d, q = rule
            if b == "B":
                tape.pop(head, None)
            else:
                tape[head] = b
            head += {"L": -1, "R": 1, "S": 0}[d]
        raise RuntimeError("Unexpected source execution beyond 20 steps")


def words(n):
    return ["".join(w) for size in range(n+1) for w in product("01", repeat=size)]


def corpus():
    slide = Machine(**json.loads((ROOT / "examples/slide225.json").read_text(encoding="utf-8")))
    yield "slide", "slide", slide, words(8)
    exact = Machine(("a", "b", "test", "yes"), "a", ("yes",), (
        ("a", "0", "0", "R", "b"), ("b", "0", "0", "R", "b"),
        ("b", "1", "1", "R", "test"), ("test", "B", "B", "L", "yes")))
    yield "exact", "exact", exact, words(5)


def ordinary(m, path):
    """Write a temporary one-tape source machine with no universal encoding."""
    root = ET.Element("structure")
    ET.SubElement(root, "type").text = "turing"
    ET.SubElement(root, "tapes").text = "1"
    graph = ET.SubElement(root, "automaton")
    ids = {q: str(i) for i, q in enumerate(m.states)}
    for q in m.states:
        st = ET.SubElement(graph, "state", id=ids[q], name=q)
        ET.SubElement(st, "x").text = str(50 + int(ids[q]) * 120)
        ET.SubElement(st, "y").text = "50"
        if q == m.start:
            ET.SubElement(st, "initial")
        if q in m.finals:
            ET.SubElement(st, "final")
    for q, a, b, d, t in m.rules:
        edge = ET.SubElement(graph, "transition")
        for key, value in (("from", ids[q]), ("to", ids[t]), ("read", a), ("write", b), ("move", d)):
            ET.SubElement(edge, key).text = "" if value == "B" else value
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
