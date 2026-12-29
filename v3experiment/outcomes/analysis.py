"""Post hoc tabulation of v2 activation, physical endpoints and FC sensitivity."""
import argparse
import csv
import io
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1] / "v2experiment"
U = V2 / "unary/external"
P = V2 / "prototype/results"
FIELDS = "control steps micro T1 h1 T2 h2 T3 h3 T4 h4".split()
SCORES = "D F FC T E A".split()
OUTCOMES = ("STUCK", "BOUND", "verdict_diff", "signature_diff", "equal", "same_verdict")
POLICIES = ((), ("STUCK",), ("BOUND",), ("STUCK", "BOUND"))


def check(ok, where):
    if not ok:
        raise ValueError(f"Inconsistent archive at {where}")


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def key(x):
    return x["case"], x["variant"]


def index(rows, fn=key):
    result = {}
    for x in rows:
        k = fn(x)
        check(k not in result, k)
        result[k] = x
    return result


def by_case(rows):
    return index(rows, lambda x: x["case"])


@dataclass(frozen=True)
class Run:
    program: str
    variant: str
    group: str
    outcome: str
    diff: frozenset
    scores: frozenset
    prefix: bool
    invalid_when: str


def load(panel, manifest):
    unary = panel == "unary"
    folder = U if unary else P
    pairs = index(read(folder / "pairs.tsv"))
    names = {v for _, v in pairs}
    check(len(names) == (50 if unary else 82), panel)
    check(set(pairs) == {(c, v) for c in manifest for v in names}, panel)
    baseline = read(folder / "baseline.tsv")
    if unary:
        clean = by_case(read(U / "clean_exits.tsv"))
        hits = by_case(x for x in baseline if x["model"] == "rico")
        physical = index(read(U / "physical.tsv"))
        snapshots = index(read(U / "invalid_exits.tsv"))
        check(set(hits) == set(manifest), "rico baseline")
    else:
        clean = by_case(baseline)
        coverage = index(read(P / "coverage.tsv"))
        check(coverage.keys() == pairs.keys(), "prototype coverage")
    check(clean.keys() == manifest.keys(), panel)
    runs = []
    for k, x in pairs.items():
        c, variant = k
        base = clean[c]
        end = x.get("raw_end", x["u_end"])
        status = x["status"]
        check(c == x["program"] and x["ref_end"] == base.get("raw_end", base.get("end")) == "A", k)
        check(base["steps"] == manifest[c]["steps"] == x["ref_steps"], k)
        if unary:
            check(hits[c]["agrees"] == "1" and hits[c]["micro"] == base["micro"], k)
            active = x["site"] in hits[c]["sites"].split(",")
        else:
            check(not x["incident"] and x["counter_disagreements"] == "0", k)
            active = int(coverage[k]["hits"]) > 0
        check(x["active"] == str(int(active)), k)
        if not active:
            check(status == "complete" and x["A"] == "0", k)
            continue
        check(end in ("A", "R", "BOUND", "STUCK"), k)
        terminal = end in ("A", "R")
        check(end != "BOUND" or x["u_steps"] == "64", k)
        invalid = status == "INVALID"
        check(invalid or status == ("complete" if terminal else end), k)
        check(x["u_end"] == ("INVALID" if invalid else end), k)
        group = "invalid" if invalid else ("complete" if terminal else "other")
        when = ""
        if invalid:
            at = int(x["invalid_at"])
            check(at <= int(x["micro"]), k)
            when = "earlier" if at < int(x["micro"]) else "at_end"
            check((when == "at_end") == (x["invalid_phase"] == "STUCK"), k)
        scores = frozenset(s for s in SCORES if x[s] == "1")
        if status == "complete":
            check([x[s] for s in SCORES] == ["0"]*(6-len(scores)) + ["1"]*len(scores), k)
            check(("D" in scores) == (end != x["ref_end"]), k)
            check(("FC" in scores) == ("F" in scores or x["u_steps"] != x["ref_steps"]), k)
        else:
            check(all(x[s] == "NA" for s in SCORES), k)
        diff = set()
        outcome = end
        if terminal:
            if x["micro"] != base["micro"]:
                diff.add("micro")
            if x["u_steps"] != base["steps"]:
                diff.add("steps")
            if end != "A":
                diff.add("V")
            if unary:
                check(x["raw_D"] == str(int("V" in diff)), k)
                if invalid:
                    record = snapshots.pop(k)
                    for t in ("2", "3"):
                        a = base["T"+t].split(":", 1)
                        b = record["exit_T"+t].split(":", 1)
                        for field, left, right in zip(("h"+t, "T"+t), a, b, strict=True):
                            if left != right:
                                diff.add(field)
                if "V" not in diff:
                    flags = physical.pop(k)
                    check(all(flags[f] in ("0", "1") for f in FIELDS), k)
                    measured = {f for f in FIELDS if flags[f] == "0"}
                    known = {"steps", "micro"}
                    if invalid:
                        known.update(("h2", "T2", "h3", "T3"))
                    check(measured & known == diff, k)
                    diff = measured
            if "V" in diff:
                outcome = "verdict_diff"
            elif unary:
                outcome = "signature_diff" if diff else "equal"
            else:
                outcome = "same_verdict"
        runs.append(Run(c, variant, group, outcome, frozenset(diff), scores,
                        x["prefix_diff"] == "1", when))
    if unary:
        check(not physical and not snapshots, "extra endpoint rows")
    return runs


def variants(rows):
    return {x.variant for x in rows}


