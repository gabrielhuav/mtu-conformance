"""Réplica de mutaciones unarias según architecture/plan.md."""
import argparse
import csv
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from observables.check import HASHES, View, observations, require, rico, tsv
from replication.programs import BOUND, prepared, reference

LIMIT = 100_000
SCORES = ("decision", "configuration", "terminal", "all")


def interventions(path, folder):
    """Localiza los campos una sola vez sobre el XML original. Los cambios los aplica Run.java."""
    xml = ET.parse(path)
    names = {s.get("id"): s.get("name") for s in xml.findall(".//state")}
    ids = {v: k for k, v in names.items()}
    directions = {"L": ("M2", "M4"), "R": ("S1", "M3"), "S": ("S1", "M6")}
    guards, edits = {}, []
    for i, tr in enumerate(xml.findall(".//transition")):
        phase = names[tr.findtext("from")]
        dest = names[tr.findtext("to")]
        reads = "".join(tr.find(f"read[@tape='{j}']").text or "_" for j in range(1, 5))
        for tape in (2, 3, 4):
            bit = tr.find(f"write[@tape='{tape}']").text
            if bit in ("0", "1") and bit != reads[tape-1]:
                guards[i] = (phase, reads)
                for op, new in (("flip", str(1-int(bit))), ("erase", "_")):
                    edits.append((f"{op}_{i:03d}", i, "write", tape, bit, new))
        for d, arc in directions.items():
            if (phase, dest) == arc:
                guards[i] = (phase, reads)
                for other, (_, target) in directions.items():
                    if d != other:
                        edits.append((f"move_{d}_{other}", i, "to", "", ids[dest], ids[target]))
    require(len(guards) == 25 and len(edits) == len({e[0] for e in edits}) == 50, "Operadores")
    tsv(folder / "guards.tsv", ["row", "phase", "reads"],
        [(i, phase, reads) for i, (phase, reads) in guards.items()])
    tsv(folder / "edits.tsv", ["variant", "row", "field", "tape", "old", "new"], edits)
    return {name: str(i) for name, i, *_ in edits}


def run(paths, tmp, cases, mode, bound):
    tsv(tmp / "cases.tsv", ["case", "prototype", "unary"],
        [(k, m.encode(w), rico(m, w)) for k, m, w, _, _ in cases])
    cmd = ["java", "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8", "-Xmx768m",
           "-cp", os.pathsep.join(map(str, (tmp, paths["jar"]))), "Run", tmp,
           paths["trace"], paths["rico"], str(bound), str(LIMIT), mode]
    groups = defaultdict(list)
    with (tmp / "raw.tsv").open("w+", newline="", encoding="utf8") as stream:
        subprocess.run(cmd, stdout=stream, check=True)
        stream.seek(0)
        for r in csv.DictReader(stream, delimiter="\t"):
            groups[r["variant"], r["id"]].append(r)
    return dict(groups)


@dataclass
class Record:
    views: list
    end: str
    reason: str = ""
    invalid_micro: str = ""

    @property
    def history(self):
        return "".join("LSR"[b.head-a.head+1] for a, b in zip(self.views, self.views[1:]))


def source(m, rows):
    views = []
    for _, phase, bits, head, cells, _ in rows:
        if phase != "REJECT":
            relative = tuple((int(k)-int(head), v) for k, v in
                             (cell.split(":") for cell in cells.split(",") if cell))
            views.append(View(m.states[int(bits, 2)], relative, int(head)))
    ref = Record(views, {"ACCEPT": "A", "REJECT": "R", "READY": "BOUND"}[rows[-1][1]])
    require(ref.history == rows[-1][-1], "Historial directo")
    return ref


def interpret(m, batch):
    """Retiene solo el prefijo válido. Una lectura física de salida repetida no añade un paso."""
    views = []
    raw = [r for r in batch if r["data"]]
    decoded = observations(raw, m)
    for r in raw:
        try:
            view = next(decoded)
        except ValueError as exc:
            return Record(views, "INVALID", exc.args[0][-1], r["micro"])
        i = int(r["step"])
        if i == len(views)-1:
            if not views or views[-1] != view:
                return Record(views, "INVALID", "Salida incompatible con la última vista", r["micro"])
            continue
        require(i == len(views), "Índice de vista")
        if views and abs(views[-1].head - view.head) > 1:
            return Record(views, "INVALID", "Desplazamiento", r["micro"])
        views.append(view)
    return Record(views, batch[-1]["phase"])


