"""Comparación externa en JFLAP 7.1. Ver comparison/README.md."""
from __future__ import annotations
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
import argparse
import csv
import io
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools"))
from machine import Machine, SYMBOLS, read_machine

SEED = 941731
HASHES = {
    "jar": "a22c095ddc56b18163e8ebeeef165b3a04cb570f35eb46b96105166e06c99406",
    "trace": "fcf895c0473b93b0962632c863e1823ddf929f3a259d2671703cbce046cb05c9",
    "rico": "84603c60ae027fae9dfc357ec69cf77c8290c9d288591d76efc20efe146943b8",
    "cs154": "e001862eea66ee153405fc6760b9375b22a7dff5dc34f56c3e3d29b956f47773",
    "batch": "158cd76b366c6d55764a93fce4716fa8e1d07e79d28b8095bed4e58abfd6e7d0",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ordered(m):
    m.validate("")
    require(len(m.finals) == 1 and m.start not in m.finals and m.rules, "Dominio común")
    return (m.start,) + tuple(q for q in m.states if q != m.start)


def rico(m, w):
    others = tuple(q for q in ordered(m) if q not in m.finals and q != m.start)
    states = {q: "0" * i for i, q in enumerate((m.start, *m.finals, *others), 1)}
    syms = {x: "0" * i for i, x in enumerate("01BX", 1)}
    moves = {"L": "0", "R": "00", "S": "000"}
    rules = ["1".join((states[q], syms[a], syms[b], states[t], moves[d]))
             for q, a, b, d, t in m.rules]
    return "11".join(rules) + "111" + "1".join(syms[x] for x in w)


def cs154(m, w):
    states = {q: "1" * i for i, q in enumerate(ordered(m), 1)}
    syms = {x: "1" * i for i, x in enumerate("B01X", 1)}
    moves = {"L": "1", "R": "11"}
    rules = ["D" + "0".join((states[q], syms[a], states[t], syms[b], moves[d]))
             for q, a, b, d, t in m.rules]
    return "0".join(syms[x] for x in w) + "".join(rules) + "F" + states[m.finals[0]]


def lower_stay(m):
    """Una S se expande a R seguido de L preservando el vecino derecho."""
    names, rules = list(m.states), []
    for i, (q, a, b, d, t) in enumerate(m.rules):
        if d == "S":
            aux = f"extra{i}"
            names.append(aux)
            rules.append((q, a, b, "R", aux))
            rules.extend((aux, x, x, "L", t) for x in SYMBOLS)
        else:
            rules.append((q, a, b, d, t))
    return Machine(tuple(names), m.start, m.finals, tuple(rules))


def words(n):
    return ["".join(w) for size in range(n + 1) for w in product("01", repeat=size)]


def corpus():
    slide = read_machine(ROOT / "examples/slide225.json")
    yield "slide", "slide", slide, words(8)
    tour = Machine(("q5", "q2"), "q5", ("q2",), (
        ("q5", "0", "1", "R", "q5"), ("q5", "1", "1", "L", "q5"),
        ("q5", "B", "B", "R", "q2")))
    yield "tour", "tour", tour, words(5)
    exact = Machine(("a", "b", "test", "yes"), "a", ("yes",), (
        ("a", "0", "0", "R", "b"), ("b", "0", "0", "R", "b"),
        ("b", "1", "1", "R", "test"), ("test", "B", "B", "L", "yes")))
    yield "exact", "exact", exact, words(5)
    # La numeración estrictamente creciente garantiza terminación.
    rng = Random(SEED)
    for i in range(16):
        states = tuple(f"q{x}" for x in range(rng.randint(3, 5)))
        rules = []
        for j, q in enumerate(states[:-1]):
            for a in SYMBOLS:
                if rng.random() < .70:
                    rules.append((q, a, rng.choice(SYMBOLS), rng.choice("LR"),
                                  rng.choice(states[j + 1:])))
        rng.shuffle(rules)
        m = Machine(states, states[0], states[-1:], tuple(rules))
        yield "acyclic", f"acyclic{i:02d}", m, words(3)
    for a, b in product(SYMBOLS, repeat=2):
        m = Machine(("start", "check", "yes"), "start", ("yes",), (
            ("start", a, b, "S", "check"), ("check", b, a, "S", "yes")))
        yield "stay", f"stay{a}{b}", m, ["" if a == "B" else a, "1" if a == "0" else "0"]


def ordinary(m, path):
    """Archivo efímero con las reglas ordinarias, sin usar codificaciones universales."""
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


def decode_batch(encoded):
    """Oráculo del lote CS 154 con identificadores unarios y aceptación al parar."""
    def unary(value):
        require(value and set(value) == {"1"}, "Campo unario inválido")
        return len(value)
    program, finals = encoded.split("F")
    word, *rules = program.split("D")
    accepting = set(map(unary, finals.split("0"))) if finals else set()
    tape = dict(enumerate(map(unary, word.split("0")))) if word else {}
    table = {}
    for rule in rules:
        q, a, t, b, d = map(unary, rule.split("0"))
        require((q, a) not in table and d in (1, 2), "Regla inválida")
        table[q, a] = t, b, d
    q, head = 1, 0
    for n in range(1000):
        rule = table.get((q, tape.get(head, 1)))
        if rule is None:
            return ("A" if q in accepting else "R", n)
        q, tape[head], d = rule
        head += -1 if d == 1 else 1
    raise ValueError("Límite del oráculo de calibración")


def tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def execute(paths, tmp):
    calls, refs, controls = [], [], []
    for i, line in enumerate(paths["batch"].read_text().splitlines(), 1):
        if line.strip():
            encoded, label = line.split()
            controls.append((i, label, *decode_batch(encoded)))
            calls.append((f"batch{i}", "cs154", paths["cs154"], encoded))
    for suite, name, m, inputs in corpus():
        alt = lower_stay(m) if suite == "stay" else m
        ordinary(m, tmp / (name + ".jff"))
        if alt is not m:
            ordinary(alt, tmp / (name + "_lr.jff"))
        for w in inputs:
            tag = name + "_" + (w or "empty")
            ref = list(m.direct(w))[-1]
            exp = list(alt.direct(w))[-1]
            # La expansión puede aumentar la anchura binaria del mismo índice de estado.
            require(ref[1] in ("ACCEPT", "REJECT") and ref[1] == exp[1]
                    and int(ref[2], 2) == int(exp[2], 2) and ref[3:5] == exp[3:5],
                    "Expansión incorrecta " + tag)
            verdict = "A" if ref[1] == "ACCEPT" else "R"
            if suite in ("slide", "exact", "tour"):
                exact = w.endswith("1") and len(w) > 1 and set(w[:-1]) == {"0"}
                ok = {"slide": w.startswith("0") and "1" in w, "exact": exact, "tour": True}[suite]
                require((verdict == "A") == ok, "Lenguaje " + tag)
            calls.append((tag + "/direct", "direct", tmp / (name + ".jff"), w))
            if alt is not m:
                calls.append((tag + "/lr", "direct", tmp / (name + "_lr.jff"), w))
            values = (m.encode(w), rico(m, w), cs154(alt, w))
            if tag == "tour_01":
                require(values[2] == "110111D1011010111011D1011101011101D10101101011F11", tag)
            if tag == "slide_0101":
                require(values[1] == "010101000100110001010100010011000100100100100111010010100", tag)
            for mode, encoded in zip(MODES, values):
                calls.append((tag + "/" + mode, mode, paths[mode], encoded))
            refs.append((tag, suite, name, w, verdict, int(ref[0]), int(exp[0]), tuple(map(len, values))))
    require(len({call[0] for call in calls}) == len(calls), "ID repetido")
    tsv(tmp / "calls.tsv", ["id", "mode", "model", "input"], calls)
    cmd = ["java", "-Xmx768m", "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8",
           "-cp", str(paths["jar"]), str(HERE / "CompareJflap.java"), str(tmp / "calls.tsv")]
    proc = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    rows = {r["id"]: r for r in csv.DictReader(io.StringIO(proc.stdout), delimiter="\t")}
    require(len(calls) == len(rows), "Número de salidas inesperado")
    return rows, refs, controls


MODES = ("trace", "rico", "cs154")


def main(paths, out):
    for k, v in paths.items():
        require(sha256(v.read_bytes()).hexdigest() == HASHES[k], "SHA-256 incorrecto: " + k)
    with TemporaryDirectory() as td:
        rows, refs, controls = execute(paths, Path(td))
    out.mkdir(parents=True, exist_ok=True)
    # Permite revisar las instancias concretas, además de la semilla.
    machines = {name: asdict(m) for _, name, m, _ in corpus()}
    require(len(machines) == len(set(r[2] for r in refs)), "Colisión de nombres")
    (out / "programs.json").write_bytes((json.dumps(machines, separators=(",", ":")) + "\n").encode())
    calibration = []
    for i, label, truth, n in controls:
        row = rows[f"batch{i}"]
        calibration.append([i, label, truth, n, row["verdict"], row["steps"], row["micro"]])
    tsv(out / "batch.tsv", ["line", "label", "oracle", "steps", "cs154", "cs_steps", "cs_micro"], calibration)
    result = []
    for tag, suite, name, w, verdict, n, steps_lr, sizes in refs:
        def check_direct(suffix, count):
            row = rows[tag + "/" + suffix]
            require(row["verdict"] == verdict and int(row["micro"]) == count, "Directa " + tag)
        check_direct("direct", n)
        if suite == "stay":
            check_direct("lr", steps_lr)
        line = [suite, name, w or "lambda", verdict, n, steps_lr]
        for mode, size in zip(MODES, sizes):
            row = rows[tag + "/" + mode]
            line.extend((row["verdict"], int(row["steps"]), int(row["micro"]), size))
        result.append(line)
    columns = ["suite", "machine", "word", "direct", "steps", "steps_lr"]
    for mode in MODES:
        columns.extend([mode + suffix for suffix in ("", "_steps", "_micro", "_length")])
    tsv(out / "paired.tsv", columns, result)
    summary = {"hashes": HASHES, "seed": SEED, "micro_limit": 500000,
               "jflap_runs": len(rows), "cases": len(result),
               "controls": len(controls),
               "control_label_mismatch": [r[0] for r in calibration if r[1] != r[4]],
               "control_oracle_mismatch": [r[0] for r in calibration if r[2] != r[4] or r[3] != int(r[5])],
               "suites": {}}
    groups = {key: [r for r in result if r[0] == key]
              for key in ("slide", "tour", "exact", "acyclic", "stay")}
    groups["native"] = [r for r in result if r[0] != "stay"]
    groups["native_positive"] = [r for r in groups["native"] if r[4] > 0]
    groups["native_positive_no_slide"] = [r for r in groups["native_positive"] if r[0] != "slide"]
    for suite, data in groups.items():
        stats = {"cases": len(data), "machines": len(set(r[1] for r in data)),
                 "outcomes": dict(Counter(r[3] for r in data)), "direct_steps": sum(r[4] for r in data),
                 "direct_steps_lr": sum(r[5] for r in data)}
        for index, mode in enumerate(MODES):
            k = 6 + index * 4
            good = [r for r in data if r[k] in ("A", "R")]
            micro = [r[k + 2] for r in good]
            stats[mode] = {
                "unresolved": len(data) - len(good),
                "encoded_symbols": sum(r[k + 3] for r in data),
                "verdict_mismatch": sum(r[k] != r[3] for r in good),
                "steps_mismatch": sum(r[k + 1] != r[5 if mode == "cs154" else 4] for r in good),
                "micro_total": sum(micro), "micro_median": median(micro) if micro else None,
                "micro_max": max(micro, default=None),
            }
        for mode, k in (("rico", 10), ("cs154", 14)):
            paired = [r for r in data if r[6] == r[k] == r[3]]
            stats[mode]["micro_gt_trace"] = sum(r[k + 2] > r[8] for r in paired)
            stats[mode]["micro_eq_trace"] = sum(r[k + 2] == r[8] for r in paired)
            stats[mode]["micro_lt_trace"] = sum(r[k + 2] < r[8] for r in paired)
        summary["suites"][suite] = stats
    (out / "summary.json").write_bytes((json.dumps(summary, indent=2) + "\n").encode())
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for name in ("jar", "rico", "cs154", "batch"):
        ap.add_argument("--" + name, required=True, type=Path)
    ap.add_argument("--out", type=Path, default=HERE / "results")
    ap.add_argument("--verify", action="store_true", help="Compara con --out sin sobrescribir resultados")
    a = ap.parse_args()
    files = {name: getattr(a, name).resolve(strict=True) for name in ("jar", "rico", "cs154", "batch")}
    files["trace"] = ROOT / "model/mtu.jff"
    if a.verify:
        with TemporaryDirectory() as td:
            main(files, Path(td))
            for path in Path(td).iterdir():
                require(path.read_bytes() == (a.out / path.name).read_bytes(), "Diferencias en " + path.name)
            print("Resultados idénticos byte por byte.")
    else:
        main(files, a.out)
