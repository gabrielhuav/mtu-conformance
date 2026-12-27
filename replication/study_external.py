"""Reproduce el protocolo f02f937. Ejecutar desde la raíz con python -m replication.study_external."""
import argparse
import csv
import io
import json
import subprocess
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from .programs import BOUND, prepared

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import study as pilot

RESULTS = Path(__file__).resolve().parent / "results"
LIMIT = 100_000
SCORES = ("decision", "configuration", "terminal", "every4", "every2", "no_initial", "all")
MODEL_HASH = "fcf895c0473b93b0962632c863e1823ddf929f3a259d2671703cbce046cb05c9"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def variants(folder):
    names = pilot.mutants(folder)
    xml = ET.parse(pilot.MODEL)
    by_id = {s.get("id"): s.get("name") for s in xml.findall(".//state")}
    by_name = {v: k for k, v in by_id.items()}
    for tr in xml.findall(".//transition"):
        phase = by_id[tr.findtext("from")]
        key = tr.findtext("read[@tape='1']")
        if phase == "COPY" and key in ("0", "1", "X"):
            field = tr.find("write[@tape='2']")
            options = "01X"
        elif phase in ("LOAD", "UPDATE") and key in ("0", "1"):
            field = tr.find("write[@tape='3']")
            if phase == "UPDATE":
                key += tr.findtext("read[@tape='3']")
            options = "01"
        elif phase == "READ":
            key += tr.findtext("read[@tape='2']") or "B"
            field = tr.find("to")
            options = (by_name["BACK"], by_name["SKIP"])
        else:
            continue
        old = field.text
        assert old in options
        for value in options:
            if value == old:
                continue
            name = phase.lower() + "_" + key + "_" + (by_id[value] if phase == "READ" else value)
            assert name not in names
            names.append(name)
            field.text = value
            (folder / (name+".jff")).write_bytes(ET.tostring(xml.getroot(), encoding="utf-8",
                                                           xml_declaration=True) + b"\n")
            field.text = old
    assert Counter(name.split("_")[0] for name in names) == {
        "move": 6, "write": 48, "copy": 6, "load": 2, "update": 4, "read": 16}
    assert len({digest(f) for f in folder.glob("*.jff")}) == len(names)
    return sorted(names)


def run(jar, path, inputs, tmp):
    cmd = ["java", "-Xmx768m", "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8",
           f"-Dmtu.steps={BOUND}", f"-Dmtu.micro={LIMIT}", "-cp", str(jar),
           str(ROOT / "tools/TraceJflap.java"), str(path), str(inputs)]
    with (tmp / "trace.tsv").open("w+b") as stream:
        subprocess.run(cmd, stdout=stream, check=True)
        stream.seek(0)
        rows = defaultdict(list)
        for r in csv.DictReader(io.TextIOWrapper(stream, encoding="utf8"), delimiter="\t"):
            rows[r["id"]].append((tuple(r[k] for k in pilot.FIELDS), int(r["micro"])))
        return dict(rows)


def compare(ref, got):
    # Si un lado se corta, observar exclusivamente el prefijo disponible en ambos.
    end = ref[-1], got[-1]
    done = all(cfg[1] != "READY" for cfg in end)
    diff = [(i, a, b) for i, (a, b) in enumerate(zip(ref, got)) if a != b]
    if diff:
        _, x, y = diff[0]
        first = x[0]
        fields = ",".join(k for k, a, b in zip(pilot.FIELDS, x, y) if a != b)
    else:
        first, fields = "", ""
    if not done:
        return ["NA"] * len(SCORES), first, fields, bool(diff)
    a, b = end
    terminal = a != b
    flags = [a[1] != b[1], a[1:5] != b[1:5], terminal]
    for stride in (4, 2):
        flags.append(terminal or any(int(x[0]) % stride == 0 for _, x, _ in diff))
    flags += [terminal or any(i > 0 for i, _, _ in diff), terminal or bool(diff)]
    assert flags[0] <= flags[1] <= flags[2] <= flags[3] <= flags[4] <= flags[-1]
    assert flags[2] <= flags[5] <= flags[-1]
    assert flags[-1] == (ref != got)
    return list(map(int, flags)), first, fields, bool(diff)


def summarize(rows):
    usable = [r for r in rows if r["terminal"] != "NA"]
    extra = [r for r in usable if r["all"] and not r["terminal"]]
    detected = {k: {r["variant"] for r in usable if r[k]} for k in SCORES}
    return {
        "total": len(rows), "completed": len(usable), "censored": len(rows)-len(usable),
        "different_before_cut": sum(r["terminal"] == "NA" and r["prefix_diff"] for r in rows),
        "pairs": {k: sum(r[k] for r in usable) for k in SCORES},
        "variants": {k: len(v) for k, v in detected.items()},
        "extra_pairs": len(extra),
        "variants_with_extra_pair": len({r["variant"] for r in extra}),
        "variants_only_stepwise": sorted(detected["all"] - detected["terminal"]),
        "programs_with_extra_pair": sorted({r["program"] for r in extra}),
    }


