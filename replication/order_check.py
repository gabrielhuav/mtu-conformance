"""Post hoc order sensitivity. Compare the catalog adapter with the source-file order."""
import argparse, csv
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from .programs import prepared, read, reference
from .cost_check import HERE, OP, digest, MODEL_HASH, pilot, run, variants, predict

def check(jar,target):
    assert digest(pilot.MODEL)==MODEL_HASH
    table=[s.split(";")[0].split() for s in read("concatenate").splitlines() if s.split(";")[0].strip()]
    symbol=dict(zip("01x_", "01XB"))
    original=tuple((q,symbol[x],symbol[y],"S" if d=="*" else d.upper(),t) for q,x,y,d,t in table)
    assert [r[1] for r in original[6:9]]==["1","0","B"]
    with (HERE/"cost.tsv").open(encoding="utf8") as f:
        previous={r["case"]:r for r in csv.DictReader(f,delimiter="\t")}
    todo={}
    for k,m,w,_,ref in prepared():
        if not k.startswith("cat_"):continue
        assert sorted(m.rules)==sorted(original)
        src=replace(m,rules=original)
        assert list(reference(src,w))==ref
        todo[k]=(src,w,ref)
    with TemporaryDirectory() as td:
        t=Path(td);path=t/"cases.tsv"
        pilot.tsv(path,["id","input"],[(k,m.encode(w)) for k,(m,w,_) in todo.items()])
        variants(t/"variants")
        base=run(jar,pilot.MODEL,path,t)
        altered=run(jar,t/"variants"/(OP+".jff"),path,t)
    rows=[]
    for k,(m,w,ref) in todo.items():
        est=predict(m.encode(w));count=0
        for i,(cfg,(x,c),(y,a)) in enumerate(zip(ref,base[k],altered[k],strict=True)):
            assert cfg==x==y
            assert (int(x[0]),x[1],c)==next(est)
            if i:
                _,phase,q,head,cells,_=ref[i-1]
                count+=int(phase=="READY" and q==m.codes["3"] and head not in {v.split(":")[0] for v in cells.split(",") if v})
            assert c-a==28*count
        assert int(previous[k]["activations"])==count and int(previous[k]["observed_gap"])==56*count
        rows.append([k,ref[-1][1],len(ref),count,c,a,c-a,56*count])
    assert len(rows)==18 and sum(r[2] for r in rows)==414
    pilot.tsv(target,["case","phase","views","hits","source_base","source_alternative","source_gap","normalized_gap"],rows)
    print(len(rows),sum(r[3] for r in rows),sum(r[6] for r in rows),sum(r[7] for r in rows))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("jar",type=Path)
    p.add_argument("--verify",action="store_true")
    args=p.parse_args()
    if not __debug__:p.error("Enable assertions")
    with TemporaryDirectory() as td:
        f=Path(td)/"order.tsv"; check(args.jar,f)
        if args.verify:assert f.read_bytes()==(HERE/"order.tsv").read_bytes()
        else:(HERE/"order.tsv").write_bytes(f.read_bytes())
