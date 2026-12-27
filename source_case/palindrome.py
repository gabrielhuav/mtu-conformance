"""Exploración independiente de un ejemplo en la sintaxis de Morphett."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import argparse
import csv
import json

HERE = Path(__file__).resolve().parent
PIN = "896a32029b6cfe861ada2501cedb83910b16f525"
URL = f"https://raw.githubusercontent.com/awmorp/turing/{PIN}/machines/palindrome2.txt"
DIGEST = "48f453b30ff8c64ac8225237f4996e02df53e1643a6d2a4eed80ebef4048a509"
LIMIT = 512
HALTS = {"halt-accept": "A", "halt-reject": "R"}
DELTA = {"l": -1, "r": 1, "*": 0}


def load(path=None):
    if path is None:
        with urlopen(URL, timeout=20) as response:
            raw = response.read(886)
    else:
        raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("No coincide la huella de la fuente")
    return raw.decode("ascii")


def parse(text):
    """Lee directamente las cinco columnas deterministas empleadas por el ejemplo."""
    rules = {}
    for line, raw in enumerate(text.splitlines(), 1):
        fields = raw.partition(";")[0].split()
        if not fields:
            continue
        state, read, write, move, target = fields
        key = state, read
        if key in rules or move not in DELTA or len(read) != 1 or len(write) != 1:
            raise ValueError(f"Regla ambigua o no válida en línea {line}")
        rules[key] = write, move, target, line
    return rules


def variant(rules):
    if rules["4i", "*"] != ("*", "l", "5i", 37) or rules["4i", "_"] != ("_", "r", "5i", 36):
        raise ValueError("Cambió la disposición del ejemplo")
    alternate = rules.copy()
    alternate["4i", "*"] = ("*", "l", "4i", 37)
    return alternate


def lookup(rules, state, symbol):
    # Prioridad de GetNextInstructions en jsturing.js de la fuente fijada.
    for key in ((state, symbol), (state, "*"), ("*", symbol), ("*", "*")):
        if key in rules:
            return rules[key]
    return None


def run(rules, word, bound=LIMIT):
    tape = dict(enumerate(word))
    head, q = 0, "0"
    history = []
    for step in range(bound + 1):
        if q.startswith("halt"):
            return HALTS.get(q, "OTHER_HALT"), history
        if step == bound:
            return "LIMIT", history
        read = tape.get(head, "_")
        action = lookup(rules, q, read)
        if action is None:
            return "STUCK", history
        write, move, target, line = action
        if write == "_":
            tape.pop(head, None)
        elif write != "*":
            tape[head] = write
        prev, pos = q, head
        if target != "*":
            q = target
        head += DELTA[move]
        history.append((step + 1, prev, pos, read, line, q, head))


def save(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


def classify(verdict, target):
    if verdict not in ("A", "R"):
        return verdict
    if verdict == "A":
        return "TP" if target == "A" else "FP"
    return "FN" if target == "A" else "TN"


def explore(source, folder):
    original = parse(load(source))
    versions = {"published": original, "hypothesis": variant(original)}
    report = {"source": URL, "sha256": DIGEST, "cutoff": LIMIT, "cases": 511,
              "rules": len(original), "changed_line": 37}
    outcomes, samples = [], []
    for name, program in versions.items():
        counts, by_length = Counter(), {}
        maximum, hits = 0, 0
        for n in range(9):
            group = Counter()
            for symbols in product("01", repeat=n):
                word = "".join(symbols)
                expected = "A" if word == word[::-1] else "R"
                verdict, trace = run(program, word)
                item = classify(verdict, expected)
                maximum = max(maximum, len(trace))
                count37 = sum(row[4] == 37 for row in trace)
                hits += bool(count37)
                outcomes.append((name, word or "lambda", n, expected, verdict, item, len(trace), count37))
                if word in ("0010", "1011"):
                    samples.extend((name, word, *row) for row in trace)
                group[item] += 1
            by_length[n] = dict(group)
            counts.update(group)
        report[name] = {k: counts[k] for k in ("TP", "TN", "FP", "FN", "LIMIT", "STUCK", "OTHER_HALT")}
        report[name].update(max_steps=maximum, paths_using_line_37=hits, by_length=by_length)
    folder.mkdir(exist_ok=True, parents=True)
    save(folder / "cases.tsv", ["version", "word", "length", "expected", "observed",
         "classification", "steps", "line37_uses"], outcomes)
    save(folder / "traces.tsv", ["version", "word", "step", "before", "position",
         "read", "line", "after", "new_position"], samples)
    (folder / "summary.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())
    print(json.dumps(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, help="Copia local exacta del archivo publicado")
    parser.add_argument("--out", type=Path, default=HERE / "results")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        with TemporaryDirectory() as folder:
            explore(args.source, Path(folder))
            for p in Path(folder).iterdir():
                if p.read_bytes() != (args.out / p.name).read_bytes():
                    raise ValueError("Resultados distintos en " + p.name)
            print("Resultados idénticos byte por byte.")
    else:
        explore(args.source, args.out)
