"""Contrast both source programs and the same unmodified prototype, length 0..8."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "comparison"))
from compare import HASHES, corpus, ordinary, tsv, words


def rows(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", required=True, type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O")
    prototype = ROOT / "model/mtu.jff"
    for name, path in (("jar", args.jar), ("trace", prototype)):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == HASHES[name]
    programs = {s: m for s, _, m, _ in corpus() if s in ("slide", "exact")}
    assert set(programs) == {"slide", "exact"}
    old = {(r["suite"], r["word"]): r for r in rows(ROOT / "comparison/results/paired.tsv")}
    historical = {r["word"]: r for r in rows(HERE / "cases.tsv")}
    with TemporaryDirectory() as tmp:
        temp = Path(tmp)
        calls = []
        for name, machine in programs.items():
            path = temp / (name + ".jff")
            ordinary(machine, path)
            for word in words(8):
                key = name + "/" + (word or "lambda")
                calls.append((key + "/d", "direct", path, word))
                calls.append((key + "/u", "trace", prototype, machine.encode(word)))
        tsv(temp / "calls.tsv", ["id", "mode", "model", "input"], calls)
        run = subprocess.run(["java", "-Djava.awt.headless=true", "-cp", args.jar,
                              ROOT / "comparison/CompareJflap.java", temp / "calls.tsv"],
                             check=True, stdout=subprocess.PIPE, text=True, timeout=180)
        observations = {r["id"]: r for r in csv.DictReader(io.StringIO(run.stdout), delimiter="\t")}
        assert len(observations) == 2044
        out = []
        repeats = changes = 0
        for w in words(8):
            label = w or "lambda"
            target = "A" if re.fullmatch("0+1", w) else "R"
            assert target == historical[label]["exact"]
            result = [label, target]
            for name, machine in programs.items():
                tag = name + "/" + label
                d, u = (observations[tag + suffix] for suffix in ("/d", "/u"))
                steps, phase, *_ = list(machine.direct(w))[-1]
                assert phase in ("ACCEPT", "REJECT")
                assert d["verdict"] == u["verdict"] == ("A" if phase == "ACCEPT" else "R")
                assert d["steps"] == u["steps"] == steps
                if (name, label) in old:
                    ref = old[name, label]
                    assert (ref["trace"], ref["steps"], ref["trace_micro"]) == (
                        u["verdict"], steps, u["micro"])
                    repeats += 1
                if name == "slide":
                    assert d["verdict"] == historical[label]["direct"]
                    changes += (d["verdict"] != target)
                else:
                    assert d["verdict"] == target
                result.extend([d["verdict"], u["verdict"], steps, u["micro"]])
            out.append(result)
        assert changes == 240 and repeats == 574
        header = ["word", "target"] + [s + "_" + f for s in programs
                                       for f in ("direct", "prototype", "steps", "micro")]
        tsv(temp / "both.tsv", header, out)
        raw = (temp / "both.tsv").read_bytes()
    if args.out:
        with args.out.open("xb") as dst:
            dst.write(raw)
    else:
        assert raw == (HERE / "both.tsv").read_bytes()
    print("2044 JFLAP runs, 574 old pairs matched, 240 changed verdicts.")
    print(hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
