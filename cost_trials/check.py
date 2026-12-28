"""Contraste del lema con JFLAP 7.1 y evaluación aritmética en Lean 4.12."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from proof.cost import predict
from replication.programs import reference
from replication.study_external import ROOT, MODEL_HASH, digest, variants, pilot, run
from tools.machine import Machine

HERE = Path(__file__).resolve().parent
OUT = HERE/"results"
OP = "read_01_BACK"


def trials():
    for b in range(1,6):
        names = tuple(str(i) for i in range(2**b))
        s, h = names[0], names[-1]
        # El estado cuyo primer uno aparece en la posición p da p_k=p.
        # Para b=1 el único estado distinto es final y no puede tener salidas.
        for k, middle, before, accepts in product(range(1 if b==1 else b+1), (0,1), (0,1), (0,1)):
            ds = [b+1, *range(1,k+1)] + [b+1]*middle
            i, j = 1+before, 1+before+len(ds)
            blank = (s,"B","B","S",h)
            destination = h if accepts else s
            between = [(names[2**(b-p)], "1", "B", "S", h) for p in range(1,k+1)]
            if middle:
                between.append((s,"X","X","S",h))
            for n in ([1] if accepts else [1,2,5,9]):
                for control in (False, True):
                    tag = f"b{b}_k{k}_x{middle}_i{i}_a{accepts}_n{n}_c{int(control)}"
                    early = (s, "0", "X" if control else "0","R",destination)
                    proper = (s, "1", "0","R",destination)
                    rules = [blank]*before+[early]+between+[proper]+[blank]*(1-before)
                    m = Machine(names,s,(h,),tuple(rules))
                    assert m.rules[i-1]==early and m.rules[j-1]==proper
                    assert len(m.codes[s])==b
                    assert (early[2:]==proper[2:]) != control
                    yield tag,m,"1"*n,b,i,j,ds,accepts,control


def trial(jar, lean, out):
    assert digest(pilot.MODEL) == MODEL_HASH
    assert digest(jar) == json.loads((ROOT/"replication/results/summary.json").read_text())["jar"]
    entries = list(trials())
    inputs = {tag:m.encode(w) for tag,m,w,*_ in entries}
    assert len(set(inputs.values()))==len(entries)==760
    with TemporaryDirectory() as d:
        tmp=Path(d)
        folder=tmp/"edits"
        variants(folder)
        path=tmp/"cases.tsv"
        pilot.tsv(path,["id","input"],inputs.items())
        base=run(jar,pilot.MODEL,path,tmp)
        alt=run(jar,folder/(OP+".jff"),path,tmp)
    assert set(base)==set(alt)==set(inputs)
    records, checks, snapshots = [], [], []
    kinds = Counter()
    for tag,m,w,b,i,j,ds,accepts,control in entries:
        clean,changed = base[tag],alt[tag]
        direct = list(reference(m,w))
        assert [c for c,_ in clean]==direct,tag
        assert direct[-1][1]=="ACCEPT"
        assert len(direct)==len(w)+2-accepts
        width = 2*b+6
        one = sum(width+p for p in ds)+(0 if accepts else (j-i)*width)
        partial = predict(inputs[tag])
        for index,((x,c),(y,a)) in enumerate(zip(clean,changed,strict=True)):
            assert next(partial)==(int(x[0]),x[1],c)
            hits = min(index,len(w))
            assert c-a == hits*one,(tag,index,c,a,one)
            assert x[:4]==y[:4] and x[5]==y[5]
            assert (x[4]!=y[4])==(control and index>0)
            snapshots.append([tag,index,c,a,hits,hits*one,c-a,int(x==y)])
        assert (direct==[c for c,_ in changed])!=control
        assert next(partial,None) is None
        kind = "write_control" if control else "same_action"
        kinds[kind] += 1
        records.append([tag,kind,b,i,j,",".join(map(str,ds)),accepts,len(w),one,c,a,c-a,len(direct)])
        if not control:
            flag = "true" if accepts else "false"
            checks.append(f"example : {len(w)} * MTU.Cost.saving {b} {flag} {ds} = {c-a} := by decide")
    # Los enteros a la derecha de cada igualdad provienen del motor, no de la predicción.
    if lean:
        with TemporaryDirectory() as d:
            file=Path(d)/"Observed.lean"
            source=(ROOT/"proof/cost_general/Cost.lean").read_text(encoding="utf8")
            file.write_bytes((source+"\n"+"\n".join(checks)+"\n").encode())
            r=subprocess.run([lean,file],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            if r.returncode!=0 or b"sorryAx" in r.stdout or b"warning:" in r.stdout:
                raise RuntimeError(r.stdout.decode("utf8",errors="replace")[:1800])
            print(f"Lean checked {len(checks)} observed totals")
    group = [r for r in records if r[1]=="same_action"]
    summary = dict(jar=digest(jar),model=MODEL_HASH,variants=OP,
                   comparisons=len(records),groups=dict(kinds),runs=2*len(records),
                   paired_views=len(snapshots),same_action_views=sum(r[-1] for r in group),
                   direct_acceptance=sum(r[6] for r in group),continuation=sum(1-r[6] for r in group),
                   heterogeneous=sum(len(set(r[5].split(",")))>1 for r in group),
                   hits=sum(r[7] for r in group),min_gap=min(r[-2] for r in group),
                   max_gap=max(r[-2] for r in group),observed_gap=sum(r[-2] for r in group),
                   prediction_errors=0,negative_control_tape_differences=kinds["write_control"])
    out.mkdir(parents=True,exist_ok=True)
    pilot.tsv(out/"trials.tsv",["id","arm","b","i","j","p","accepts","hits","gap_per_hit",
                               "clean","early","observed_gap","views"],records)
    pilot.tsv(out/"views.tsv",["id","step","clean","early","hits","predicted_gap",
                               "observed_gap","same_view"],snapshots)
    (out/"summary.json").write_bytes((json.dumps(summary,indent=2)+"\n").encode())
    print(json.dumps(summary))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("jar",type=Path)
    parser.add_argument("--lean",type=Path,help="ruta al binario Lean 4.12")
    parser.add_argument("--verify",action="store_true")
    args=parser.parse_args()
    if not __debug__:
        parser.error("Se requieren aserciones activas")
    with TemporaryDirectory() as d:
        path = Path(d) if args.verify else OUT
        trial(args.jar,args.lean,path)
        if args.verify:
            for f in path.iterdir():
                assert (OUT/f.name).read_bytes()==f.read_bytes(),f.name
            print("Byte-identical")
