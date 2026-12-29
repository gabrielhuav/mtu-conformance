"""Verify the archive manifest and derived tables offline using Python 3.12 only."""
from collections import Counter
import csv
import hashlib
from itertools import product
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def table(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    entries = (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    for line in entries:
        digest, filename = line.split("  ", 1)
        path = (ROOT / filename).resolve()
        assert path.is_relative_to(ROOT)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, filename
    print(f"Verified {len(entries)} files against SHA256SUMS.")
    cases = table("research-audit/course/cases.tsv")
    both = table("research-audit/course/both.tsv")
    old = table("comparison/results/paired.tsv")
    words = ["".join(x) or "lambda" for k in range(9) for x in product("01", repeat=k)]
    assert [r["word"] for r in cases] == [r["word"] for r in both] == words
    counts = Counter()
    by_word = {}
    for a, b in zip(cases, both, strict=True):
        w = "" if a["word"] == "lambda" else a["word"]
        assert int(a["length"]) == len(w)
        target = "A" if re.fullmatch("0+1", w) else "R"
        source = "A" if re.fullmatch("0+1[01]*", w) else "R"
        assert a["exact"] == target == b["target"] == b["exact_direct"] == b["exact_prototype"]
        assert a["direct"] == source == b["slide_direct"] == b["slide_prototype"]
        assert a["direct_steps"] == b["slide_steps"]
        assert int(b["exact_steps"]) == int(a["direct_steps"]) + (target == "A")
        assert a["historical"] == ("A" if re.fullmatch("0+1?", w) else "R")
        if w and set(w) == {"0"}:
            n = len(w)
            assert int(a["historical_micro"]) == (128 if n == 1 else 10*n*n + 71*n + 33)
        counts[target + source + a["historical"]] += 1
        by_word[a["word"]] = b
    assert counts == {"AAA": 7, "RAR": 240, "RRA": 8, "RRR": 256}
    assert len(old) == 574
    assert {(x["suite"], x["word"]) for x in old} == (
        {("slide", w) for w in words} | {("exact", w) for w in words[:63]})
    for entry in old:
        b = by_word[entry["word"]]
        p = entry["suite"] + "_"
        assert entry["trace"] == b[p+"prototype"]
        assert entry["steps"] == b[p+"steps"]
        assert entry["trace_micro"] == b[p+"micro"]
    print("511 ordered inputs, 574 earlier pairs matched.", dict(sorted(counts.items())))


if __name__ == "__main__":
    main()
