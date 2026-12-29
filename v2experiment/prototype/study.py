"""Replicate the prototype arm with JFLAP 7.1, JDK 21 and Python 3.12."""
import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from replication.coverage.check import guards
from replication.study_external import LIMIT, MODEL_HASH, ROOT, compare, digest, pilot
from v2experiment.selection import S, prepared

HERE = Path(__file__).resolve().parent
JAR_HASH = "a22c095ddc56b18163e8ebeeef165b3a04cb570f35eb46b96105166e06c99406"
MANIFEST = HERE.parent / "programs.tsv"
SCORES = ("D", "F", "FC", "T", "E", "A")
HEADER = ("program", "case", "variant", "operator", "active", "ref_end", "u_end",
          "ref_steps", "u_steps", *SCORES, "first", "fields", "prefix_diff", "status",
          "micro", "views", "counter_checks", "counter_disagreements", "control", "incident")


@dataclass
class Run:
    end: str
    steps: int
    micro: int
    phase: str
    checks: int
    disagreements: int
    incident: str
    views: list


def records(path):
    """Stream the valid prefix and explicit closing record for each run in order."""
    views = []
    with path.open(encoding="utf8") as log:
        for line in log:
            row = line.rstrip("\n").split("\t")
            if row[0] == "V":
                assert len(row) == 8 and int(row[1]) == len(row[6])
                views.append(tuple(row[1:7]))
                continue
            kind, variant, case, end, steps, micro, phase, checks, disagreements, note = row
            assert kind == "R"
            run = Run(end, int(steps), int(micro), phase, int(checks), int(disagreements), note, views)
            if end in ("A", "R", "BOUND"):
                assert not note and run.disagreements == 0 and run.checks == len(views)
                assert views[-1][:2] == (steps, {"A": "ACCEPT", "R": "REJECT", "BOUND": "READY"}[end])
                assert (end != "BOUND" or run.steps == S) and run.steps <= S
            else:
                assert note and end in ("INVALID", "LIMIT", "STUCK", "ERROR")
            yield (variant, case), run
            views = []
        assert not views, "Incomplete Java log"


def score(ref, run):
    """Retain observable prefix differences on open or malformed runs."""
    obs = run.views
    if run.end not in ("A", "R"):
        for x, y in zip(ref, obs):
            if x != y:
                fields = ",".join(k for k, a, b in zip(pilot.FIELDS, x, y) if a != b)
                return ["NA"] * 6, x[0], fields, 1
        return ["NA"] * 6, "", "", 0
    old, first, fields, seen = compare(ref, obs)
    d, f, t, *_, a = old
    fc = int(f or int(ref[-1][0]) != run.steps)
    e = int(t or ref[0] != obs[0])
    assert d <= f <= fc <= t <= e <= a
    assert a == int(seen)
    return [d, f, fc, t, e, a], first, fields, int(seen)


def clean(cases, tmp):
    base = dict(records(tmp / "clean.log"))
    assert len(base) == len(cases)
    for case, _, _, steps, ref in cases:
        run = base["clean", case]
        assert run.views == ref and run.end == "A" and run.steps == steps, (case, run.incident)
    return {case: run for (_, case), run in base.items()}


