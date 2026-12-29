"""Post hoc comparison of literal A/R snapshots with earlier invalid observations."""
import json
from collections import Counter

from observables.check import raw
from v2experiment.unary.study import (HERE, NA, VERDICTS, clean_runs, original, pair,
                                      read_table, require, run_cli, terminal_reading, tsv)


def missing_separator(clean, edited):
    """True only for one literal 1 replaced by a blank just before the same head."""
    i, xs = raw(clean)
    j, ys = raw(edited)
    return i == j and 0 < i < len(xs) and xs[i-1] == "1" and xs[:i-1]+"_"+xs[i:] == ys


def comparisons(folder, clean, boundaries, machines, targets):
    """Use archived exit snapshots. Only the clean interpreters are rerun."""
    pairs = [r for r in read_table(folder / "pairs.tsv")
             if r["u_end"] == "INVALID" and r["raw_end"] in VERDICTS]
    snapshots = read_table(folder / "invalid_exits.tsv")
    for row, exit_row in zip(pairs, snapshots, strict=True):
        key = row["case"]
        require((row["variant"], key) == (exit_row["variant"], exit_row["case"]), "Exit order")
        actual = dict(mode="rico", phase=row["raw_end"], data=exit_row["exit_T2"], state=exit_row["exit_T3"])
        local = terminal_reading(machines[key], actual, targets[key])
        require(all(row[k] == str(v) for k, v in local.items()), "Local exit audit")
        if row["raw_D"] != "0":
            continue
        baseline = clean[key]
        require((baseline["phase"], baseline["control"], baseline["step"]) ==
                (actual["phase"], row["control"], row["ref_steps"]), key)
        # Do not trim padding or translate positions. Both strings retain JFLAP head indices.
        same_data = actual["data"] == baseline["data"]
        same_state = actual["state"] == baseline["state"]
        require(not (same_data and same_state) or row["local_match"] == "1", "Exit equality")
        first = boundaries.get((key, row["invalid_step"])) if row["invalid_phase"] == "step" else None
        yield dict(variant=row["variant"], case=key, same_T2=int(same_data), same_T3=int(same_state),
                   same_steps=int(row["u_steps"] == baseline["step"]),
                   same_micro=int(row["micro"] == baseline["micro"]),
                   interior=int(0 < int(row["invalid_step"]) < min(int(row["u_steps"]), int(row["ref_steps"]))),
                   prefix_diff=int(row["prefix_diff"]),
                   first_same_micro=int(first["micro"] == row["invalid_at"]) if first else NA,
                   first_same_T3=int(first["state"] == exit_row["invalid_T3"]) if first else NA,
                   first_missing_separator=int(missing_separator(first["data"], exit_row["invalid_T2"])) if first else NA)


def describe(rows):
    literal = [r for r in rows if r["same_T2"] and r["same_T3"]]
    counted = [r for r in literal if r["same_steps"]]
    timed = [r for r in counted if r["same_micro"]]
    interior = [r for r in timed if r["interior"] and not r["prefix_diff"]]
    single = [r for r in interior if r["first_same_micro"] == r["first_same_T3"] == r["first_missing_separator"] == 1]
    return dict(same_verdict=len(rows), same_snapshots=len(literal), also_counter=len(counted),
                also_micro=len(timed), also_interior_with_matching_prefix=len(interior),
                interior_by_variant=dict(sorted(Counter(r["variant"] for r in interior).items())),
                also_isolated_missing_separator_at_first_invalid_boundary=len(single))


def witnesses(paths, tmp, folder, legacy, admitted, bound, edits, targets, hits):
    """Reproduce complete A-minus-FC witnesses and retain both movement sequences."""
    selected = [r for r in read_table(folder / "pairs.tsv") if r["A"] == "1" and r["FC"] == "0"]
    cases = {r["case"] for r in selected}
    variants = {r["variant"] for r in selected}
    actions = [r for r in read_table(tmp / "edits.tsv") if r["variant"] in variants]
    rows = []
    if actions:
        tsv(tmp / "edits.tsv", actions[0].keys(), (r.values() for r in actions))
        inputs = [e for e in admitted if e[0] in cases]
        batches = original.run(paths, tmp, inputs, "variants", bound)
        machines = {key: m for key, m, *_ in inputs}
        for expected in selected:
            variant, key = expected["variant"], expected["case"]
            machine, ref, site = machines[key], targets[key], edits[variant]
            batch = batches[variant, key]
            measured = pair(key, variant, site, machine, batch, ref, site in hits[key], legacy)
            require({k: str(v) for k, v in measured.items()} == expected, "Witness replay")
            actual = original.interpret(machine, batch)
            diff_steps = ",".join(str(i) for i, (a, b) in enumerate(zip(ref.views, actual.views, strict=True))
                                  if a != b)
            rows.append((variant, key, ref.history, actual.history, diff_steps))
    tsv(tmp / "witnesses.tsv", ["variant", "case", "ref_history", "u_history", "diff_steps"], rows)


def experiment(paths, tmp, legacy):
    folder = HERE / ("legacy" if legacy else "external")
    _, bound, edits, admitted, targets, hits = clean_runs(paths, tmp, legacy)
    require(read_table(tmp / "baseline.tsv") == read_table(folder / "baseline.tsv"), "Clean replay")
    raw_rows = [r for r in read_table(tmp / "raw.tsv") if r["mode"] == "rico" and r["id"] in targets]
    clean = {r["id"]: r for r in raw_rows if r["phase"] in VERDICTS}
    boundaries = {(r["id"], r["step"]): r for r in raw_rows if r["phase"] == "step"}
    require(set(clean) == {k for k, r in targets.items() if r.end in VERDICTS}, "Clean exits")
    fields = ("phase", "control", "step", "micro", "data", "state")
    tsv(tmp / "clean_exits.tsv", ["case", "raw_end", "control", "steps", "micro", "T2", "T3"],
        ([k, *(r[f] for f in fields)] for k, r in clean.items()))
    machines = {key: m for key, m, *_ in admitted}
    rows = list(comparisons(folder, clean, boundaries, machines, targets))
    tsv(tmp / "posthoc.tsv", rows[0].keys(), (r.values() for r in rows))
    report = json.dumps(describe(rows), indent=2)
    (tmp / "posthoc.json").write_text(report+"\n", encoding="utf8", newline="\n")
    witnesses(paths, tmp, folder, legacy, admitted, bound, edits, targets, hits)
    print(report)


if __name__ == "__main__":
    run_cli(__doc__, experiment, ("clean_exits.tsv", "posthoc.tsv", "posthoc.json", "witnesses.tsv"))
