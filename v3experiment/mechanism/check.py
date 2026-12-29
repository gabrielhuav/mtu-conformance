"""Check the archived trajectories without third-party machine files or network access."""
from collections import defaultdict
from pathlib import Path
from v2experiment.analysis import rows
from v2experiment.flag import update

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = ROOT/"v2experiment/unary/external"
files = ("boundaries.tsv", "episodes.tsv", "example.tsv")


def snapshots(b):
    def show(t):
        return b["head"]+":"+"_"*int(b["left"])+t+"_"*int(b["right"])
    return show(b["clean"]), show(b["clean"] if b["edited"]=="=" else b["edited"])


def grouped(path):
    batches = defaultdict(list)
    for r in rows(path):
        batches[r["case"]].append(r)
    return batches


def audit(folder=HERE):
    def prior(file):
        return {r["case"]:r for r in rows(ARCHIVE/file) if r.get("variant","erase_095")=="erase_095"}
    clean = prior("clean_exits.tsv")
    pairs, failures, signatures = map(prior, ("pairs.tsv","invalid_exits.tsv","physical.tsv"))
    batches = grouped(folder/"boundaries.tsv")
    events = grouped(folder/"episodes.tsv")
    active = {k for k,r in pairs.items() if r["active"] == "1"}
    assert batches.keys()==pairs.keys()==clean.keys() and len(batches)==204
    assert events.keys()==active==failures.keys()==signatures.keys() and len(active)==180
    total = edited = marked = omitted = repaired = repeated = same_index = equal_exit = 0
    for key, batch in batches.items():
        case = pairs[key]
        end = batch[-1]
        steps = int(case["ref_steps"])
        assert len(batch)==steps+2 and case["u_steps"]==case["ref_steps"]==end["step"]
        assert [b["state"] for b in batch]==["C1"]+["C7"]*steps+["ACEPTA"]
        assert end["micro"]==case["micro"]==clean[key]["micro"]
        assert snapshots(end)[0]==clean[key]["T2"]
        assert snapshots(end)==snapshots(batch[-2])
        total += steps+1
        edited += (steps+1)*(key in active)
        sticky, bad, previous = False, [], -1
        for step,b in enumerate(batch[:-1]):
            assert step==int(b["step"]) and previous<int(b["micro"])<int(end["micro"])
            previous=int(b["micro"])
            a,z=snapshots(b)
            assert not update(False,a)
            if update(False,z):
                bad.append(step)
                assert a!=z
            else:
                assert a==z
            sticky=update(sticky,z)
        assert sticky==(key in active)
        marked+=sticky
        if not sticky:
            continue
        assert bad==[int(e["step"]) for e in events[key]]
        assert case["invalid_step"]==str(bad[0]) and case["invalid_at"]==batch[bad[0]]["micro"]
        assert snapshots(batch[bad[0]])[1]==failures[key]["invalid_T2"]
        assert snapshots(end)[1]==failures[key]["exit_T2"]
        match=bad[-1]<steps
        assert match==(end["edited"]=="=")==(signatures[key]["T2"]=="1")
        assert all(v=="1" for k,v in signatures[key].items() if k not in ("case","variant","T2"))
        equal_exit+=match
        for j,e in enumerate(events[key],1):
            omitted+=1
            step=int(e["step"])
            b=batch[step]
            assert j==int(e["episode"]) and e["boundary"]==b["micro"]
            assert int(batch[step-1]["micro"])<int(e["omit95"])<int(e["revisit110"])<int(b["micro"])
            original, changed=[s.split(":")[1] for s in snapshots(b)]
            h=int(e["h95"])
            assert original[h]=="1" and changed==original[:h]+"_"+original[h+1:]
            assert int(b["head"])==h+1
            if step==steps:
                assert not any(e[k] for k in ("mark45","copy54","clear63","load67","write72","h4","h72","x72"))
                continue
            repaired+=1
            clock=[int(e[k]) for k in ("boundary","mark45","copy54","clear63","load67","write72")]
            limit=int(batch[step+1]["micro"])
            if step+1 in bad:
                repeated+=1
                limit=int(events[key][j]["omit95"])
            assert all(a<b for a,b in zip(clock,clock[1:]+[limit]))
            assert int(e["x72"])<int(e["x95"])
            same_index+=e["h72"]==e["h95"]
    example=rows(folder/"example.tsv")
    key="bb3_0120"
    assert [r["row"] for r in example]=="20 95 110 101 45 54 63 67 72 101 85".split()
    assert [r["clean_row"] for r in example]=="20 95 112 101 47 54 63 67 72 101 85".split()
    for r in example:
        assert r["case"]==key and (r["clean"]==r["edited"])==(r["equal"]=="1")
        if r["state"] in ("C1","C7","ACEPTA"):
            b=next(b for b in batches[key] if b["micro"]==r["micro"])
            assert snapshots(b)==(r["clean"],r["edited"])
    e=events[key][0]
    for n,k in zip((1,2,3,4,5,6,7,8),"omit95 revisit110 boundary mark45 copy54 clear63 load67 write72".split()):
        assert example[n]["micro"]==e[k]
    assert (total,edited,marked,omitted,repaired,repeated,same_index,equal_exit)==(5412,5176,180,375,286,131,266,91)
    return dict(clean_boundaries=total,clean_flags=0,active_boundaries=edited,active_flags=marked,
                inactive_boundaries=total-edited,inactive_flags=0,omissions=omitted,rewrites=repaired,
                new_gap_same_action=repeated,valid_next=repaired-repeated,same_buffer_index=same_index,
                same_physical_cell=0,terminal_gaps=omitted-repaired,equal_exits=equal_exit)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    print(audit())