def read_coverage(tmp, base):
    with (tmp / "coverage.tsv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    active = {}
    for row in rows:
        case, variant = row["case"], row["variant"]
        assert row["end"] == base[case].phase and int(row["micro"]) == base[case].micro
        hits, first = int(row["hits"]), int(row["first_micro"])
        assert (0 < first <= base[case].micro) == (hits > 0)
        assert not row["delta"] or hits
        active[variant, case] = int(hits > 0)
    assert len(active) == len(rows)
    return rows, active


def summarize(rows):
    active = [r for r in rows if r["active"]]
    complete = [r for r in active if r["status"] == "complete"]
    return {
        "attempts": len(rows), "active": len(active),
        "active_variants": len({r["variant"] for r in active}),
        "status": dict(Counter(r["status"] for r in rows)),
        "active_status": dict(Counter(r["status"] for r in active)),
        "active_complete": len(complete),
        "detections": {k: sum(r[k] for r in complete) for k in SCORES},
        "detected_variants": {k: len({r["variant"] for r in complete if r[k]}) for k in SCORES},
        "detected_programs": {k: len({r["program"] for r in complete if r[k]}) for k in SCORES},
        "open_prefix_diff": sum(r["A"] == "NA" and r["prefix_diff"] for r in rows),
        "checks": sum(r["counter_checks"] for r in rows),
        "disagreements": sum(r["counter_disagreements"] for r in rows),
        "max_micro": max(r["micro"] for r in rows),
    }


def analyze(cases, tmp, out):
    base = clean(cases, tmp)
    coverage, active = read_coverage(tmp, base)
    names = sorted({v for v, _ in active})
    assert len(names) == 82 and len(active) == 82 * len(base)
    rows, witnesses, incidents = [], [], []
    stream = records(tmp / "variants.log")
    for name in names:
        for case, _, _, n, ref in cases:
            key, run = next(stream)
            assert key == (name, case), key
            flags, first, fields, seen = score(ref, run)
            status = "complete" if run.end in ("A", "R") else run.end
            values = (case, case, name, name.split("_")[0], active[key], "A", run.end, n, run.steps,
                      *flags, first, fields, seen, status, run.micro, len(run.views), run.checks,
                      run.disagreements, run.phase, run.incident)
            rows.append(dict(zip(HEADER, values, strict=True)))
            if run.incident:
                incidents.append([case, name, run.end, run.steps, run.micro, run.phase, run.incident])
            if not active[key] and not run.incident:
                assert run.views == ref and run.micro == base[case].micro
            # Retain the first discrepancy and both endpoints for all A-minus-F pairs.
            if flags[1] == 0 and flags[-1] == 1:
                i = next(i for i, (x, y) in enumerate(zip(ref, run.views)) if x != y)
                for source, trace in (("reference", ref), ("variant", run.views)):
                    for point, pos in (("first", i), ("terminal", -1)):
                        witnesses.append([case, name, source, point, *trace[pos]])
    assert next(stream, None) is None
    out.mkdir(parents=True, exist_ok=True)
    pilot.tsv(out / "baseline.tsv",
              ["case", "word", "steps", "end", "views", "micro", "counter_checks",
               "counter_disagreements", "encoding_sha256"],
              ([k, w, n, base[k].end, len(ref), base[k].micro, base[k].checks, base[k].disagreements,
                sha256(m.encode(w).encode()).hexdigest()] for k, m, w, n, ref in cases))
    pilot.tsv(out / "coverage.tsv", coverage[0].keys(), (v.values() for v in coverage))
    pilot.tsv(out / "variants.tsv", ["variant", "xml_sha256"],
              ([v, digest(tmp / "variants" / (v + ".jff"))] for v in names))
    pilot.tsv(out / "pairs.tsv", HEADER, (r.values() for r in rows))
    pilot.tsv(out / "incidents.tsv", ["case", "variant", "status", "steps", "micro", "phase", "note"],
              incidents)
    pilot.tsv(out / "witnesses.tsv", ["case", "variant", "source", "point", *pilot.FIELDS], witnesses)
    summary = dict(model=MODEL_HASH, jar=JAR_HASH, manifest=digest(MANIFEST), bound=S, micro_limit=LIMIT,
                   programs=len(cases), variants=len(names), clean_views=sum(r.checks for r in base.values()),
                   clean_disagreements=sum(r.disagreements for r in base.values()),
                   infected=sum(bool(r["delta"]) for r in coverage), incidents=len(incidents),
                   pooled=summarize(rows))
    (out / "summary.json").write_bytes((json.dumps(summary, indent=2) + "\n").encode())
    print(json.dumps(summary, indent=2), flush=True)


def experiment(jar, tmp, out):
    assert S == 64 and LIMIT == 100_000
    assert digest(jar) == JAR_HASH and digest(pilot.MODEL) == MODEL_HASH
    assert digest(MANIFEST) == "9f410e3d6e7012d081a96a22200d45b273b26d1d62325f66095c90b82ee0ea72"
    cases = list(prepared())
    assert len(cases) == len({m for _, m, *_ in cases}) == 204
    pilot.tsv(tmp / "cases.tsv", ["id", "input"], ([k, m.encode(w)] for k, m, w, *_ in cases))
    # The archived guard generator verifies all 82 hashes and single-site edits.
    pilot.tsv(tmp / "guards.tsv", ["variant", "state", "guard"], guards(tmp))
    subprocess.run(["javac", "-encoding", "UTF-8", "-d", tmp, "-cp", jar,
                    ROOT / "tools/TraceJflap.java", ROOT / "replication/coverage/Coverage.java",
                    HERE / "Observe.java"], check=True)
    java = ["java", "-Xmx768m", "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8",
            f"-Dmtu.steps={S}", f"-Dmtu.micro={LIMIT}", "-cp", os.pathsep.join(map(str, (tmp, jar)))]
    subprocess.run([*java, "Observe", pilot.MODEL, tmp / "cases.tsv", tmp / "clean.log"], check=True)
    base = clean(cases, tmp)
    print(f"Verified {len(base)} clean runs, {sum(r.checks for r in base.values())} views", flush=True)
    with (tmp / "coverage.tsv").open("wb") as f:
        subprocess.run([*java, "Coverage", pilot.MODEL, tmp], stdout=f, check=True)
    subprocess.run([*java, "Observe", tmp / "variants", tmp / "cases.tsv", tmp / "variants.log"],
                   check=True)
    analyze(cases, tmp, out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=HERE / "results")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run with assertions enabled")
    (HERE / "run").mkdir(exist_ok=True)
    # Keep the raw runs for diagnosis if a process or invariant fails.
    scratch = TemporaryDirectory(dir=HERE / "run", delete=False)
    tmp = Path(scratch.name)
    try:
        out = tmp / "repeat" if args.verify else args.out
        experiment(args.jar.resolve(strict=True), tmp, out)
        if args.verify:
            assert {p.name for p in out.iterdir()} == {p.name for p in args.out.iterdir()}
            for p in out.iterdir():
                assert p.read_bytes() == (args.out / p.name).read_bytes(), p.name
            print("All files byte-identical")
    except BaseException:
        print(f"Execution interrupted. Retained raw records in {tmp}", flush=True)
        raise
    scratch.cleanup()


if __name__ == "__main__":
    main()
