"""Extensión de las 82 variantes a dos colecciones de procesamiento de datos."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from .programs import BOUND, FILES, HERE, collection, prefix, prepared
from replication.study_external import (LIMIT, MODEL_HASH, SCORES, compare, digest, pilot,
                                        summarize, variants)

JAR_HASH = "a22c095ddc56b18163e8ebeeef165b3a04cb570f35eb46b96105166e06c99406"
STAGES = (32, BOUND)
HEADER = ["family", "program", "case", "operator", "variant", "ref_end", "u_end",
          "ref_steps", "u_steps", *SCORES, "first", "fields", "prefix_diff"]


def run(jar, path, inputs, tmp):
    cmd = ["java", "-Xmx768m", "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8",
           f"-Dmtu.steps={BOUND}", f"-Dmtu.micro={LIMIT}", "-cp", str(jar),
           str(HERE.parent / "tools" / "TraceJflap.java"), str(path), str(inputs)]
    rows = defaultdict(list)
    with (tmp / "traces.tsv").open("w+b") as stream:
        subprocess.run(cmd, stdout=stream, check=True)
        stream.seek(0)
        for r in csv.DictReader(io.TextIOWrapper(stream, encoding="utf8"), delimiter="\t"):
            rows[r["id"]].append((tuple(r[k] for k in pilot.FIELDS), int(r["micro"])))
    return rows


def controls(jar, tmp, out, inputs, cases):
    pilot.tsv(inputs, ["id", "input"], [(k, m.encode(w)) for k, m, w, _, _ in cases])
    base = run(jar, pilot.MODEL, inputs, tmp)
    assert set(base) == {k for k, *_ in cases}
    checks = []
    for k, m, word, output, trace in cases:
        observed = [cfg for cfg, _ in base[k]]
        ref = prefix(trace, BOUND)
        assert ref == observed, (k, pilot.first_difference(ref, observed))
        end32 = prefix(observed, 32)[-1]
        checks.append([k, word, output or "lambda", trace[-1][0], trace[-1][4], end32[1],
                       ref[-1][1], len(ref), base[k][-1][1], sha256(m.encode(word).encode()).hexdigest()])
    pilot.tsv(out / "baseline.tsv",
              ["case", "input", "expected_output", "direct_steps_to_halt", "direct_cells",
               "phase32", "phase64", "views64", "micro64", "encoding_sha256"], checks)
    clean = {str(b): {"views": sum(len(prefix(t, b)) for t in base.values()),
                      "end": dict(Counter(prefix(t, b)[-1][0][1] for t in base.values()))}
             for b in STAGES}
    print("Control limpio:", clean, flush=True)
    return clean


def analyze(bound, cases, names, traces, out):
    rows, witnesses = [], []
    for name in names:
        for case, _, _, _, direct in cases:
            program = case.split("_")[0]
            family = collection(program)
            ref = prefix(direct, bound)
            got = [cfg for cfg, _ in prefix(traces[name+"/"+case], bound)]
            flags, first, fields, seen = compare(ref, got)
            data = [family, program, case, name.split("_")[0], name, ref[-1][1], got[-1][1],
                    ref[-1][0], got[-1][0], *flags, first, fields, int(seen)]
            rows.append(dict(zip(HEADER, data, strict=True)))
            if flags[2] == 0 and flags[-1] == 1:
                i = next(i for i, (x, y) in enumerate(zip(ref, got)) if x != y)
                for source, trajectory in (("reference", ref), ("variant", got)):
                    for point, pos in (("first", i), ("terminal", -1)):
                        witnesses.append([name, case, source, point, *trajectory[pos]])
    pilot.tsv(out / f"pairs{bound}.tsv", HEADER, (r.values() for r in rows))
    pilot.tsv(out / f"witnesses{bound}.tsv",
              ["variant", "case", "source", "point", *pilot.FIELDS], witnesses)
    summary = {"pooled": summarize(rows)}
    assert len(witnesses) == 4*summary["pooled"]["extra_pairs"]
    for group in ("family", "program", "operator"):
        summary[group] = {g: summarize([r for r in rows if r[group] == g])
                          for g in sorted({r[group] for r in rows})}
    print(bound, summary["pooled"], flush=True)
    return summary


def experiment(jar, out, tmp, local=None):
    assert digest(pilot.MODEL) == MODEL_HASH and digest(jar) == JAR_HASH
    cases = list(prepared(local))
    assert len(cases) == len({entry[0] for entry in cases}) == 127
    assert len({m for _, m, *_ in cases}) == len(FILES) == 7
    inputs = tmp / "encoded.tsv"
    out.mkdir(exist_ok=True, parents=True)
    clean = controls(jar, tmp, out, inputs, cases)
    folder = tmp / "variants"
    names = variants(folder)
    hashes = [(name, digest(folder / (name+".jff"))) for name in names]
    # Confirmar que la familia de tratamientos no se ha modificado.
    fixed = HERE.parent / "replication" / "results" / "variants.tsv"
    with fixed.open(encoding="utf-8") as fh:
        expected = [(r["variant"], r["xml_sha256"]) for r in csv.DictReader(fh, delimiter="\t")]
    assert hashes == expected and len(names) == 82
    traces = run(jar, folder, inputs, tmp)
    assert len(traces) == len(names)*len(cases)
    summary = dict(model=MODEL_HASH, jar=JAR_HASH, micro_limit=LIMIT, cases=len(cases),
                   programs=len(FILES), variants=len(names), clean=clean,
                   max_micro=max(t[-1][1] for t in traces.values()))
    for b in STAGES:
        summary[str(b)] = analyze(b, cases, names, traces, out)
    (out / "summary.json").write_bytes((json.dumps(summary, indent=2)+"\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jar", type=Path)
    parser.add_argument("--local", type=Path, help="Carpeta con las siete fuentes originales")
    parser.add_argument("--out", type=Path, default=HERE / "results")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Ejecutar Python sin -O")
    scratch = HERE / "run"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=scratch) as d:
        tmp = Path(d)
        output = tmp / "repeat" if args.verify else args.out
        experiment(args.jar.resolve(strict=True), output, tmp, args.local)
        if args.verify:
            assert {p.name for p in output.iterdir()} == {p.name for p in args.out.iterdir()}
            for f in output.iterdir():
                assert f.read_bytes() == (args.out / f.name).read_bytes(), f.name
            print("Repetición idéntica byte por byte")
