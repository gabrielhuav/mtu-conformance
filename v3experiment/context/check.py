"""Audit delimiter reads using the archived source boundaries and episode timings."""
from collections import Counter, defaultdict
from pathlib import Path
from v2experiment.analysis import rows
from v3experiment.mechanism.check import snapshots

HERE = Path(__file__).resolve().parent
MECH = HERE.parent/"mechanism"
TRANSFER = HERE.parent/"transfer"


def observations():
    groups=defaultdict(dict)
    for r in rows(MECH/"boundaries.tsv"):
        if r["state"]!="ACEPTA":
            groups[r["case"]][int(r["step"])]=(int(r["micro"]),*snapshots(r))
    assert len(groups)==204
    clean={}
    for r in rows(TRANSFER/"snapshots.tsv"):
        k,i,t=r["case"],int(r["step"]),int(r["micro"])
        if r["variant"]=="clean":
            clean[k,i]=t,r["T2"]
        if r["variant"]=="erase_095":
            old,base=clean[k,i]
            assert old==t
            groups[k][i]=(t,base,r["T2"])
    assert len(groups)==331 and len(clean)==1699
    return groups


def audit_returns(groups, marks):
    episodes={(r["case"],int(r["step"])):(int(r["revisit110"]),int(r["h95"]),int(r["x95"]))
              for r in rows(MECH/"episodes.tsv")}
    counts=Counter()
    seen=set()
    for r in rows(HERE/"returns.tsv"):
        k,i=r["case"],int(r["step"])+1
        assert (k,i) not in seen
        seen.add((k,i))
        micro,h,x,lo,hi=[int(r[f]) for f in ("micro","h","x","lo","hi")]
        end,a,b=groups[k][i]
        assert groups[k][i-1][0]<micro<end
        assert (r["clean_row"],r["clean_read"],r["edit_row"],r["edit_read"])==("112","1","110","_")
        if k.startswith("bb3_"):
            assert episodes.pop((k,i))==(micro,h,x)
            counts["primary"]+=1
        else:
            counts["transducers"]+=1
        for snapshot,read in ((a,"1"),(b,"_")):
            head,buffer=snapshot.split(":")
            assert int(head)==h+1
            assert lo==len(buffer)-len(buffer.lstrip("_"))
            assert hi==len(buffer.rstrip("_"))-1
            assert lo<h<hi and hi==h+3 and buffer[h-1:h+4]=="0"+read+"000"
        if i+1 in groups[k]:
            assert marks.pop((k,i))==(h,x)
    assert not episodes and not marks
    assert seen=={(k,i) for k,v in groups.items() for i,(_,a,b) in v.items() if a!=b}
    assert counts=={"primary":375,"transducers":158}
    return dict(counts)


def audit():
    groups=observations()
    repairs={(r["case"],int(r["step"])):(int(r["mark45"]),int(r["h95"]),int(r["x95"]))
             for r in rows(MECH/"episodes.tsv") if r["mark45"]}
    counts=defaultdict(Counter)
    visited=set()
    diverged=Counter()
    marks={}
    margins=set()
    for r in rows(HERE/"reads.tsv"):
        k,i=r["case"],int(r["step"])
        panel="primary" if k.startswith("bb3_") else "transducers"
        assert (k,i) not in visited
        visited.add((k,i))
        micro,h,x,lo,hi=[int(r[f]) for f in ("micro","h","x","lo","hi")]
        before,a,b=groups[k][i]
        assert before<micro<groups[k][i+1][0]
        if r["clean_row"]=="45":
            margins.add(k)
        if r["clean_row"]!=r["edit_row"]:
            assert (r["clean_row"],r["edit_row"])==("47","45")
            diverged[k]+=1
            marks[k,i]=(h,x)
            if panel=="primary":
                assert (k,i) in repairs
        if (k,i) in repairs:
            assert repairs.pop((k,i))==(micro,h,x)
        for mode,s in (("clean",a),("edit",b)):
            head,buffer=s.split(":")
            # A left move from buffer index zero prepends one blank before the read.
            pos=int(head)
            if pos==0:
                pos,buffer=1,"_"+buffer
            assert h==pos-1 and 0<=h<len(buffer)
            assert lo==len(buffer)-len(buffer.lstrip("_"))
            assert hi==len(buffer.rstrip("_"))-1
            symbol,row=r[mode+"_read"],r[mode+"_row"]
            assert buffer[h]==symbol and (row,symbol) in (("45","_"),("47","1"))
            where="left" if h<lo else "right" if h>hi else "interior"
            if where=="left":
                assert h+1==lo
            if where=="interior":
                assert buffer[h-1]==buffer[h+1]=="0"
            counts[panel,mode][row+"_"+where]+=1
    assert not repairs and margins==groups.keys()
    followup={r["case"]:r for r in rows(TRANSFER/"pairs.tsv")
              if r["variant"]=="erase_095" and r["active"]=="1"}
    assert {k for k in diverged if not k.startswith("bb3_")}==followup.keys()
    accepted=[k for k,r in followup.items() if r["raw_end"]=="A"]
    assert len(accepted)==117 and sum(diverged[k] for k in accepted)==149
    assert set(followup)-set(accepted)=={"dup_1111"} and diverged["dup_1111"]==9
    assert visited=={(k,i) for k,v in groups.items() for i in range(len(v)-1)}
    assert counts=={
        ("primary","clean"):{"45_left":532,"47_interior":4676},
        ("primary","edit"):{"45_left":532,"45_interior":286,"47_interior":4390},
        ("transducers","clean"):{"45_left":356,"47_interior":1216},
        ("transducers","edit"):{"45_left":356,"45_interior":158,"47_interior":1058},
    }
    report={"/".join(k):dict(c) for k,c in counts.items()}
    report["112_clean_vs_110_edit_interior"]=audit_returns(groups,marks)
    return report


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    print(audit())
