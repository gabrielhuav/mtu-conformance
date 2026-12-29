"""Sensibilidad descriptiva del manuscrito 3.1. Python 3.12, solo biblioteca estándar."""
import argparse
import csv
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = "control steps micro T1 h1 T2 h2 T3 h3 T4 h4".split()
VERDICTS = {"A", "R"}
FOCUS = {"erase_007", "erase_095"}


def read(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def save(name, rows):
    with (HERE / name).open("w", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def key(x):
    return x["case"], x["variant"]


def variants(rows):
    return {x["variant"] for x in rows}


def load(root, panel):
    trans = panel == "unary_trans"
    unary = panel != "prototype_bb3"
    v2 = root / "v2experiment"
    folder = (root / "v3experiment/transfer" if trans else
              v2 / ("unary/external" if unary else "prototype/results"))
    rows = read(folder / "pairs.tsv")
    flags = read(folder / "physical.tsv") if unary else []
    if trans:
        assert variants(rows) == FOCUS
        rows += read(folder / "extra.tsv")
        flags += read(folder / "comparisons.tsv")
        clean = read(folder / "clean.tsv")
        assert all(x["admitted"] == "1" and x["grammar_bad"] == "0" for x in clean)
        words = {x["case"]: x["case"].split("_", 1)[1] for x in clean}
    else:
        words = {x["case"]: x["word"] for x in read(v2 / "programs.tsv")}
    assert len(words) == (127 if trans else 204)
    assert len(variants(rows)) == (50 if unary else 82)
    assert len(rows) == len(set(map(key, rows))) == len(words) * len(variants(rows))
    assert {x["case"] for x in rows} == set(words)
    assert all(x[f] in {"0","1"} for x in flags for f in FIELDS)
    same = {key(x): all(x[f] == "1" for f in FIELDS) for x in flags}
    assert len(same) == len(flags)
    # Solo se tabularon los 11 campos al coincidir ambos veredictos físicos.
    for x in rows:
        x["width"] = len(words[x["case"]])
        x["end"] = x.get("raw_end", x["u_end"])
        x["equal"] = False
        if x["active"] != "1" or x["ref_end"] not in VERDICTS:
            continue
        assert x["end"] in VERDICTS | {"STUCK", "BOUND"}
        if unary and x["end"] == x["ref_end"]:
            x["equal"] = same.pop(key(x))
        if x["equal"]:
            assert x["variant"] == "erase_095" and x["status"] == "INVALID"
            if trans:
                assert int(x["grammar_bad"]) > 0
    assert not same
    return rows


def ratio(n, d):
    return round(n / d, 8) if d else "NA"


def summarize(panel, subset, rows):
    active = [x for x in rows if x["active"] == "1"]
    known = [x for x in active if x["ref_end"] in VERDICTS]
    eligible = [x for x in known if x["status"] == "complete"]
    a = [x for x in eligible if x["A"] == "1"]
    fc = [x for x in a if x["FC"] == "1"]
    f = [x for x in a if x["F"] == "1"]
    assert len(a) == len(eligible)  # propiedad observada en estos archivos
    counts = Counter(x["variant"] for x in a)
    hits = Counter(x["variant"] for x in fc)
    exits = [x for x in known if x["end"] in VERDICTS]
    stalls = [x for x in known if x["end"] == "STUCK"]
    bounds = [x for x in known if x["end"] == "BOUND"]
    assert len(exits) + len(stalls) + len(bounds) == len(known)
    out = dict(panel=panel, subset=subset, programs=len({x["program"] for x in rows}),
               inputs=len({x["case"] for x in rows}), edits=len(variants(rows)),
               attempts=len(rows), active=len(active), active_edits=len(variants(active)),
               ref_cut=len(active)-len(known), known=len(known),
               invalid=sum(x["status"] == "INVALID" for x in known),
               eligible=len(eligible), eligible_active=ratio(len(eligible), len(active)),
               eligible_edits=len(variants(eligible)), F=len(f), FC=len(fc), A=len(a),
               F_edits=len(variants(f)), FC_edits=len(hits), A_edits=len(counts),
               FC_A=ratio(len(fc),len(a)),
               FC_A_equal_edit=ratio(sum(hits[v]/n for v,n in counts.items()),len(counts)),
               exits=len(exits), stalled=len(stalls), bounded=len(bounds))
    # No hay un contraste de once campos para el prototipo.
    physical = panel != "prototype_bb3"
    diff = [x for x in exits if not x["equal"]]
    equal = [x for x in exits if x["equal"]]
    for policy, signals in (("exit",diff), ("plus_stall",diff+stalls),
                            ("plus_cut",diff+stalls+bounds)):
        out[policy+"_signals"] = len(signals) if physical else "NA"
        out[policy+"_edits"] = len(variants(signals)) if physical else "NA"
        out[policy+"_new_edits_identical_invalid"] = (
            len(variants(equal) - variants(signals)) if physical else "NA")
    out["identical_invalid"] = len(equal) if physical else "NA"
    return out


def main(root):
    tables = {k: load(root,k) for k in ("prototype_bb3","unary_bb3","unary_trans")}
    p, u, t = tables.values()
    assert variants(u) == variants(t)
    # Se comparan resultados lógicos. Los indicadores de cinta y microcostes
    # físicos se usan exclusivamente dentro de la misma implementación.
    cols = "active ref_end u_end ref_steps u_steps D F FC T E A first prefix_diff status".split()
    def movement(rows):
        return {key(x): tuple(x[k] for k in cols) for x in rows if x["variant"].startswith("move_")}
    assert movement(p) == movement(u) and len(movement(u)) == 1224
    assert all((x["width"] == 1) == (x["A"] == "1")
               for x in u+t if x["variant"] == "erase_007")
    assert all(x["variant"] == "erase_007" and x["width"] == 1
               for x in u+t if x["A"] == "1" and x["FC"] == "0")
    results, edits, tasks = [], [], []
    for panel, rows in tables.items():
        def add(label, data):
            results.append(summarize(panel,label,data))
        add("all", rows)
        for name in sorted(variants(rows)):
            edits.append(summarize(panel,name,[x for x in rows if x["variant"] == name]))
        for op in sorted({x["variant"].split("_")[0] for x in rows}):
            add("only_"+op,[x for x in rows if x["variant"].startswith(op+"_")])
            add("without_"+op,[x for x in rows if not x["variant"].startswith(op+"_")])
        if panel != "prototype_bb3":
            for v in sorted(FOCUS):
                add("without_"+v,[x for x in rows if x["variant"] != v])
            add("without_both_targets",[x for x in rows if x["variant"] not in FOCUS])
        for short in (True,False):
            part = [x for x in rows if (x["width"] == 1) == short]
            add("word_1" if short else "word_gt1",part)
            if panel != "unary_trans":
                add("actions_le21" if short else "actions_gt21",
                    [x for x in rows if (int(x["ref_steps"]) <= 21) == short])
    programs = sorted({x["program"] for x in t})
    for program in programs:
        for keep in (True,False):
            group = [x for x in t if (x["program"] == program) == keep]
            label = ("only_" if keep else "without_")+program
            for name, part in (("all",group),
                               ("nonmove",[x for x in group if not x["variant"].startswith("move_")]),
                               *[(v,[x for x in group if x["variant"] == v]) for v in sorted(FOCUS)]):
                tasks.append(summarize("unary_trans",label+"__"+name,part))
    combinations_table = []
    for size in range(1, len(programs)+1):
        for group in combinations(programs,size):
            part = [x for x in t if x["program"] in group]
            combinations_table.append(summarize("unary_trans","+".join(group),part))
    assert len(combinations_table) == 127
    totals = [(r["active"],r["A"],r["FC"],r["identical_invalid"]) for r in results if r["subset"]=="all"]
    assert totals == [(4680,3345,3345,"NA"),(7536,417,408,91),(5022,504,502,117)]
    save("sensitivity.csv", results)
    save("edits.csv", edits)
    save("tasks.csv", tasks)
    save("combinations.csv",combinations_table)
    print("OK",totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=HERE.parents[1])
    if not __debug__:
        parser.error("Ejecutar sin -O para comprobar los datos")
    main(parser.parse_args().root.resolve())