def experiment(jar, out):
    assert digest(pilot.MODEL) == MODEL_HASH
    assert digest(jar) == "a22c095ddc56b18163e8ebeeef165b3a04cb570f35eb46b96105166e06c99406"
    cases = list(prepared())
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="mtu-external-") as directory:
        tmp = Path(directory)
        inputs = tmp / "encoded.tsv"
        pilot.tsv(inputs, ["id", "input"], [(k, m.encode(w)) for k, m, w, _, _ in cases])
        base = run(jar, pilot.MODEL, inputs, tmp)
        assert len(base) == len(cases)
        checks = []
        for k, m, word, steps, ref in cases:
            observed = [state for state, _ in base[k]]
            assert ref == observed, (k, pilot.first_difference(ref, observed))
            agrees = k not in ("pal_0010", "pal_1011")
            checks.append([k, word or "lambda", steps, int(agrees), ref[-1][1], len(ref),
                           base[k][-1][1], sha256(m.encode(word).encode()).hexdigest()])
        pilot.tsv(out/"baseline.tsv", ["case", "input", "direct_steps_to_halt", "task_agrees",
                  "end_at_bound", "views", "micro", "encoding_sha256"], checks)
        print("Clean reference matched", len(checks), "cases", sum(map(len, base.values())), "views", flush=True)
        folder = tmp / "variants"
        names = variants(folder)
        pilot.tsv(out/"variants.tsv", ["variant", "xml_sha256"],
                  [(name, digest(folder / (name+".jff"))) for name in names])
        traces = run(jar, folder, inputs, tmp)
        assert len(traces) == len(cases)*len(names)
        rows, witnesses = [], []
        header = ["family", "program", "case", "operator", "variant", "ref_end", "u_end",
                  "ref_steps", "u_steps", *SCORES, "first", "fields", "prefix_diff"]
        for name in names:
            for k, m, word, steps, ref in cases:
                family = k.split("_")[0]
                program = k if family.startswith("bb") else family
                op = name.split("_")[0]
                got = [s for s, _ in traces[name+"/"+k]]
                flags, first, fields, seen = compare(ref, got)
                row = [family, program, k, op, name, ref[-1][1], got[-1][1], ref[-1][0],
                       got[-1][0], *flags, first, fields, int(seen)]
                rows.append(dict(zip(header, row, strict=True)))
                if flags[2] == 0 and flags[-1] == 1:
                    i = next(i for i, (x,y) in enumerate(zip(ref, got)) if x != y)
                    for source, trajectory in (("reference", ref), ("variant", got)):
                        for stage, pos in (("first", i), ("terminal", -1)):
                            witnesses.append([name, k, source, stage, *trajectory[pos]])
        pilot.tsv(out/"pairs.tsv", header, (r.values() for r in rows))
        pilot.tsv(out/"witnesses.tsv", ["variant", "case", "source", "point", *pilot.FIELDS], witnesses)
        summary = dict(model=digest(pilot.MODEL), jar=digest(jar), bound=BOUND,
                       micro_limit=LIMIT, cases=len(cases), programs=len(set(m for _,m,*_ in cases)),
                       variants=len(names), clean_views=sum(map(len, base.values())),
                       pooled=summarize(rows))
        for group in ("family", "operator"):
            summary[group] = {g: summarize([r for r in rows if r[group] == g])
                              for g in sorted(set(r[group] for r in rows))}
        (out/"summary.json").write_bytes((json.dumps(summary, indent=2)+"\n").encode())
        print(json.dumps(summary["pooled"]), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("jar", type=Path)
    p.add_argument("--verify", action="store_true")
    p.add_argument("--out", type=Path, default=RESULTS)
    args = p.parse_args()
    if not __debug__:
        p.error("Se requieren aserciones activas")
    if args.verify:
        with TemporaryDirectory(prefix="verify-external-") as td:
            dest = Path(td)
            experiment(args.jar, dest)
            assert sorted(f.name for f in dest.iterdir()) == sorted(f.name for f in args.out.iterdir())
            for f in sorted(dest.iterdir()):
                assert f.read_bytes() == (args.out/f.name).read_bytes(), f.name
            print("Byte-identical")
    else:
        experiment(args.jar, args.out)


if __name__ == "__main__":
    main()
