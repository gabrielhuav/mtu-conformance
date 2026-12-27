"""Comparación de fronteras de bloque reales de JFLAP 7.1 con una MT directa."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import csv
import io
import json
import subprocess

from blocks import ROOT, Logical, compile_machine, load

HERE = Path(__file__).resolve().parent
MODEL = ROOT / "model" / "mtu.jff"
LABELS = ("□", "α", "β", "X", "fin de palabra", "B", "01", "é", "e\u0301")


def direct(m, word, limit=100):
    """Intérprete de etiquetas sin codificar. La posición lógica cero es fija."""
    state, head, tape = m.start, 0, dict(enumerate(word))
    moves = ""
    while True:
        phase = "ACCEPT" if state in m.finals else "READY"
        yield (phase, state, head, tape.copy(), moves)
        if phase == "ACCEPT":
            return
        current = tape.get(head, m.blank)
        for q, read, write, direction, target in m.rules:
            if (q, read) == (state, current):
                break
        else:
            yield ("REJECT", state, head, tape.copy(), moves)
            return
        if len(moves) >= limit:
            raise RuntimeError("Prefijo lógico inconcluso")
        if write == m.blank:
            tape.pop(head, None)
        else:
            tape[head] = write
        state = target
        head += {"L": -1, "S": 0, "R": 1}[direction]
        moves += direction


def boundaries(program, rows):
    """Decodifica estados y movimientos observados sin usar la función lógica."""
    b = program.width
    by_bits = {v: k for k, v in program.physical.codes.items()}
    read = "R"*(b-1) + "S"
    write = "L"*(b-1) + "S"
    patterns = {read + write + (d*b if d != "S" else ""): d for d in "LRS"}
    prefix, moves = "", ""
    for index, r in enumerate(rows):
        phase, state = r["phase"], by_bits[r["state"]]
        if state not in program.boundaries and phase != "REJECT":
            continue
        trace = r["trace"]
        if not trace.startswith(prefix) or int(r["step"]) != len(trace):
            raise ValueError("Traza física incoherente")
        segment = trace[len(prefix):]
        if phase == "REJECT":
            if segment != read:
                raise ValueError("Coste o trayectoria de rechazo incorrectos")
        elif index:
            moves += patterns[segment]
        elif trace:
            raise ValueError("Traza inicial no vacía")
        cells = {int(i): v for i, v in (x.split(":") for x in r["data"].split(",") if x)}
        cfg = program.decode(phase, state, int(r["head"]), cells)
        yield (*cfg, moves), r
        prefix = trace


def cases():
    yield "unicode", *load(HERE / "example.json")
    yield "zero", Logical(LABELS, "□", ("ya",), "ya", ("ya",), ()), ["é", "e\u0301", "B"]
    yield "missing", Logical(LABELS, "□", ("inicio",), "inicio", (), ()), ["01"]
    # Una etiqueta formada por dos puntos de código y un símbolo de trabajo.
    for d in "LR":
        m = Logical(LABELS, "□", ("q", "p"), "q", (),
                    (("q", "e\u0301", "X", d, "p"),))
        yield "reject_" + d, m, ["e\u0301"]
    # Todas las lecturas, escrituras y movimientos, incluso borrar y reescribir.
    for size in (1, 2, 3, 4, 5):
        alphabet = LABELS[:size]
        for i, j, d in product(range(size), range(size), "LRS"):
            x, y = alphabet[i], alphabet[j]
            m = Logical(alphabet, "□", ("a", "z"), "a", ("z",), (("a", x, y, d, "z"),))
            yield f"cell_{size}_{i}_{j}_{d}", m, [] if x == m.blank else [x]


def execute(jar, inputs):
    with TemporaryDirectory(dir=HERE) as tmp:
        path = Path(tmp) / "cases.tsv"
        path.write_text("id\tinput\n" + "".join(f"{k}\t{v}\n" for k, v in inputs.items()),
                        encoding="utf-8", newline="\n")
        cmd = ["java", "-Xmx768m", "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8",
               "-Dmtu.steps=1000", "-Dmtu.micro=1000000", "-cp", str(jar),
               str(ROOT / "tools/TraceJflap.java"), str(MODEL), str(path)]
        output = subprocess.run(cmd, check=True, encoding="utf-8", stdout=subprocess.PIPE)
    results = defaultdict(list)
    for row in csv.DictReader(io.StringIO(output.stdout), delimiter="\t"):
        results[row["id"]].append(row)
    return results


def save(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def verify(jar, out):
    samples = {name: (m, w, compile_machine(m)) for name, m, w in cases()}
    inputs = {name: p.encode(w) for name, (_, w, p) in samples.items()}
    results = execute(jar, inputs)
    if results.keys() != samples.keys():
        raise ValueError("Faltan casos o hay identificadores inesperados")
    observations, outcomes = [], Counter()
    for name, (model, word, compiled) in samples.items():
        rows = results[name]
        expected = list(direct(model, word))
        actual = list(boundaries(compiled, rows))
        if rows[-1]["phase"] == "READY":
            raise RuntimeError(f"{name}: límite físico, resultado inconcluso")
        if len(expected) != len(actual):
            raise ValueError(f"{name}: número de fronteras distinto")
        for reference, (value, row) in zip(expected, actual):
            if value != reference:
                raise ValueError((name, reference, value))
            phase, q, head, data, trace = value
            observations.append([name, compiled.width, len(trace), phase, q, head,
                                 json.dumps(data, ensure_ascii=False, sort_keys=True),
                                 trace, row["step"], row["head"], row["micro"]])
        outcomes[rows[-1]["phase"]] += 1
    summary = {
        "cases": len(inputs), "logical_boundaries": len(observations), "divergences": 0,
        "outcomes": dict(outcomes), "physical_observations": sum(map(len, results.values())),
        "physical_steps": sum(int(rows[-1]["step"]) for rows in results.values()),
        "jflap_transitions": sum(int(rows[-1]["micro"]) for rows in results.values()),
        "jflap_sha256": sha256(jar.read_bytes()).hexdigest(),
        "model_sha256": sha256(MODEL.read_bytes()).hexdigest(),
    }
    out.mkdir(parents=True, exist_ok=True)
    save(out / "inputs.tsv", ["id", "input"], inputs.items())
    save(out / "boundaries.tsv", ["id", "b", "logical_step", "phase", "state", "head",
                                  "cells", "moves", "physical_step", "physical_head", "micro"],
         observations)
    (out / "summary.json").write_text(json.dumps(summary, indent=2)+"\n",
                                      encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("jar", type=Path)
    cli.add_argument("--out", type=Path, default=HERE / "results")
    args = cli.parse_args()
    verify(args.jar.resolve(strict=True), args.out)
