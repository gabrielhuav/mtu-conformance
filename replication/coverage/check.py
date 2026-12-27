"""Cobertura e infección post hoc. Ejecutar desde la raíz con python -B -m replication.coverage.check."""
import argparse
import csv
import io
import json
import os
import subprocess
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from replication.programs import BOUND, prepared
from replication.study_external import LIMIT, MODEL_HASH, RESULTS, ROOT, SCORES, digest, pilot, variants

HERE = Path(__file__).resolve().parent


def read(name):
    with (RESULTS / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def guards(tmp):
    hashes = {r["variant"]: r["xml_sha256"] for r in read("variants.tsv")}
    xml = ET.parse(pilot.MODEL)
    phases = {s.get("id"): s.get("name") for s in xml.findall(".//state")}
    rules = xml.findall(".//transition")
    def symbols(rule):
        return "".join(rule.find(f"read[@tape='{i}']").text or "_" for i in range(1, 5))

    # Evita falsas activaciones por solapamiento con otras filas del mismo estado.
    for i, rule in enumerate(rules):
        assert len(symbols(rule)) == 4
        for other in rules[:i]:
            if rule.findtext("from") == other.findtext("from"):
                assert any(a != b and "~" not in (a, b) for a, b in zip(symbols(rule), symbols(other)))
    names = variants(tmp / "variants")
    assert len(names) == 82 and set(names) == set(hashes)
    for name in names:
        path = tmp / "variants" / (name + ".jff")
        assert digest(path) == hashes[name]
        alt = ET.parse(path).findall(".//transition")
        [(old, new)] = [(a, b) for a, b in zip(rules, alt, strict=True)
                        if ET.tostring(a) != ET.tostring(b)]
        state = old.findtext("from")
        assert state == new.findtext("from") and phases[state].lower() == name.split("_")[0]
        assert [ET.tostring(x) for x in old.findall("read")] == [ET.tostring(x) for x in new.findall("read")]
        yield name, state, symbols(old)


def measure(tmp, jar):
    assert digest(jar) == "a22c095ddc56b18163e8ebeeef165b3a04cb570f35eb46b96105166e06c99406"
    assert digest(pilot.MODEL) == MODEL_HASH
    base = {r["case"]: r for r in read("baseline.tsv")}
    inputs = [(k, m.encode(w)) for k, m, w, _, _ in prepared()]
    assert len(base) == len(inputs) == 83 and set(base) == {k for k, _ in inputs}
    for k, encoded in inputs:
        assert sha256(encoded.encode()).hexdigest() == base[k]["encoding_sha256"]
    pilot.tsv(tmp / "cases.tsv", ["id", "input"], inputs)
    rules = list(guards(tmp))
    pilot.tsv(tmp / "guards.tsv", ["variant", "state", "guard"], rules)
    subprocess.run(["javac", "-encoding", "UTF-8", "-d", tmp, "-cp", jar,
                    ROOT / "tools/TraceJflap.java", HERE / "Coverage.java"], check=True)
    output = subprocess.check_output(["java", "-Xmx768m", "-Djava.awt.headless=true",
                                      f"-Dmtu.steps={BOUND}", f"-Dmtu.micro={LIMIT}",
                                      "-cp", os.pathsep.join(map(str, (tmp, jar))), "Coverage",
                                      pilot.MODEL, tmp], encoding="utf8")
    visits = {}
    for row in csv.DictReader(io.StringIO(output), delimiter="\t"):
        k = row["case"]
        assert row["micro"] == base[k]["micro"] and row["end"] == base[k]["end_at_bound"]
        visits[row["variant"], k] = row
    assert set(visits) == {(v, k) for v, _, _ in rules for k in base}
    pairs = read("pairs.tsv")
    for p in pairs:
        r = visits.pop((p["variant"], p["case"]))
        active = int(r["hits"]) > 0
        assert active == (0 < int(r["first_micro"]) <= int(r["micro"]))
        assert not r["delta"] or active
        observed = p["prefix_diff"] == "1" or any(p[s] == "1" for s in SCORES)
        assert not observed or (active and r["delta"]), (p, r)
        if p["all"] == "NA":
            status = "cut_prefix_diff" if observed else "cut_active" if active else "cut_inactive"
        else:
            status = "detected" if observed else "active_undetected" if active else "inactive"
        p.update(hits=int(r["hits"]), first_micro=int(r["first_micro"]), delta=r["delta"], status=status)
    assert not visits
    return pairs, rules


def summary(rows):
    active = {r["variant"] for r in rows if r["hits"]}
    complete = [r for r in rows if r["hits"] and r["all"] != "NA"]
    evaluable = {r["variant"] for r in complete}
    detected = {r["variant"] for r in complete if r["all"] == "1"}
    return dict(pairs=dict(sorted(Counter(r["status"] for r in rows).items())),
                active_pairs=sum(bool(r["hits"]) for r in rows),
                infected_pairs=sum(bool(r["delta"]) for r in rows),
                complete_active_pairs=len(complete),
                complete_detections={s: sum(r[s] == "1" for r in complete) for s in SCORES},
                active_variants=len(active), complete_active_variants=len(evaluable),
                detected_variants=len(detected),
                inactive=sorted({r["variant"] for r in rows} - active),
                active_only_censored=sorted(active - evaluable),
                active_evaluable_undetected=sorted(evaluable - detected))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, required=True)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Se requieren comprobaciones activas")
    with TemporaryDirectory(prefix="mtu-coverage-") as folder:
        tmp = Path(folder)
        pairs, rules = measure(tmp, args.jar.resolve())
        active = {r["variant"] for r in pairs if r["hits"]}
        result = dict(bound=BOUND, distinct_guards=len({(s, g) for _, s, g in rules}),
                      active_guards=len({(s, g) for v, s, g in rules if v in active}),
                      pooled=summary(pairs), operators={op: summary([r for r in pairs if r["operator"] == op])
                                                       for op in sorted({r["operator"] for r in pairs})})
        print(json.dumps(result["pooled"], indent=2))
        fields = ["variant", "case", "hits", "first_micro", "delta", "status"]
        pilot.tsv(tmp / "coverage.tsv", fields, [[r[k] for k in fields] for r in pairs])
        (tmp / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8", newline="\n")
        for name in ("guards.tsv", "coverage.tsv", "summary.json"):
            if args.verify:
                assert (HERE / name).read_text(encoding="utf8") == (tmp / name).read_text(encoding="utf8"), name
            else:
                (HERE / name).write_bytes((tmp / name).read_bytes())


if __name__ == "__main__":
    main()