def counts(rows):
    frequencies = Counter(x.outcome for x in rows)
    return dict(n=len(rows), variants=len(variants(rows)),
                **{o: frequencies[o] for o in OUTCOMES},
                invalid_earlier=sum(x.invalid_when == "earlier" for x in rows),
                invalid_at_end=sum(x.invalid_when == "at_end" for x in rows),
                prefix_diff=sum(x.prefix for x in rows),
                **{s: sum(s in x.scores for x in rows) for s in SCORES})


def policies(rows, fields):
    for additions in POLICIES:
        usable = [x for x in rows if x.outcome not in ("STUCK", "BOUND") or x.outcome in additions]
        alerts = [x for x in usable if x.outcome in additions or x.diff.intersection(fields)]
        yield dict(add="+".join(additions) or "none", usable=len(usable),
                   usable_variants=len(variants(usable)), alerts=len(alerts),
                   alert_variants=len(variants(alerts)),
                   missed_variants=",".join(sorted(variants(rows) - variants(alerts))))


def minimum(rows):
    # A singleton difference forces its field in every sufficient subset.
    singletons = Counter(next(iter(x.diff)) for x in rows
                         if x.outcome == "signature_diff" and len(x.diff) == 1)
    forced = set(singletons)
    changes = [x for x in rows if x.outcome in ("signature_diff", "verdict_diff")]
    check(all(forced & x.diff for x in changes), "forced subset insufficient")
    return dict(unique_minimum=sorted(forced), singleton_witnesses=dict(sorted(singletons.items())),
                discordant=len(changes),
                changed_verdict_also_diff_in_each=sum(x.outcome == "verdict_diff" and
                                                     forced <= x.diff for x in rows))


def analyze():
    manifest = by_case(read(V2 / "programs.tsv"))
    check(len(manifest) == 204, "programs")
    files = {k: [] for k in ("outcomes", "details", "edits", "regression", "omit")}
    report = {}
    for panel in ("prototype", "unary"):
        rows = load(panel, manifest)
        edits = sorted(variants(rows))
        eligible = [x for x in rows if "A" in x.scores]
        report[panel] = dict(active=len(rows), variants=len(edits), eligible=len(eligible),
                             eligible_variants=len(variants(eligible)),
                             only_bound=sorted(set(edits) - variants(x for x in rows if x.outcome != "BOUND")))
        comparators = ["V", "V steps", "V micro", "V steps micro"]
        if panel == "unary":
            report[panel]["posthoc"] = minimum(rows)
            comparators += ["V "+f for f in FIELDS[3:]]
            comparators += ["T2", "micro", "V T2 h2", "V T2 h2 T3 h3", "V h1 h2 h3 h4", "V T1 T2 T3 T4",
                            "V micro h2", "V micro T2", "micro T2", "V "+" ".join(FIELDS)]
            misses = [x for x in eligible if "FC" not in x.scores]
            report[panel]["FC_miss"] = dict(n=len(misses),
                micro_diff=sum("micro" in x.diff for x in misses),
                micro_only=sum(x.diff == {"micro"} for x in misses))
        for group in ("complete", "invalid", "other", "all"):
            part = [x for x in rows if group == "all" or x.group == group]
            files["outcomes"].append(dict(panel=panel, group=group, **counts(part)))
            for outcome in OUTCOMES:
                selected = [x for x in part if x.outcome == outcome]
                if selected:
                    totals = counts(selected)
                    files["details"].append(dict(panel=panel, group=group, outcome=outcome,
                        **{k: totals[k] for k in ("n", "variants", "invalid_earlier",
                                                   "invalid_at_end", "prefix_diff")}))
            if part and group != "other":
                for comp in comparators:
                    for stats in policies(part, comp.split()):
                        files["regression"].append(dict(panel=panel, group=group,
                            fields=comp.replace(" ", "+"), **stats))
        for edit in edits:
            affected = [x for x in rows if x.variant == edit]
            files["edits"].append(dict(panel=panel, variant=edit, **counts(affected)))
            kept = [x for x in rows if x.variant != edit]
            a = [x for x in eligible if x.variant != edit]
            fc = [x for x in a if "FC" in x.scores]
            stats = dict(panel=panel, omitted=edit, active=len(kept), variants=len(edits)-1,
                         A=len(a), A_variants=len(variants(a)), FC=len(fc), FC_variants=len(variants(fc)),
                         FC_over_A=round(len(fc)/len(a), 8) if a else "NA",
                         equal=sum(x.outcome == "equal" for x in kept) if panel == "unary" else "NA")
            for policy in policies(kept, ["V", *FIELDS] if panel == "unary" else ["V", "steps", "micro"]):
                suffix = policy["add"].replace("+", "_")
                stats["alerts_"+suffix] = policy["alerts"]
                stats["variants_"+suffix] = policy["alert_variants"]
            files["omit"].append(stats)
    controls = read(V2 / "controls.tsv")
    report["control_micro"] = {name: {x["edit"]: int(x["micro"]) for x in controls
        if x["case"] == name and x["phase"] == "ACCEPT"} for name in ("count", "history", "interior")}
    return files, report


def render(files, report):
    yield "summary.json", json.dumps(report, indent=2) + "\n"
    for name, rows in files.items():
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        yield name + ".tsv", out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate instead of checking")
    args = parser.parse_args()
    files, report = analyze()
    for name, body in render(files, report):
        path = HERE / name
        if args.write:
            path.write_bytes(body.encode())
        check(path.read_text(encoding="utf8") == body, name)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
