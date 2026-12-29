"""Réplica unaria en JFLAP y lectura local de las salidas físicas."""
import argparse
import csv
import json
import subprocess
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from architecture import study as original
from observables.check import HASHES, decode, require, tsv

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = ROOT / "architecture" / "results"
VERDICTS = ("A", "R")
SCORES = ("D", "F", "FC", "T", "E", "A")
NA = "NA"


def read_table(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def inputs(legacy):
    if legacy:
        return list(original.prepared()), original.BOUND
    from v2experiment.selection import prepared
    cases = list(prepared())
    manifest = read_table(HERE.parent / "programs.tsv")
    require([r["case"] for r in manifest] == [k for k, *_ in cases], "Case order")
    require(len({m for _, m, *_ in cases}) == len(cases) == len({k for k, *_ in cases}),
            "One word per program")
    for (key, _, word, steps, ref), row in zip(cases, manifest, strict=True):
        require(key == row["program"] and word == row["word"] and steps == int(row["steps"])
                and ref[-1][:2] == (str(steps), "ACCEPT") and steps <= 64, key)
    return cases, 64


def terminal_reading(machine, last, ref):
    """Decode only the A/R snapshot, independently of all preceding observations."""
    verdict = last["phase"]
    paired = verdict in VERDICTS and ref.end in VERDICTS
    fields = dict(raw_D=int(verdict != ref.end) if paired else NA, local_valid=NA,
                  local_reason="", local_match=NA)
    if verdict not in VERDICTS:
        return fields
    require(last["mode"] == "rico" and last["data"] and last["state"], "Missing exit tapes")
    try:
        q, data, pos = decode(last, machine)
    except ValueError as error:
        fields.update(local_valid=0, local_reason=str(error))
        return fields
    relative = tuple((i-pos, a) for i, a in enumerate(data) if a != "B")
    fields["local_valid"] = 1
    if paired:
        expected = ref.views[-1]
        fields["local_match"] = int((q, relative) == (expected.state, expected.relative))
    return fields


def pair(key, variant, site, machine, batch, ref, active, legacy):
    actual = original.interpret(machine, batch)
    require(active or actual == ref, f"Difference without activation {key} {variant}")
    check = original.compare(ref, actual)
    last = batch[-1]
    first_invalid = next((r for r in batch if r["micro"] == actual.invalid_micro), {})
    require(bool(first_invalid) == (actual.end == "INVALID"), "Invalid boundary")
    # The terminal physical read repeats the last step, including on rejection.
    steps, ref_steps = int(last["step"]), len(ref.views) - 1
    scores = dict.fromkeys(SCORES, NA)
    if check["status"] == "complete":
        require(steps == len(actual.views)-1, "Action counter")
        scores.update(D=check["decision"], F=check["configuration"],
                      FC=int(check["configuration"] or steps != ref_steps),
                      T=check["terminal"],
                      E=int(check["terminal"] or actual.views[0] != ref.views[0]),
                      A=check["all"])
        require(list(scores.values()) == sorted(scores.values()), f"Nesting {key} {variant}")
    local = terminal_reading(machine, last, ref)
    if scores["D"] != NA:
        require(local["local_valid"] == 1 and local["raw_D"] == scores["D"], "Exit reading")
        require(scores["F"] or local["local_match"], "Local comparison")
    program = key.split("_")[0] if legacy and key.startswith(("pal_", "cat_")) else key
    row = dict(program=program, variant=variant, active=int(active), ref_end=ref.end,
               u_end=actual.end, ref_steps=ref_steps, u_steps=steps, **scores,
               first=check["first"], fields=check["fields"], prefix_diff=check["prefix_diff"],
               status=check["status"], micro=last["micro"], case=key, site=site,
               raw_end=last["phase"], control=last["control"], views=len(actual.views),
               invalid_at=actual.invalid_micro, invalid_step=first_invalid.get("step", ""),
               invalid_phase=first_invalid.get("phase", ""), reason=actual.reason, **local)
    return row


def check_legacy(rows):
    """Compare every field of the 4,150 archived rows, including unscored runs."""
    aliases = dict(end="u_end", decision="D", configuration="F", terminal="T", all="A")
    archived = read_table(ARCHIVE / "pairs.tsv")
    require(len(rows) == len(archived) == 4150, "Legacy size")
    for old, new in zip(archived, rows, strict=True):
        for col, value in old.items():
            require(str(new[aliases.get(col, col)]) == value, (old["variant"], old["case"], col))


def summarize(rows):
    def counts(seq, column):
        return dict(sorted(Counter(r[column] for r in seq).items()))

    complete = [r for r in rows if r["status"] == "complete"]
    invalid = [r for r in rows if r["u_end"] == "INVALID"]
    exits = [r for r in invalid if r["raw_end"] in VERDICTS]
    detected = {s: [r for r in complete if r[s]] for s in SCORES}

    def recovery(subset):
        return dict(n=len(subset), local_valid=sum(r["local_valid"] for r in subset),
                    local_match=sum(r["local_match"] == 1 for r in subset),
                    local_errors=counts([r for r in subset if not r["local_valid"]], "local_reason"))

    return dict(total=len(rows), active=sum(r["active"] for r in rows), status=counts(rows, "status"),
                raw_end=counts(rows, "raw_end"), active_complete=sum(r["active"] for r in complete),
                active_variants=len({r["variant"] for r in rows if r["active"]}),
                active_complete_variants=len({r["variant"] for r in complete if r["active"]}),
                pairs={s: len(part) for s, part in detected.items()},
                cells={s: len({(r["program"], r["variant"]) for r in part}) for s, part in detected.items()},
                variants={s: len({r["variant"] for r in part}) for s, part in detected.items()},
                unscored_prefix_diff=sum(r["prefix_diff"] for r in rows if r["A"] == NA),
                invalid=dict(reasons=counts(invalid, "reason"), raw_end=counts(invalid, "raw_end"),
                             first_phase=counts(invalid, "invalid_phase"), exits=recovery(exits),
                             same_verdict=recovery([r for r in exits if r["raw_D"] == 0]),
                             different_verdict=recovery([r for r in exits if r["raw_D"] == 1]),
                             reference_bound=recovery([r for r in exits if r["raw_D"] == NA])))


def clean_runs(paths, tmp, legacy):
    for name, path in paths.items():
        require(sha256(path.read_bytes()).hexdigest() == HASHES[name], "SHA-256 " + name)
    cases, bound = inputs(legacy)
    subprocess.run(["javac", "-encoding", "UTF-8", "-cp", paths["jar"], "-d", tmp,
                    ROOT / "comparison/CompareJflap.java", ROOT / "observables/Snapshot.java",
                    ROOT / "architecture/Run.java"], check=True)
    edits = original.interventions(paths["rico"], tmp)
    for name in ("edits.tsv", "guards.tsv"):
        require(read_table(tmp / name) == read_table(ARCHIVE / name), name)
    admitted, targets, hits = original.baseline(paths, tmp, cases, bound)
    if legacy:
        require(read_table(tmp / "baseline.tsv") == read_table(ARCHIVE / "baseline.tsv"), "Legacy baseline")
    return cases, bound, edits, admitted, targets, hits


def experiment(paths, tmp, legacy):
    cases, bound, edits, admitted, targets, hits = clean_runs(paths, tmp, legacy)
    batches = original.run(paths, tmp, admitted, "variants", bound)
    rows, exits = [], []
    for variant, site in edits.items():
        for key, machine, *_ in admitted:
            batch = batches.pop((variant, key))
            row = pair(key, variant, site, machine, batch, targets[key], site in hits[key], legacy)
            rows.append(row)
            if row["u_end"] == "INVALID" and row["raw_end"] in VERDICTS:
                first = next(r for r in batch if r["micro"] == row["invalid_at"])
                last = batch[-1]
                exits.append([variant, key, first["data"], first["state"], last["data"], last["state"]])
    require(not batches and len(rows) == len(admitted)*50, "Variant product")
    if legacy:
        check_legacy(rows)
    tsv(tmp / "pairs.tsv", rows[0].keys(), (r.values() for r in rows))
    tsv(tmp / "invalid_exits.tsv", ["variant", "case", "invalid_T2", "invalid_T3",
                                    "exit_T2", "exit_T3"], exits)
    report = dict(bound=bound, micro_limit=original.LIMIT, models={k: HASHES[k] for k in paths},
                  attempted=len(cases), admitted=len(admitted), programs=len({m for _, m, *_ in admitted}),
                  reference_views=sum(len(ref.views) for ref in targets.values()), **summarize(rows))
    (tmp / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                      encoding="utf8", newline="\n")
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)


def run_cli(description, function, filenames):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--jar", required=True, type=Path)
    parser.add_argument("--rico", required=True, type=Path)
    parser.add_argument("--legacy", action="store_true", help="83 previous cases at bound 32")
    parser.add_argument("--verify", action="store_true", help="Compare instead of writing")
    args = parser.parse_args()
    out = HERE / ("legacy" if args.legacy else "external")
    paths = dict(jar=args.jar.resolve(), rico=args.rico.resolve(), trace=ROOT / "model/mtu.jff")
    with TemporaryDirectory(prefix="unary-v2-") as folder:
        tmp = Path(folder)
        function(paths, tmp, args.legacy)
        for name in filenames:
            if args.verify:
                require((tmp / name).read_text(encoding="utf8") == (out / name).read_text(encoding="utf8"), name)
            else:
                out.mkdir(exist_ok=True)
                (out / name).write_bytes((tmp / name).read_bytes())


if __name__ == "__main__":
    run_cli(__doc__, experiment, ("baseline.tsv", "pairs.tsv", "invalid_exits.tsv", "summary.json"))
