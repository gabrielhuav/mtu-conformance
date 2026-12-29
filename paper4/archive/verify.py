"""Verify a fresh extraction of MTU-4.0-results.zip. CPython 3.12, standard library."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
STUDY = ROOT / "paper4"


def manifest():
    lines = (ROOT / "SHA256SUMS").read_text(encoding="utf8").splitlines()
    expected = {}
    for line in lines:
        digest, name = line.split("  ", 1)
        path = ROOT / name
        if name in expected or path.is_symlink() or ROOT not in path.resolve().parents:
            raise ValueError("Unexpected file name in manifest")
        expected[name] = digest
    for name, digest in expected.items():
        if sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError("File differs from release manifest: " + name)
    assert "verify.py" in expected and "paper4/budget.py" in expected
    print("Verified", len(expected), "file hashes.", flush=True)


def execute(module):
    print("\nRunning", module, flush=True)
    code = ("import sys,runpy,pathlib; "
            "path=pathlib.Path(sys.argv[1]).resolve(); "
            "sys.path.insert(0,str(path.parent)); sys.argv=[str(path)]; "
            "runpy.run_path(str(path),run_name='__main__')")
    subprocess.run([sys.executable, "-I", "-S", "-B", "-c", code, STUDY / module],
                   check=True, cwd=ROOT)


def table(name):
    with (ROOT / name).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def historical():
    sys.path.insert(0, str(STUDY / "historical"))
    from certificate import prediction

    rows = table("research-audit/course/cases.tsv")
    new = table("research-audit/course/both.tsv")
    partition = Counter()
    assert len(rows) == len(new) == 511
    for x, y in zip(rows, new, strict=True):
        assert x["word"] == y["word"]
        word = x["word"] if x["word"] != "lambda" else ""
        assert prediction(word) == (x["historical"], int(x["historical_micro"]))
        assert y["target"] == x["exact"] == ("A" if word.endswith("1") and set(word[:-1]) == {"0"} else "R")
        assert x["direct"] == y["slide_direct"] == y["slide_prototype"]
        assert y["target"] == y["exact_direct"] == y["exact_prototype"]
        partition[x["exact"] + x["direct"] + x["historical"]] += 1
    assert partition == {"AAA": 7, "RAR": 240, "RRA": 8, "RRR": 256}
    print("Historical cost, verdict and task/source/interpreter partition:", dict(partition), flush=True)


def recurrence():
    sys.path.insert(0, str(STUDY / "cross"))
    from recurrence import counts, predicted

    words = {(r["word"] if r["word"] != "lambda" else ""): r["source"]
             for r in table("paper4/cross/cases.tsv") if r["program"] == "published"}
    assert len(words) == 2047
    lengths = table("paper4/cross/lengths.tsv")
    tested = 0
    for n, row in enumerate(lengths):
        frequencies = Counter()
        for bits in product("01", repeat=n):
            word = "".join(bits)
            accepted = predicted(word)
            if n <= 10:
                assert words[word] == ("A" if accepted else "R")
            matches = word == word[::-1]
            frequencies[("T" if matches == accepted else "F") + ("P" if accepted else "N")] += 1
            tested += 1
        assert counts(n) == (frequencies["FP"], frequencies["FN"])
        assert all(frequencies[label] == int(row[label]) for label in ("TP", "TN", "FP", "FN"))
    assert tested == 32767
    print("Recounted the recurrence on 32,767 words and checked 2,047 recorded source verdicts.", flush=True)


def main():
    if not __debug__:
        raise SystemExit("Run without -O.")
    manifest()
    historical()
    recurrence()
    for module in ("budget.py", "witness.py", "sensitivity.py", "port/check.py", "tool/test.py", "paired/study.py", "paired/bounds.py", "cross/audit.py", "cross/cross.py"):
        execute(module)
    print("\nPASS. Offline record checks completed. Go, JFLAP, external XML and Lean were not executed.")


if __name__ == "__main__":
    main()
