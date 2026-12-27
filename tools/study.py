"""Experimento reproducible. Solo se necesita JFLAP 7.1, Java 21 y Python >=3.10."""
from collections import defaultdict, Counter
from dataclasses import replace
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
import argparse
import csv
import io
import json
import subprocess

from build import ROOT, MODEL, build
from machine import Machine, SYMBOLS, read_machine

EX = ROOT / "examples"
SEED = 731027
FIELDS = ["step", "phase", "state", "head", "data", "trace"]


def words(n):
    for size in range(n+1):
        for seq in product("01", repeat=size):
            yield "".join(seq)


def cases():
    slide = read_machine(EX / "slide225.json")
    for w in words(8):
        yield "slide_" + (w or "empty"), slide, w
    yield "recovery", read_machine(EX / "recovery.json"), "0"
    yield "initial", Machine(("q0",), "q0", ("q0",), ()), "01"
    yield "no_rules", Machine(("q0",), "q0", (), ()), ""
    yield "loop", Machine(("q0",), "q0", (), (("q0", "1", "1", "S", "q0"),)), "1"
    left = Machine(("a", "b", "c", "d", "z"), "a", ("z",), (
        ("a", "0", "B", "L", "b"), ("b", "B", "1", "L", "c"),
        ("c", "B", "X", "R", "d"), ("d", "1", "0", "S", "z")))
    yield "two_left", left, "01"
    both = Machine(("acceptR", "init", "acceptL"), "init", ("acceptL", "acceptR"),
                   (("init", "X", "B", "L", "acceptL"), ("init", "B", "1", "R", "acceptR")))
    yield "multiple_l", both, "X"
    yield "multiple_r", both, ""
    yield "reordered", replace(slide, rules=tuple(reversed(slide.rules))), "0101"
    # Una familia diseñada para borrar el efecto de la primera escritura en el paso 2.
    for a, b in product(SYMBOLS, repeat=2):
        rules = [("s", a, b, "S", "t")] + [("t", x, a, "S", "h") for x in SYMBOLS]
        yield "mask_"+a+b, Machine(("s", "t", "h"), "s", ("h",), rules), "" if a == "B" else a
    # Programa y palabras determinados antes de ejecutar los mutantes.
    rng = Random(SEED)
    for i in range(32):
        names = tuple(f"q{j}" for j in range(rng.randint(2, 6)))
        rules = []
        for src in names[:-1]:
            for a in SYMBOLS:
                if rng.random() < 0.68:
                    rules.append((src, a, rng.choice(SYMBOLS), rng.choice("LRS"), rng.choice(names)))
        rng.shuffle(rules)
        m = Machine(names, names[0], (names[-1],), tuple(rules))
        for w in words(2):
            yield f"gen_{i:02d}_" + (w or "empty"), m, w


def mutants(directory):
    """48 sustituciones de escritura y 6 de dirección, una transición de U cada vez."""
    directory.mkdir()
    root = ET.parse(MODEL)
    ids = {s.get("id"): s.get("name") for s in root.findall(".//state")}
    def label(x):
        return x or "B"
    names = set()
    for t in root.findall(".//transition"):
        src = ids[t.findtext("from")]
        if src == "WRITE":
            old = t.findtext("read[@tape='1']")
            actual = label(t.findtext("read[@tape='2']"))
            prefix = "write_" + actual + old + "_"
            fields = [t.find("write[@tape='2']")]
            choices = SYMBOLS
        elif src == "MOVE":
            old = t.findtext("read[@tape='1']")
            prefix = "move_" + old + "_"
            # Movimiento y registro coherentes. El control externo sigue siendo independiente.
            fields = [t.find("move[@tape='2']"), t.find("write[@tape='4']")]
            choices = "LRS"
        else:
            continue
        for new in choices:
            if new == old:
                continue
            name = prefix+new
            assert name not in names and all(label(f.text) == old for f in fields)
            names.add(name)
            for f in fields:
                f.text = "" if new == "B" else new
            xml = ET.tostring(root.getroot(), encoding="utf-8", xml_declaration=True)
            (directory / (name+".jff")).write_bytes(xml + b"\n")
            for f in fields:
                f.text = "" if old == "B" else old
    assert len(names) == 54
    return sorted(names)


def tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def execute(jar, model, inputs, directory):
    path = directory / "cases.tsv"
    tsv(path, ["id", "input"], inputs.items())
    cmd = ["java", "-Xmx768m", "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8",
           "-cp", str(jar), str(ROOT / "tools/TraceJflap.java"), str(model), str(path)]
    run = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    rows = defaultdict(list)
    for r in csv.DictReader(io.StringIO(run.stdout), delimiter="\t"):
        rows[r["id"]].append((tuple(r[k] for k in FIELDS), int(r["micro"])))
    return dict(rows)


