"""Exploración posterior. Contrasta la regla de palíndromos con 511 palabras y las 82 variantes."""
from dataclasses import replace
from pathlib import Path
import argparse
import csv
import json
from tempfile import TemporaryDirectory

from .programs import translate, reference
from .study_external import (RESULTS, ROOT, SCORES, pilot, run, variants,
                             compare, summarize, digest, MODEL_HASH)

OUT = Path(__file__).parent / "sensitivity"


def fixed_table(m):
    # El comodín no blanco se expande a tres símbolos. La transición de blanco es explícita.
    updated = tuple((q,a,b,d, "4i" if q=="4i" and a!="B" else t) for q,a,b,d,t in m.rules)
    assert [(q,a,d,t) for q,a,b,d,t in m.rules if q=="4i" and a!="B"] == [
        ("4i", a, "L", "5i") for a in "01X"]
    return replace(m, rules=updated)


def parse(path):
    with path.open(encoding="utf8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main(jar, out):
    assert digest(pilot.MODEL) == MODEL_HASH
    assert digest(jar) == json.loads((RESULTS/"summary.json").read_text())["jar"]
    src = parse(ROOT/"source_case/results/cases.tsv")
    original = translate("palindrome2")
    fixed = fixed_table(original)
    machines = {"published": original, "hypothesis": fixed}
    inputs = {}
    references = {}
    sums = {name: dict(cases=0, views=0, steps=0, micro=0, task_errors=0)
            for name in machines}
    short = {}
    for row in src:
        version, label = row["version"], row["word"]
        machine = machines[version]
        word = "" if label == "lambda" else label
        tag = version + "_" + label
        ref = list(reference(machine, word))
        assert ref[-1][1] in ("ACCEPT", "REJECT")
        assert ref[-1][0] == row["steps"] and ref[-1][1][0] == row["observed"], tag
        expected = "A" if word == word[::-1] else "R"
        assert expected == row["expected"]
        references[tag] = ref
        inputs[tag] = machine.encode(word)
        if version=="hypothesis" and len(word)<=4:
            short["pal_"+(word or "empty")] = tag
        s = sums[version]
        s["cases"] += 1
        s["views"] += len(ref)
        s["steps"] += int(ref[-1][0])
        s["task_errors"] += int(row["observed"] != expected)
    assert len(src)==len(inputs)==1022 and len(short)==31
    published = {(r["case"],r["variant"]):r for r in parse(RESULTS/"pairs.tsv")
                 if r["program"] == "pal"}
    assert set(short) == {k[0] for k in published}
    with TemporaryDirectory() as td:
        tmp = Path(td)
        path = tmp/"cases.tsv"
        pilot.tsv(path, ["id","input"], inputs.items())
        clean = run(jar, pilot.MODEL, path, tmp)
        assert set(clean)==set(inputs)
        for tag, ref in references.items():
            assert [c for c, _ in clean[tag]] == ref, tag
            sums[tag.split("_")[0]]["micro"] += clean[tag][-1][1]
        print("Cross-checked two versions", sums, flush=True)
        folder = tmp/"variants"
        names = variants(folder)
        hashes = {x["variant"]: x["xml_sha256"] for x in parse(RESULTS/"variants.tsv")}
        assert hashes == {name:digest(folder/(name+".jff")) for name in names}
        pilot.tsv(path, ["id","input"], [(k, inputs[t]) for k,t in short.items()])
        traces = run(jar, folder, path, tmp)
        assert len(traces) == len(names)*len(short)
        rows = []
        header = ["program", "case", "variant", *SCORES, "first", "fields", "prefix_diff"]
        for name in names:
            for key, tag in short.items():
                got = [s for s, _ in traces[name+"/"+key]]
                flags, first, fields, seen = compare(references[tag], got)
                row = ["pal_fixed", key, name, *flags, first, fields, int(seen)]
                rows.append(dict(zip(header, row, strict=True)))
    sums["hypothesis_variants"] = summarize(rows)
    old = {k for k,r in published.items() if r["all"]=="1" and r["terminal"]=="0"}
    new = {(r["case"], r["variant"]) for r in rows if r["all"]==1 and r["terminal"]==0}
    assert len(rows) == len(published) == 2542
    common = [(published[r["case"],r["variant"]], r) for r in rows]
    matched = [(a,b) for a,b in common if a["all"]!="NA" and b["all"]!="NA"]
    sums["overlap"] = {"completed_in_both_versions":len(matched),
                       "only_published_complete":sum(a["all"]!="NA" and b["all"]=="NA" for a,b in common),
                       "only_hypothesis_complete":sum(a["all"]=="NA" and b["all"]!="NA" for a,b in common),
                       "extra_in_both":len(old&new), "extra_only_published":sorted(old-new),
                       "extra_only_hypothesis":sorted(new-old)}
    for pos, label in enumerate(("published","hypothesis")):
        sums["overlap"][label+"_detections"] = {k:sum(int(v[pos][k]) for v in matched) for k in SCORES}
    out.mkdir(parents=True, exist_ok=True)
    pilot.tsv(out/"fixed_pairs.tsv", header, (r.values() for r in rows))
    (out/"summary.json").write_bytes((json.dumps(sums,indent=2)+"\n").encode())
    print(json.dumps(sums["overlap"]))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("jar", type=Path)
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    if not __debug__:
        p.error("Se requieren aserciones activas")
    if args.verify:
        with TemporaryDirectory() as td:
            main(args.jar, Path(td))
            for f in Path(td).iterdir():
                assert f.read_bytes() == (OUT/f.name).read_bytes(), f.name
        print("Byte-identical")
    else:
        main(args.jar, OUT)
