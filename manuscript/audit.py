"""Recount the paired observation ladder without pooling tasks or bounds."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
panels = {"catalog":("replication/results/pairs.tsv",6806),
          "tasks32":("independent/results/pairs32.tsv",10414),
          "tasks64":("independent/results/pairs64.tsv",10414),
          "unary":("architecture/results/pairs.tsv",4150)}

def load(path):
    with (ROOT/path).open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def analyze(path, size):
    rows = load(path)
    assert len(rows)==len({(r["variant"],r["case"]) for r in rows})==size
    ok=[r for r in rows if r["terminal"]!="NA"]
    for r in ok:
        assert int(r["decision"])<=int(r["configuration"])<=int(r["terminal"])<=int(r["all"])
        assert not r["first"] or r["all"]=="1"
    extra = [r for r in ok if r["all"]=="1" and r["terminal"]=="0"]
    assert all(r["first"].isdigit() for r in extra)
    init = sum(int(r["first"])==0 for r in extra)
    ids = {k:{r["variant"] for r in ok if r[k]=="1"} for k in ["all","terminal"]}
    assert ids["all"]==ids["terminal"]
    ex={r["variant"] for r in rows if r["terminal"]=="NA" and r["prefix_diff"]=="1"}
    counts = {k:sum(int(r[k]) for r in ok) for k in ["decision","configuration","terminal","all"]}
    return dict(attempts=size,scorable=len(ok),**counts,both_ends=counts["terminal"]+init,
                gain_initial=init,gain_interior=len(extra)-init,extra_inputs=len({r["case"] for r in extra}),
                extra_variants=len({r["variant"] for r in extra}),distinct=len(ids["all"]),
                excluded_prefix_only_variants=sorted(ex-ids["all"]))

def report():
    out={key:analyze(*a) for key,a in panels.items()}
    r=load("rodger/results/cases.tsv")
    native=[x for x in r if x["group"]=="LR"]
    assert len(native)==877 and sum(int(x["views"]) for x in native)==2210
    assert all(int(x["trace_micro"])<int(x["book_micro"]) for x in native)
    assert [sum(int(x[k+"_micro"]) for x in native) for k in ["trace","book","rico","cs154"]]==[120896,216166,482156,4170464]
    assert sum(int(x["views"]) for x in r if x["group"]=="external")==1124
    assert len(load("cost_trials/results/trials.tsv"))==760
    return out

if __name__=="__main__":
    import sys
    if not __debug__:
        sys.exit("Run with assertions enabled")
    data=report()
    print(json.dumps(data,indent=2))
    if "--verify" in sys.argv:
        assert data==json.loads(Path(__file__).with_name("audit.json").read_text(encoding="utf8"))
