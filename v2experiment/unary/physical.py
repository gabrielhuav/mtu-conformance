"""Post hoc four-tape comparison on activated runs with matching raw verdicts."""
from collections import Counter
import json
import os
import subprocess

from v2experiment.unary.study import HERE, clean_runs, read_table, require, run_cli, tsv


def key(row):
    return row["variant"], row["case"]


def describe(rows):
    flags = ("control", "steps", "micro", "T1", "h1", "T2", "h2", "T3", "h3", "T4", "h4")
    exact = [r for r in rows if all(r[k] == "1" for k in flags)]
    return dict(n=len(rows), differences={k: sum(r[k] == "0" for r in rows) for k in flags},
                all_equal=len(exact), all_equal_by_variant=dict(sorted(Counter(r["variant"] for r in exact).items())))


def experiment(paths, tmp, legacy):
    folder = HERE / ("legacy" if legacy else "external")
    clean_runs(paths, tmp, legacy)
    require(read_table(tmp / "baseline.tsv") == read_table(folder / "baseline.tsv"), "Clean replay")
    clean = {r["case"]: r for r in read_table(folder / "clean_exits.tsv")}
    pairs = [r for r in read_table(folder / "pairs.tsv") if r["active"] == "1" and r["raw_D"] == "0"]
    tsv(tmp / "selected.tsv", ["variant", "case", "control", "base_micro", "base_steps", "micro", "steps"],
        ([*key(r), r["control"], clean[r["case"]]["micro"], r["ref_steps"], r["micro"], r["u_steps"]]
         for r in pairs))
    cp = os.pathsep.join(map(str, (tmp, paths["jar"])))
    subprocess.run(["javac", "-encoding", "UTF-8", "-cp", cp, "-d", tmp, HERE / "Physical.java"], check=True)
    with (tmp / "physical.tsv").open("wb") as stream:
        subprocess.run(["java", "-Xmx768m", "-Djava.awt.headless=true", "-Dfile.encoding=UTF-8",
                        "-cp", cp, "Physical", tmp, paths["rico"]], stdout=stream, check=True)
    measured = read_table(tmp / "physical.tsv")
    require([key(r) for r in measured] == [key(r) for r in pairs], "Physical coverage")
    tsv(tmp / "physical.tsv", measured[0].keys(), (r.values() for r in measured))
    posthoc = {key(r): r for r in read_table(folder / "posthoc.tsv")}
    invalid = [r for r in measured if key(r) in posthoc]
    require(len(invalid) == len(posthoc), "Invalid exit coverage")
    literal = []
    for r in invalid:
        pre = posthoc[key(r)]
        for n in ("2", "3"):
            require(int(pre["same_T"+n]) == int(r["T"+n])*int(r["h"+n]), "Snapshot equality")
        require((pre["same_micro"], pre["same_steps"]) == (r["micro"], r["steps"]), "Clock")
        if pre["same_T2"] == pre["same_T3"] == "1":
            literal.append(r)
    report = json.dumps(dict(activated_same_verdict=describe(measured),
                             invalid_same_verdict=describe(invalid),
                             invalid_same_snapshots=describe(literal)), indent=2)
    (tmp / "physical.json").write_text(report+"\n", encoding="utf8", newline="\n")
    print(report)


if __name__ == "__main__":
    run_cli(__doc__, experiment, ("physical.tsv", "physical.json"))