def first_difference(ref, got):
    for r, g in zip(ref, got):
        if r != g:
            return r[0], ",".join(f for f, x, y in zip(FIELDS, r, g) if x != y)
    if len(ref) != len(got):
        return str(min(len(ref), len(got))), "length"
    return "", ""


def diagnose(ref, got):
    step, fields = first_difference(ref, got)
    final_ref, final_got = ref[-1], got[-1]
    # Un corte jamás se convierte en un rechazo. El prefijo sigue siendo observable.
    if "READY" in (final_ref[1], final_got[1]):
        return ["NA", "NA", "NA", int(bool(fields)), step, fields]
    verdict = int(final_ref[1] != final_got[1])
    tape = int(verdict or final_ref[4] != final_got[4])
    full = int(final_ref != final_got)
    return [verdict, tape, full, int(bool(fields)), step, fields]


def run_study(jar, out, only_base=False):
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as td:
        tmp = Path(td)
        build(tmp / "check.jff")
        if MODEL.read_bytes() != (tmp / "check.jff").read_bytes():
            raise ValueError("El JFF no coincide con build.py")
        entries = list(cases())
        inputs = {name: machine.encode(word) for name, machine, word in entries}
        assert len(inputs) == len(entries)
        ref = {name: list(machine.direct(w)) for name, machine, w in entries}
        base = execute(jar, MODEL, inputs, tmp)
        assert set(ref) == set(base)
        for name in ref:
            got = [config for config, _ in base[name]]
            if ref[name] != got:
                raise AssertionError((name, first_difference(ref[name], got), ref[name], got))
            if name.startswith("slide_"):
                w = name[6:]
                assert (got[-1][1] == "ACCEPT") == (w.startswith("0") and "1" in w)
        tsv(out / "inputs.tsv", ["id", "input"], inputs.items())
        tsv(out / "baseline.tsv", ["id"]+FIELDS+["micro"],
            ([name, *cfg, micro] for name in ref for cfg, micro in base[name]))
        summary = {
            "seed": SEED, "step_limit": 20, "cases": len(inputs),
            "jflap_sha256": sha256(jar.read_bytes()).hexdigest(),
            "model_sha256": sha256(MODEL.read_bytes()).hexdigest(),
            "observations": sum(map(len, base.values())), "divergences": 0,
            "outcomes": dict(Counter(t[-1][1] if t[-1][1] != "READY" else "LIMIT" for t in ref.values())),
            "slide_225": dict(Counter(t[-1][1] for k, t in ref.items() if k.startswith("slide_"))),
            "mutants": {}
        }
        print(json.dumps(summary), flush=True)
        if not only_base:
            names = mutants(tmp / "mutants")
            # Los casos de la lámina ya motivaron el diseño y quedan fuera de esta comparación.
            study = {k: v for k, v in inputs.items() if k.startswith(("gen_", "mask_")) or k == "recovery"}
            results = execute(jar, tmp / "mutants", study, tmp)
            assert len(results) == len(names) * len(study)
            factors = ["verdict", "verdict_tape", "terminal_all", "stepwise"]
            observations, examples = [], []
            for mutant in names:
                for name in study:
                    got = [cfg for cfg, _ in results[mutant+"/"+name]]
                    label = name.split("_")[0]
                    vals = diagnose(ref[name], got)
                    observations.append([label, mutant, name, *vals])
                    if name == "recovery" and mutant == "write_01_0":
                        assert vals[:4] == [0, 0, 0, 1]
                        for source, traj in (("direct", ref[name]), ("mutant", got)):
                            examples.extend([source, *cfg] for cfg in traj)
            tsv(out / "mutations.tsv", ["suite", "mutant", "id"]+factors+["first", "fields"], observations)
            tsv(out / "recovery.tsv", ["source"]+FIELDS, examples)
            for suite in ("gen", "mask", "recovery"):
                data = [r for r in observations if r[0] == suite]
                paired = [r for r in data if r[3] != "NA"]
                info = {"runs": len(data), "paired_halts": len(paired), "excluded": len(data)-len(paired),
                        "distinct_mutants_tested": len(names)}
                for i, key in enumerate(factors):
                    info[key] = {"pairs_detected": sum(row[3+i] for row in paired),
                                 "mutants_detected": len({row[1] for row in paired if row[3+i]})}
                info["divergent_prefixes_excluded"] = sum(row[6] for row in data if row[3] == "NA")
                summary["mutants"][suite] = info
                print(suite, info, flush=True)
    (out / "summary.json").write_bytes((json.dumps(summary, indent=2)+"\n").encode())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("jar", type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "results")
    p.add_argument("--base-only", action="store_true", help="Ejecuta solo las pruebas sin mutaciones")
    args = p.parse_args()
    if not __debug__:
        p.error("Se requieren aserciones activas")
    run_study(args.jar.resolve(strict=True), args.out, args.base_only)
