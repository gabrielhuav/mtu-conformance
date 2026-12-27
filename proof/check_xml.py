"""Cotejo local exhaustivo de un intérprete JFLAP. Solo biblioteca estándar."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
MODEL = HERE.parent / "model" / "mtu.jff"
REPORT = HERE / "check_report.json"
BLANK = ""  # Celda física. El carácter B solo aparece en el programa.
BITS = ("0", "1")
WORD = (*BITS, "X")
DECODE = {"0": "0", "1": "1", "X": "X", "B": BLANK}
SHIFT = {"S": 0, "L": -1, "R": 1}
FLAGS = ("A", "N")
PAYLOAD = (*DECODE, *SHIFT, "c")
ALPHABETS = (
    (BLANK, "i", "p", "r", "e", *PAYLOAD, *FLAGS),
    (BLANK, *WORD, "m"),
    (BLANK, *BITS),
    (BLANK, *SHIFT),
)
PHASES = """INIT COPY HOME LOAD RESET_N RESET_A READY NEXT MATCH READ
            SKIP REWIND BACK WRITE MOVE UPDATE RETURN HEADER ACCEPT REJECT""".split()
TERMINALS = {"ACCEPT", "REJECT"}


def specification(phase, cells):
    """Función parcial de un micropaso sobre cuatro lecturas concretas.

    Resultado = destino, cuatro símbolos escritos, cuatro incrementos enteros.
    Por omisión, cada cabeza permanece en su posición y conserva la celda.
    """
    p, d, q, h = cells  # programa, datos, estado, historial

    def step(target, *, program=0, data=0, state=0, log=0, datum=d, bit=q, mark=h):
        return target, (p, datum, bit, mark), (program, data, state, log)

    if phase == "INIT" and cells == ("i", BLANK, BLANK, BLANK):
        return step("COPY", program=1, data=1, datum="m")
    if phase == "COPY" and d == BLANK:
        if p in WORD:
            return step("COPY", program=1, data=1, datum=p)
        if p == "p":
            return step("HOME", program=1, data=-1)
    if phase == "HOME":
        if d in WORD:
            return step("HOME", data=-1)
        if d == "m":
            return step("LOAD", data=1, datum=BLANK)
    if phase == "LOAD" and q == BLANK:
        if p in BITS:
            return step("LOAD", program=1, state=1, bit=p)
        if p in FLAGS:
            return step("RESET_" + p, program=1, state=-1)
    if phase in ("RESET_A", "RESET_N", "REWIND", "BACK"):
        if q in BITS:
            return step(phase, state=-1)
        after = {"RESET_A": "ACCEPT", "RESET_N": "READY", "REWIND": "NEXT", "BACK": "WRITE"}
        return step(after[phase], state=1)
    if phase in ("READY", "NEXT"):
        if p == "r":
            return step("MATCH", program=1)
        if p == "e":
            return step("REJECT")
    if phase == "MATCH":
        if p in BITS and q in BITS:
            if p == q:
                return step("MATCH", program=1, state=1)
            return step("SKIP", program=1, state=-1)
        if p == "c" and q == BLANK:
            return step("READ", program=1, state=-1)
    if phase == "SKIP":
        if p in FLAGS:
            return step("REWIND", program=1)
        if p in PAYLOAD:
            return step("SKIP", program=1)
    if p in DECODE and d in DECODE.values():
        if phase == "READ":
            return step("BACK" if DECODE[p] == d else "SKIP", program=1)
        if phase == "WRITE":
            return step("MOVE", program=1, datum=DECODE[p])
    if phase == "MOVE" and p in SHIFT and h == BLANK:
        return step("UPDATE", program=1, data=SHIFT[p], log=1, mark=p)
    if phase == "UPDATE":
        if p in BITS and q in BITS:
            return step("UPDATE", program=1, state=1, bit=p)
        if q == BLANK and p == "N":
            return step("RETURN", program=-1, state=-1)
        if q == BLANK and p == "A":
            return step("RESET_A", program=1, state=-1)
    if phase == "RETURN":
        if p == "p":
            return step("HEADER", program=1)
        if p in (*PAYLOAD, *FLAGS, "r"):
            return step("RETURN", program=-1)
    if phase == "HEADER":
        if p in BITS:
            return step("HEADER", program=1)
        if p == "N":
            return step("RESET_N", program=1)
    return None  # Incluye ambos terminales y todas las lecturas inhabilitadas.


class Failure(ValueError):
    def __init__(self, reason, detail):
        super().__init__(f"{reason}: {detail}")
        self.reason = reason


def require(ok, detail):
    if not ok:
        raise Failure("format", detail)


def children(node, tags):
    require(Counter(x.tag for x in node) == Counter(tags), node.tag)
    require(not (node.text or "").strip() and not any((x.tail or "").strip() for x in node), node.tag)


def leaf(node, attributes=()):
    require(not len(node) and set(node.attrib) == set(attributes), node.tag)
    return node.text or BLANK


def extract(raw):
    """Lee el subconjunto plano de JFF utilizado, sin ejecutar el generador."""
    root = ET.fromstring(raw)
    require(root.tag == "structure" and not root.attrib, "structure")
    children(root, ("type", "tapes", "automaton"))
    require(leaf(root.find("type")) == "turing" and leaf(root.find("tapes")) == "4", "turing/4")
    aut = root.find("automaton")
    require(not aut.attrib and all(n.tag in ("state", "transition") for n in aut), "automaton")
    ids = {}
    for s in aut.findall("state"):
        i, name = s.get("id"), s.get("name")
        require(set(s.attrib) == {"id", "name"} and re.fullmatch("0|[1-9][0-9]*", i), "state id")
        require(i not in ids and name in PHASES and name not in ids.values(), (i, name))
        ids[i] = name
        flags = {"INIT": ["initial"], "ACCEPT": ["final"]}.get(name, [])
        children(s, ["x", "y", *flags])
        for n in s:
            value = leaf(n)
            if n.tag in flags:
                require(not value, n.tag)
    require(set(ids.values()) == set(PHASES), "phases")

    rows = []
    for t in aut.findall("transition"):
        require(not t.attrib, "transition")
        children(t, ["from", "to"] + ["read", "write", "move"] * 4)
        src, dst = (leaf(t.find(key)) for key in ("from", "to"))
        require(src in ids and dst in ids, "unknown endpoint")
        require(ids[src] not in TERMINALS, "outgoing edge from " + ids[src])
        fields = {}
        for key in ("read", "write", "move"):
            nodes = t.findall(key)
            require({x.get("tape") for x in nodes} == {"1", "2", "3", "4"}, (key, "tape"))
            values = tuple(leaf(x, ["tape"]) for x in sorted(nodes, key=lambda x: x.get("tape")))
            for j, v in enumerate(values):
                valid = v in ("L", "R", "S") if key == "move" else v == "~" or v in ALPHABETS[j]
                require(valid, (ids[src], key, j+1, v))
            fields[key] = values
        rows.append((ids[src], ids[dst], fields["read"], fields["write"], fields["move"]))
    return rows


def check(raw):
    """Expande las guardas reales antes de comparar el dominio y cada efecto."""
    table = {name: {} for name in PHASES}
    counts = Counter()
    for src, dst, guard, writes, moves in extract(raw):
        counts[src] += 1
        domains = [alpha if g == "~" else (g,) for alpha, g in zip(ALPHABETS, guard)]
        # Conversión del XML separada de SHIFT, que interpreta el movimiento fuente.
        delta = tuple("LSR".index(m) - 1 for m in moves)
        for cells in product(*domains):
            if cells in table[src]:
                raise Failure("overlap", (src, cells))
            out = tuple(c if w == "~" else w for c, w in zip(cells, writes))
            table[src][cells] = dst, out, delta

    reads = list(product(*ALPHABETS))
    stats = {}
    for phase, dispatch in table.items():
        for cells in reads:
            expected = specification(phase, cells)
            actual = dispatch.get(cells)
            if actual != expected:
                kind = "domain" if None in (actual, expected) else "effect"
                raise Failure(kind, (phase, cells, "expected", expected, "found", actual))
        stats[phase] = {"rows": counts[phase], "enabled": len(dispatch),
                        "disabled": len(reads) - len(dispatch)}
    return stats


def variants(raw):
    """Sustituciones en el XML serializado, sin importar los mutantes del estudio."""
    tree = ET.fromstring(raw)
    ids = {s.get("name"): s.get("id") for s in tree.findall("automaton/state")}

    def field(t, kind, tape):
        return t.find(f"{kind}[@tape='{tape}']")

    for phase, codes in [("WRITE", "01XB"), ("MOVE", "LRS")]:
        for t in tree.findall("automaton/transition"):
            if t.findtext("from") != ids[phase]:
                continue
            before = field(t, "read", 1).text
            if phase == "WRITE":
                key = "write_" + (field(t, "read", 2).text or "B") + before
                fields = (field(t, "write", 2),)
            else:
                key = "move_" + before
                fields = (field(t, "move", 2), field(t, "write", 4))
            originals = [f.text for f in fields]
            require(all((s or "B") == before for s in originals), key)
            for replacement in codes:
                if replacement == before:
                    continue
                for f in fields:
                    f.text = None if replacement == "B" else replacement
                yield key + "_" + replacement, ET.tostring(tree, encoding="utf-8")
            for f, value in zip(fields, originals):
                f.text = value


def mutation_check(raw):
    required = {f"write_{a}{b}_{c}" for a, b, c in product("01XB", repeat=3) if b != c}
    required |= {f"move_{d}_{e}" for d, e in product("LRS", repeat=2) if d != e}
    detected = set()
    for name, mutant in variants(raw):
        require(name in required - detected, name)
        try:
            check(mutant)
        except Failure as err:
            if err.reason != "effect":
                raise
            detected.add(name)
        else:
            raise Failure("undetected", name)
    require(detected == required, sorted(required - detected))
    return {"changed_writes": sum(x.startswith("write_") for x in detected),
            "changed_moves_with_matching_log": sum(x.startswith("move_") for x in detected),
            "rejected_for_wrong_effect": sorted(detected)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", type=Path, default=MODEL)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write-report", action="store_true", help="Actualizar el informe versionado")
    mode.add_argument("--verify-report", action="store_true", help="Comparar el informe en bytes")
    args = parser.parse_args()
    if args.write_report and args.model.resolve() != MODEL.resolve():
        parser.error("Solo se registra el modelo del repositorio.")
    try:
        raw = args.model.read_bytes()
        stats = check(raw)
        report = {"model_sha256": sha256(raw).hexdigest(),
                  "scope": "local partial transition function over the declared tape alphabets",
                  "alphabets": ALPHABETS, "states": len(stats),
                  "initial": "INIT", "final": "ACCEPT", "terminal": sorted(TERMINALS),
                  "overlapping_guards": 0, "mismatches": 0,
                  **{k: sum(s[k] for s in stats.values()) for k in ("rows", "enabled", "disabled")},
                  "phases": stats, "negative_controls": mutation_check(raw)}
        report["contexts"] = report["enabled"] + report["disabled"]
        payload = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
        if args.write_report:
            REPORT.write_bytes(payload)
        if args.verify_report and REPORT.read_bytes() != payload:
            raise Failure("report", "check_report.json no coincide")
    except (OSError, ET.ParseError, Failure) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    print(f"OK: {len(stats)} phases, {report['rows']} rows, {report['contexts']} contexts "
          f"({report['enabled']} enabled, {report['disabled']} disabled), "
          f"{len(report['negative_controls']['rejected_for_wrong_effect'])} mutants rejected.")


if __name__ == "__main__":
    main()