def compare(ref, actual):
    diffs = [i for i, (a, b) in enumerate(zip(ref.views, actual.views)) if a != b]
    first, fields = "", ""
    if diffs:
        first = diffs[0]
        a, b = ref.views[first], actual.views[first]
        fields = ",".join(k for k in ("state", "head", "relative") if getattr(a, k) != getattr(b, k))
    if ref.end in ("A", "R") and actual.end in ("A", "R"):
        decision = ref.end != actual.end
        configuration = decision or ref.views[-1] != actual.views[-1]
        terminal = configuration or ref.history != actual.history
        scores = list(map(int, (decision, configuration, terminal, terminal or bool(diffs))))
        require(scores[-1] == (decision or ref.views != actual.views), "Desacuerdo de secuencia")
        status = "complete"
    else:
        scores = ["NA"] * len(SCORES)
        status = actual.end if actual.end not in ("A", "R") else "ref_bound"
    return dict(status=status, first=first, fields=fields, prefix_diff=int(bool(diffs)),
                **dict(zip(SCORES, scores)))


def baseline(paths, tmp, cases, bound):
    batches = run(paths, tmp, cases, "base", bound)
    admitted, targets, hits, checks = [], {}, {}, []
    for entry in cases:
        k, m, w, _, rows = entry
        ref = source(m, rows)
        clean = True
        for mode in ("trace", "rico"):
            batch = batches.pop((mode, k))
            actual = interpret(m, batch)
            clean &= actual == ref
            checks.append((k, mode, ref.end, actual.end, len(actual.views), batch[-1]["micro"],
                           int(actual == ref), actual.reason, batch[-1]["sites"]))
            if mode == "rico":
                hits[k] = set(batch[-1]["sites"].split(",")) - {""}
        if clean:
            admitted.append(entry)
            targets[k] = ref
    require(not batches, "Sobraron casos limpios")
    tsv(tmp / "baseline.tsv", ["case", "model", "reference", "end", "views",
                              "micro", "agrees", "reason", "sites"], checks)
    print(f"Casos admisibles {len(admitted)}/{len(cases)}", flush=True)
    return admitted, targets, hits


def summarize(rows):
    complete = [r for r in rows if r["status"] == "complete"]
    active = {r["variant"] for r in rows if r["active"]}
    eligible = {r["variant"] for r in complete if r["active"]}
    detected = {k: {r["variant"] for r in complete if r[k]} for k in SCORES}
    extra = [r for r in complete if r["all"] and not r["terminal"]]
    return dict(total=len(rows), status=dict(sorted(Counter(r["status"] for r in rows).items())),
                invalid=dict(sorted(Counter(r["reason"] for r in rows if r["reason"]).items())),
                raw_end=dict(sorted(Counter(r["raw_end"] for r in rows).items())),
                active_pairs=sum(r["active"] for r in rows),
                complete_active_pairs=sum(r["active"] for r in complete),
                active_variants=len(active), complete_active_variants=len(eligible),
                variants_active_only_unscored=sorted(active - eligible),
                variants_active_complete_undetected=sorted(eligible - detected["all"]),
                unscored_prefix_diff=sum(r["prefix_diff"] for r in rows if r["all"] == "NA"),
                detections={k: sum(r[k] for r in complete) for k in SCORES},
                variants={k: len(v) for k, v in detected.items()},
                extra_pairs=len(extra), variants_with_extra_pair=sorted({r["variant"] for r in extra}),
                variants_only_stepwise=sorted(detected["all"] - detected["terminal"]))


def experiment(paths, tmp, base_only=False, supplement=False):
    for name, path in paths.items():
        require(sha256(path.read_bytes()).hexdigest() == HASHES[name], "Huella de " + name)
    subprocess.run(["javac", "-encoding", "UTF-8", "-cp", paths["jar"], "-d", tmp,
                    ROOT / "comparison/CompareJflap.java", ROOT / "observables/Snapshot.java",
                    HERE / "Run.java"], check=True)
    edits = interventions(paths["rico"], tmp)
    cases = list(prepared())
    bound = BOUND
    if supplement:
        bound = 64
        cases = [(k, m, w, s, list(reference(m, w, bound)))
                 for k, m, w, s, r in cases if r[-1][1] == "READY"]
        require(len(cases) == 6 and max(c[3] for c in cases) <= bound, "Selección adicional")
    attempted = len(cases)
    cases, targets, hits = baseline(paths, tmp, cases, bound)
    if base_only:
        return
    variants = run(paths, tmp, cases, "variants", bound)
    rows, examples = [], []
    for variant, site in edits.items():
        for k, m, _, _, _ in cases:
            raw = variants.pop((variant, k))
            actual = interpret(m, raw)
            ref = targets[k]
            active = site in hits[k]
            require(active or actual == ref, f"Diferencia sin activación {variant} {k}")
            last = raw[-1]
            rows.append(dict(variant=variant, case=k, active=int(active), ref_end=ref.end,
                             end=actual.end, raw_end=last["phase"], control=last["control"],
                             micro=last["micro"], views=len(actual.views), invalid_at=actual.invalid_micro,
                             reason=actual.reason, **compare(ref, actual)))
            if rows[-1]["all"] == 1 and not rows[-1]["terminal"]:
                def show(view):
                    cells = ",".join(f"{x}:{v}" for x, v in view.relative)
                    return [view.state, view.head, cells]
                for i, (a, b) in enumerate(zip(ref.views, actual.views, strict=True)):
                    if a != b or i == len(ref.views)-1:
                        examples.append([variant, k, i, int(a != b), *show(a), *show(b)])
    require(not variants and len(rows) == len(cases)*50, "Producto incompleto")
    tsv(tmp / "pairs.tsv", list(rows[0]), [list(r.values()) for r in rows])
    tsv(tmp / "witnesses.tsv", ["variant", "case", "step", "diff", "ref_state", "ref_head",
                                "ref_relative", "state", "head", "relative"], examples)
    report = dict(bound=bound, micro_limit=LIMIT, attempted=attempted, admitted=len(cases),
                  programs=len({m for k, m, *_ in cases}), models={k: HASHES[k] for k in paths},
                  reference_views=sum(len(ref.views) for ref in targets.values()),
                  pooled=summarize(rows))
    for group, column in (("operators", "variant"), ("families", "case")):
        groups = defaultdict(list)
        for r in rows:
            groups[r[column].split("_")[0]].append(r)
        report[group] = {k: summarize(v) for k, v in sorted(groups.items())}
    (tmp / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                      encoding="utf8", newline="\n")
    print(json.dumps(report["pooled"], ensure_ascii=False, indent=2), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jar", type=Path, required=True)
    p.add_argument("--rico", type=Path, required=True)
    p.add_argument("--base-only", action="store_true")
    p.add_argument("--supplement", action="store_true")
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    paths = dict(jar=args.jar.resolve(), rico=args.rico.resolve(), trace=ROOT / "model/mtu.jff")
    out = HERE / ("supplement" if args.supplement else "results")
    with TemporaryDirectory(prefix="mtu-architecture-") as td:
        tmp = Path(td)
        experiment(paths, tmp, args.base_only, args.supplement)
        files = ["baseline.tsv"]
        if not args.supplement:
            files.extend(("edits.tsv", "guards.tsv"))
        if not args.base_only:
            files.extend(("pairs.tsv", "witnesses.tsv", "summary.json"))
        for name in files:
            if args.verify:
                require((out / name).read_text(encoding="utf8") == (tmp / name).read_text(encoding="utf8"), name)
            else:
                out.mkdir(exist_ok=True)
                (out / name).write_bytes((tmp / name).read_bytes())


if __name__ == "__main__":
    main()
